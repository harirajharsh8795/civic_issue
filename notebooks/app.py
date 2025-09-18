from flask import Flask, request, jsonify
import os, joblib
from PIL import Image
import numpy as np

app = Flask(__name__)

# Load text model & vectorizer
TEXT_MODEL_PATH = 'models/text_classifier.pkl'
VECTORIZER_PATH = 'models/tfidf_vectorizer.pkl'
IMAGE_MODEL_PATH = 'models/civic_model.h5'  # optional (if you trained and saved)

if os.path.exists(TEXT_MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
    text_model = joblib.load(TEXT_MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)
else:
    text_model = None
    vectorizer = None

try:
    import tensorflow as tf
    if os.path.exists(IMAGE_MODEL_PATH):
        image_model = tf.keras.models.load_model(IMAGE_MODEL_PATH)
    else:
        image_model = None
except Exception:
    image_model = None

LABELS = ['garbage','pothole','road_normal','open_manhole','streetlight']
DEPT_MAP = {
    'pothole': 'Road Department',
    'garbage': 'Sanitation Department',
    'streetlight': 'Electricity Department',
    'open_manhole': 'Waterworks / Sewage Department',
    'road_normal': 'No Issue'
}

def clean_text_simple(s):
    import re
    s = str(s).lower()
    s = re.sub(r'http\\S+|www\\S+|https\\S+', '', s)
    s = re.sub(r'[^a-zA-Z\\u0900-\\u097F\\s]', ' ', s)
    s = re.sub(r'\\s+', ' ', s).strip()
    return s

def predict_text_label(text):
    if text_model is None or vectorizer is None:
        return None
    t = clean_text_simple(text)
    return text_model.predict(vectorizer.transform([t]))[0]

def predict_image_label(file_stream):
    if image_model is None:
        return None
    try:
        img = Image.open(file_stream).convert('RGB').resize((224,224))
        arr = np.array(img)/255.0
        arr = np.expand_dims(arr, 0)
        pred = np.argmax(image_model.predict(arr), axis=1)[0]
        return LABELS[pred]
    except Exception as e:
        print('Image predict error:', e)
        return None

@app.route('/predict', methods=['POST'])
def predict():
    text = request.form.get('text')
    file = request.files.get('image')

    preds = []
    text_label = None
    img_label = None

    if text:
        text_label = predict_text_label(text)
        if text_label:
            preds.append(text_label)

    if file:
        img_label = predict_image_label(file)
        if img_label:
            preds.append(img_label)

    # Decision rule: prefer text if present (text expresses user intent)
    if text_label:
        final = text_label
    elif img_label:
        final = img_label
    elif preds:
        final = preds[0]
    else:
        final = 'road_normal'

    department = DEPT_MAP.get(final, 'Unknown')

    return jsonify({
        'category': final,
        'department': department,
        'text_label': text_label,
        'image_label': img_label
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

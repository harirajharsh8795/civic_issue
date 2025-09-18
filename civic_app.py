"""
Civic Issue Reporting System
A Streamlit app for classifying civic issues using text, image, and audio analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array
import cv2
import re
from datetime import datetime
import os
import tempfile
import streamlit.components.v1 as components

# Import audio classifier
try:
    from audio_classifier import classify_audio_civic_issue, get_supported_categories, get_model_info
    AUDIO_AVAILABLE = True
except ImportError as e:
    st.warning(f"Audio classification not available: {e}")
    AUDIO_AVAILABLE = False

# Import audio recorder - using alternative approach
try:
    import soundfile as sf
    import io
    AUDIO_RECORDER_AVAILABLE = True
    st.info("🎤 Audio recording available via file upload")
except ImportError:
    AUDIO_RECORDER_AVAILABLE = False
    st.warning("🚫 Audio recording not available")

# Page configuration
st.set_page_config(
    page_title="Civic Issue Reporter",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Department mapping based on issue categories
DEPARTMENT_MAPPING = {
    'pothole': {
        'department': 'Public Works Department',
        'priority': 'High',
        'estimated_time': '2-3 days',
        'contact': 'pwd@city.gov.in',
        'icon': '🛣️'
    },
    'garbage': {
        'department': 'Sanitation Department',
        'priority': 'Medium',
        'estimated_time': '1-2 days',
        'contact': 'sanitation@city.gov.in',
        'icon': '🗑️'
    },
    'streetlight': {
        'department': 'Electrical Department',
        'priority': 'Medium',
        'estimated_time': '1-2 days',
        'contact': 'electrical@city.gov.in',
        'icon': '💡'
    },
    'streetlight_good': {
        'department': 'Electrical Department - Maintenance',
        'priority': 'Low',
        'estimated_time': '1 week',
        'contact': 'electrical@city.gov.in',
        'icon': '✅'
    },
    'open_manhole': {
        'department': 'Public Safety & Works Department',
        'priority': 'Critical',
        'estimated_time': '4-6 hours',
        'contact': 'emergency@city.gov.in',
        'icon': '⚠️'
    },
    'road_normal': {
        'department': 'Public Works Department',
        'priority': 'Low',
        'estimated_time': '1 week',
        'contact': 'pwd@city.gov.in',
        'icon': '🛤️'
    },
    'cardboard': {
        'department': 'Recycling Department',
        'priority': 'Low',
        'estimated_time': '2-3 days',
        'contact': 'recycling@city.gov.in',
        'icon': '📦'
    }
}

@st.cache_resource
def load_text_models():
    """Load text classification models"""
    try:
        model = joblib.load('models/text_classifier.pkl')
        vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
        return model, vectorizer
    except FileNotFoundError:
        st.error("Text classification models not found! Please ensure models are trained.")
        return None, None

@st.cache_resource
def load_image_model():
    """Load image classification model"""
    try:
        model = load_model('notebooks/best_image_classifier.h5')
        return model
    except FileNotFoundError:
        st.error("Image classification model not found! Please ensure model is trained.")
        return None

def clean_text(text):
    """Clean text for classification"""
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+|https\S+", '', text, flags=re.MULTILINE)  
    text = re.sub(r'\@w+|\#','', text)  
    text = re.sub(r'[^a-zA-Z\s]', '', text)  
    return text

def predict_text_category(text, model, vectorizer):
    """Predict category from text"""
    if model is None or vectorizer is None:
        return None, 0.0
    
    cleaned_text = clean_text(text)
    text_vectorized = vectorizer.transform([cleaned_text])
    prediction = model.predict(text_vectorized)[0]
    
    # Get prediction probabilities if available
    if hasattr(model, 'predict_proba'):
        probabilities = model.predict_proba(text_vectorized)[0]
        confidence = max(probabilities)
    else:
        confidence = 0.85  # Default confidence for SVM
    
    return prediction, confidence

def preprocess_image(image):
    """Preprocess image for classification"""
    # Resize image to match model input size
    image = image.resize((224, 224))
    image_array = img_to_array(image)
    image_array = np.expand_dims(image_array, axis=0)
    image_array = image_array / 255.0  # Normalize
    return image_array

def predict_image_category(image, model):
    """Predict category from image"""
    if model is None:
        return None, 0.0, None
    
    processed_image = preprocess_image(image)
    predictions = model.predict(processed_image)
    
    # Get the predicted class
    predicted_class_idx = np.argmax(predictions[0])
    confidence = float(np.max(predictions[0]))
    
    # Correct class names based on actual training data folders (alphabetical order)
    class_names = ['garbage', 'open_manhole', 'potholes', 'road_normal', 'streetlight bad', 'streetlight good']
    
    # Get all prediction probabilities for debugging
    all_predictions = {class_names[i]: float(predictions[0][i]) for i in range(len(class_names))}
    
    # Debug: Print raw model predictions
    print("🔍 DEBUG - Raw Model Predictions:")
    print(f"Predicted class index: {predicted_class_idx}")
    print(f"Raw class name: {class_names[predicted_class_idx] if predicted_class_idx < len(class_names) else 'Unknown'}")
    print(f"Confidence: {confidence:.3f}")
    print("All probabilities:")
    for name, prob in all_predictions.items():
        print(f"  {name}: {prob:.3f}")
    
    # Advanced "Not Related" image detection using multiple criteria
    max_probability = max(all_predictions.values())
    sorted_probs = sorted(all_predictions.values(), reverse=True)
    
    # Calculate probability spread (difference between top 2 predictions)
    prob_spread = sorted_probs[0] - sorted_probs[1] if len(sorted_probs) > 1 else sorted_probs[0]
    
    # Calculate entropy-like measure (how spread out the probabilities are)
    prob_concentration = sum(p for p in sorted_probs[:2])  # Sum of top 2 probabilities
    
    print(f"🔍 Advanced Analysis:")
    print(f"Max probability: {max_probability:.3f}")
    print(f"Probability spread (top2 diff): {prob_spread:.3f}")
    print(f"Top2 concentration: {prob_concentration:.3f}")
    
    # Multiple criteria for detecting irrelevant images
    is_not_related = False
    reason = ""
    
    # Get the predicted category name for additional checks
    predicted_category_name = class_names[predicted_class_idx] if predicted_class_idx < len(class_names) else "unknown"
    
    # SPECIAL CASE: Always trust streetlight classifications (good or bad)
    if predicted_category_name in ['streetlight good', 'streetlight bad']:
        print(f"✅ Streetlight detected: {predicted_category_name} - Skipping 'Not Related' checks")
        # Skip all "not related" checks for streetlight images
    
    # SPECIAL CASE: Always trust road classifications 
    elif predicted_category_name == 'road_normal':
        print(f"✅ Road detected: {predicted_category_name} - Skipping 'Not Related' checks")
        # Skip all "not related" checks for road images
    
    # Apply "Not Related" detection only for other categories
    else:
        # Criterion 1: Very low max confidence (< 0.35) - Made more lenient
        if max_probability < 0.35:
            is_not_related = True
            reason = f"Very low confidence ({max_probability:.1%})"
        
        # Criterion 2: Probabilities too spread out (low concentration in top 2) - Made more lenient
        elif prob_concentration < 0.60:
            is_not_related = True
            reason = f"Confused predictions (top2 sum: {prob_concentration:.1%})"
        
        # Criterion 3: Very small spread between predictions (model is confused) - Made more lenient
        elif prob_spread < 0.10:
            is_not_related = True
            reason = f"Uncertain classification (spread: {prob_spread:.1%})"
        
        # Criterion 4: Moderate confidence on suspicious categories (pothole/garbage often misclassified)
        elif (predicted_category_name in ['potholes', 'garbage'] and 
              max_probability < 0.55 and prob_spread < 0.25):
            is_not_related = True
            reason = f"Suspicious {predicted_category_name} classification ({max_probability:.1%} confidence, {prob_spread:.1%} spread)"
    
    if is_not_related:
        predicted_category = 'not_related'
        print(f"🚫 Not Related detected - Reason: {reason}")
        print("---")
        return predicted_category, max_probability, all_predictions
    
    if predicted_class_idx < len(class_names):
        predicted_category = class_names[predicted_class_idx]
        raw_prediction = predicted_category  # Store original prediction
        
        # Map to standardized category names and filter out non-issues
        if predicted_category == 'potholes':
            predicted_category = 'pothole'
        elif predicted_category == 'streetlight bad':
            predicted_category = 'streetlight'
        elif predicted_category == 'streetlight good':
            predicted_category = 'no_issue'  # Good streetlight = no problem
        elif predicted_category == 'road_normal':
            predicted_category = 'no_issue'  # Normal road = no problem
        
        print(f"🎯 Final mapped category: {predicted_category}")
        print("---")
            
        return predicted_category, confidence, all_predictions
    
    return None, 0.0, None

def display_department_info(category, confidence):
    """Display department information and routing"""
    if category in DEPARTMENT_MAPPING:
        dept_info = DEPARTMENT_MAPPING[category]
        
        st.success(f"Issue Classified Successfully! Confidence: {confidence:.1%}")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown(f"## {dept_info['icon']} Issue Category")
            st.markdown(f"**{category.replace('_', ' ').title()}**")
            
        with col2:
            st.markdown(f"## 🏛️ Department Assignment")
            st.markdown(f"**Department:** {dept_info['department']}")
            st.markdown(f"**Priority:** {dept_info['priority']}")
            st.markdown(f"**Estimated Resolution:** {dept_info['estimated_time']}")
            st.markdown(f"**Contact:** {dept_info['contact']}")
        
        # Priority color coding
        priority_colors = {
            'Critical': '🔴',
            'High': '🟠', 
            'Medium': '🟡',
            'Low': '🟢'
        }
        
        st.markdown(f"### {priority_colors.get(dept_info['priority'], '⚪')} Priority Level: {dept_info['priority']}")
        
        return dept_info
    else:
        st.warning(f"Unknown category: {category}")
        return None

def generate_ticket_id():
    """Generate a unique ticket ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"CIVIC-{timestamp}"

def main():
    # Header
    st.title("🏛️ Civic Issue Reporting System")
    st.markdown("Report civic issues by uploading an image or describing the problem in text.")
    
    # Load models
    text_model, vectorizer = load_text_models()
    image_model = load_image_model()
    
    # Sidebar
    st.sidebar.title("📋 Issue Categories")
    st.sidebar.markdown("""
    **Supported Categories:**
    - 🛣️ Potholes
    - 🗑️ Garbage Collection
    - 💡 Street Lighting
    - ⚠️ Open Manholes
    - 🛤️ Road Maintenance
    - 📦 Cardboard/Recycling
    """)
    
    # Main interface
    st.markdown("---")
    
    # Method selection
    method_options = ["📸 Upload Image", "📝 Describe in Text", "📸📝 Both Image and Text"]
    
    # Add audio option if available
    if AUDIO_AVAILABLE and AUDIO_RECORDER_AVAILABLE:
        method_options.append("🎤 Voice Recording")
        method_options.append("🎤📝 Voice + Text")
        method_options.append("🎤📸 Voice + Image")
        method_options.append("🎤📸📝 All Methods")
    
    method = st.radio(
        "How would you like to report the issue?",
        method_options,
        horizontal=True
    )
    
    st.markdown("---")
    
    text_prediction = None
    image_prediction = None
    audio_prediction = None
    text_confidence = 0.0
    image_confidence = 0.0
    audio_confidence = 0.0
    image_debug_info = None
    audio_debug_info = None
    
    if method in ["📸 Upload Image", "📸📝 Both Image and Text", "🎤📸 Voice + Image", "🎤📸📝 All Methods"]:
        st.subheader("📸 Image Upload")
        uploaded_file = st.file_uploader(
            "Choose an image of the civic issue:",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear image showing the civic issue"
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            
            image_prediction, image_confidence, image_debug_info = predict_image_category(image, image_model)
    
    # Audio recording interface
    if method in ["🎤 Voice Recording", "🎤📝 Voice + Text", "🎤📸 Voice + Image", "🎤📸📝 All Methods"]:
        st.subheader("🎤 Voice Recording")
        
        if AUDIO_AVAILABLE:
            # Audio recording options
            recording_option = st.radio(
                "Choose recording method:",
                ["📁 Upload Audio File", "🎙️ Record in Browser"],
                horizontal=True
            )
            
            if recording_option == "🎙️ Record in Browser":
                st.info("🎙️ Click the button below to record directly in your browser")
                
                # HTML5 Audio Recording Component
                html_code = """
                <div id="audio-recorder">
                    <style>
                        .recorder-container {
                            background: #f0f2f6;
                            border-radius: 10px;
                            padding: 20px;
                            text-align: center;
                            margin: 10px 0;
                        }
                        .record-button {
                            background: #e74c3c;
                            color: white;
                            border: none;
                            border-radius: 50px;
                            padding: 15px 30px;
                            font-size: 16px;
                            cursor: pointer;
                            margin: 10px;
                            transition: background-color 0.3s;
                        }
                        .record-button:hover {
                            background: #c0392b;
                        }
                        .stop-button {
                            background: #27ae60;
                            color: white;
                            border: none;
                            border-radius: 50px;
                            padding: 15px 30px;
                            font-size: 16px;
                            cursor: pointer;
                            margin: 10px;
                            display: none;
                        }
                        .stop-button:hover {
                            background: #219a52;
                        }
                        .status {
                            margin: 10px 0;
                            font-weight: bold;
                        }
                        .recording { color: #e74c3c; }
                        .ready { color: #27ae60; }
                        audio {
                            margin: 10px 0;
                            width: 100%;
                            max-width: 400px;
                        }
                    </style>
                    
                    <div class="recorder-container">
                        <h3>🎙️ Voice Recorder</h3>
                        <div id="status" class="status ready">Ready to record your civic issue</div>
                        <button id="recordButton" class="record-button">🎤 Start Recording</button>
                        <button id="stopButton" class="stop-button">⏹️ Stop Recording</button>
                        <br>
                        <audio id="audioPlayback" controls style="display: none;"></audio>
                    </div>
                    
                    <script>
                        let mediaRecorder;
                        let recordedChunks = [];
                        
                        const recordButton = document.getElementById('recordButton');
                        const stopButton = document.getElementById('stopButton');
                        const status = document.getElementById('status');
                        const audioPlayback = document.getElementById('audioPlayback');
                        
                        recordButton.onclick = async () => {
                            try {
                                const stream = await navigator.mediaDevices.getUserMedia({ 
                                    audio: { echoCancellation: true, noiseSuppression: true } 
                                });
                                
                                mediaRecorder = new MediaRecorder(stream);
                                recordedChunks = [];
                                
                                mediaRecorder.ondataavailable = (event) => {
                                    if (event.data.size > 0) {
                                        recordedChunks.push(event.data);
                                    }
                                };
                                
                                mediaRecorder.onstop = () => {
                                    const blob = new Blob(recordedChunks, { type: 'audio/wav' });
                                    const audioURL = URL.createObjectURL(blob);
                                    
                                    audioPlayback.src = audioURL;
                                    audioPlayback.style.display = 'block';
                                    
                                    status.textContent = '✅ Recording completed! You can play it above.';
                                    status.className = 'status ready';
                                    
                                    stream.getTracks().forEach(track => track.stop());
                                };
                                
                                mediaRecorder.start();
                                
                                recordButton.style.display = 'none';
                                stopButton.style.display = 'inline-block';
                                status.textContent = '🔴 Recording... Describe your civic issue clearly';
                                status.className = 'status recording';
                                
                            } catch (error) {
                                status.textContent = '❌ Microphone access denied. Please allow microphone permission and refresh the page.';
                            }
                        };
                        
                        stopButton.onclick = () => {
                            if (mediaRecorder && mediaRecorder.state === 'recording') {
                                mediaRecorder.stop();
                                recordButton.style.display = 'inline-block';
                                stopButton.style.display = 'none';
                                status.textContent = '⏳ Processing recording...';
                            }
                        };
                    </script>
                </div>
                """
                
                components.html(html_code, height=350)
                
                st.info("💡 **After recording:** Download the audio file and upload it using the file uploader below")
            
            # File upload section (always available)
            st.markdown("---")
            st.markdown("**📁 Upload Audio File:**")
            
            # Audio file uploader
            audio_file = st.file_uploader(
                "Choose an audio file:",
                type=['wav', 'mp3', 'm4a', 'ogg', 'aac'],
                help="Upload a clear audio recording describing the civic issue"
            )
            
            if audio_file is not None:
                st.audio(audio_file, format="audio/wav")
                
                # Save audio to temporary file for processing
                with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                    tmp_file.write(audio_file.read())
                    audio_file_path = tmp_file.name
                
                # Process audio
                try:
                    audio_prediction, audio_confidence = classify_audio_civic_issue(audio_file_path)
                    audio_debug_info = {
                        'file_path': audio_file_path,
                        'model_info': get_model_info() if AUDIO_AVAILABLE else {}
                    }
                    st.success(f"🎤 Audio processed successfully!")
                    
                    # Clean up temporary file
                    try:
                        os.unlink(audio_file_path)
                    except:
                        pass
                        
                except Exception as e:
                    st.error(f"Error processing audio: {e}")
                    audio_prediction = None
                    audio_confidence = 0.0
                    
        else:
            st.warning("🚫 Audio classification feature not available. Please install required packages.")
            st.code("pip install librosa soundfile")
    
    # Updated text interface for voice + text combinations
    if method in ["📝 Describe in Text", "📸📝 Both Image and Text", "🎤📝 Voice + Text", "🎤📸📝 All Methods"]:
        st.subheader("📝 Text Description")
        user_text = st.text_area(
            "Describe the civic issue:",
            placeholder="Example: Street light kharab hai, raat me andhera ho jata hai",
            height=100
        )
        
        if user_text.strip():
            text_prediction, text_confidence = predict_text_category(user_text, text_model, vectorizer)
    
    # Process predictions
    if st.button("🔍 Analyze Issue", type="primary"):
        if method == "📝 Describe in Text" and text_prediction:
            st.markdown("## 📊 Analysis Results")
            dept_info = display_department_info(text_prediction, text_confidence)
            
        elif method == "🎤 Voice Recording" and audio_prediction:
            st.markdown("## 📊 Analysis Results")
            st.info("🎤 **Voice Analysis Result**")
            dept_info = display_department_info(audio_prediction, audio_confidence)
            
            # Show audio debug info
            if audio_debug_info:
                with st.expander("🔍 Audio Analysis Details"):
                    st.markdown("**Audio Processing Information:**")
                    model_info = audio_debug_info.get('model_info', {})
                    st.markdown(f"- Model Type: {model_info.get('model_type', 'N/A')}")
                    st.markdown(f"- Training Samples: {model_info.get('training_samples', 'N/A')}")
                    st.markdown(f"- Model Accuracy: {model_info.get('accuracy', 'N/A'):.1%}")
            
        elif method == "📸 Upload Image" and image_prediction:
            st.markdown("## 📊 Analysis Results")
            
            # Check if no issue detected
            if image_prediction == 'no_issue':
                st.success("✅ Great news! No civic issue detected in the image.")
                
                # Check if this was originally a good streetlight
                if image_debug_info:
                    streetlight_good_prob = image_debug_info.get('streetlight good', 0)
                    road_normal_prob = image_debug_info.get('road_normal', 0)
                    
                    if streetlight_good_prob > road_normal_prob and streetlight_good_prob > 0.3:
                        st.markdown("### 💡 Streetlight Status: **EXCELLENT CONDITION**")
                        st.markdown("The uploaded image shows a streetlight in good working condition:")
                        st.markdown("- ✅ **Streetlight is functioning properly**")
                        st.markdown("- ✅ **Good lighting coverage**") 
                        st.markdown("- ✅ **No electrical issues detected**")
                        st.markdown("- 🌟 **No maintenance required**")
                    else:
                        st.markdown("### 🎉 Infrastructure Status: **GOOD**")
                        st.markdown("The uploaded image shows infrastructure in good condition:")
                        st.markdown("- 🌟 No maintenance required")
                        st.markdown("- 🌟 No department action needed") 
                        st.markdown("- 🌟 Keep up the good infrastructure!")
                else:
                    st.markdown("### 🎉 Infrastructure Status: **GOOD**")
                    st.markdown("The uploaded image shows infrastructure in good condition:")
                    st.markdown("- 🌟 No maintenance required")
                    st.markdown("- 🌟 No department action needed") 
                    st.markdown("- 🌟 Keep up the good infrastructure!")
                
                # Show debugging info
                if image_debug_info:
                    with st.expander("🔍 Analysis Details"):
                        st.markdown("**All category probabilities:**")
                        sorted_predictions = sorted(image_debug_info.items(), key=lambda x: x[1], reverse=True)
                        for category, prob in sorted_predictions:
                            if category in ['road_normal', 'streetlight good']:
                                st.markdown(f"- ✅ **{category}**: {prob:.1%}")
                            else:
                                st.markdown(f"- **{category}**: {prob:.1%}")
            
            # Check if image is not related to civic issues
            elif image_prediction == 'not_related':
                st.warning("❓ The uploaded image does not appear to be related to civic infrastructure issues.")
                st.markdown("### 🤔 Image Classification: **NOT RELATED**")
                st.markdown("The uploaded image doesn't match any civic infrastructure categories:")
                st.markdown("- 🚫 Not a pothole, streetlight, garbage, or manhole")
                st.markdown("- 🚫 Please upload an image of civic infrastructure")
                st.markdown("- 💡 **Tip:** Try uploading images of roads, streetlights, garbage, or manholes")
                
                # Show debugging info
                if image_debug_info:
                    with st.expander("🔍 Analysis Details"):
                        st.markdown("**Advanced Detection Analysis:**")
                        sorted_predictions = sorted(image_debug_info.items(), key=lambda x: x[1], reverse=True)
                        
                        # Show all probabilities
                        st.markdown("**All category probabilities:**")
                        for category, prob in sorted_predictions:
                            st.markdown(f"- **{category}**: {prob:.1%}")
                        
                        # Show detection reasoning
                        max_prob = max(image_debug_info.values())
                        sorted_probs = sorted(image_debug_info.values(), reverse=True)
                        prob_spread = sorted_probs[0] - sorted_probs[1] if len(sorted_probs) > 1 else sorted_probs[0]
                        prob_concentration = sum(sorted_probs[:2])
                        
                        st.markdown("**Detection Criteria:**")
                        st.markdown(f"- Max confidence: {max_prob:.1%} {'(LOW ❌)' if max_prob < 0.55 else '(OK ✅)'}")
                        st.markdown(f"- Top2 concentration: {prob_concentration:.1%} {'(SPREAD ❌)' if prob_concentration < 0.70 else '(OK ✅)'}")
                        st.markdown(f"- Prediction spread: {prob_spread:.1%} {'(CONFUSED ❌)' if prob_spread < 0.15 else '(OK ✅)'}")
                        st.markdown("*Image classified as 'Not Related' due to detection criteria above*")
            else:
                # Show debugging info for issue analysis
                if image_debug_info:
                    with st.expander("🔍 Debug: All Image Predictions"):
                        st.markdown("**All category probabilities:**")
                        sorted_predictions = sorted(image_debug_info.items(), key=lambda x: x[1], reverse=True)
                        for category, prob in sorted_predictions:
                            st.markdown(f"- **{category}**: {prob:.1%}")
                
                dept_info = display_department_info(image_prediction, image_confidence)
            
        elif method in ["🎤📝 Voice + Text", "🎤📸 Voice + Image", "🎤📸📝 All Methods"]:
            st.markdown("## 📊 Analysis Results")
            
            # Multimodal analysis with audio
            if method == "🎤📝 Voice + Text":
                # Voice + Text combination
                col1, col2 = st.columns(2)
                
                with col1:
                    if audio_prediction:
                        st.markdown("### 🎤 Audio Analysis")
                        st.markdown(f"**Category:** {audio_prediction}")
                        st.markdown(f"**Confidence:** {audio_confidence:.1%}")
                
                with col2:
                    if text_prediction:
                        st.markdown("### 📝 Text Analysis")
                        st.markdown(f"**Category:** {text_prediction}")
                        st.markdown(f"**Confidence:** {text_confidence:.1%}")
                
                # Audio vs Text logic
                if audio_prediction and text_prediction:
                    if audio_prediction == text_prediction:
                        final_prediction = audio_prediction
                        final_confidence = max(audio_confidence, text_confidence)
                        st.success("✅ Both audio and text confirm the same issue")
                    elif audio_confidence > text_confidence:
                        final_prediction = audio_prediction
                        final_confidence = audio_confidence
                        st.info("🎤 Using audio analysis (higher confidence)")
                    else:
                        final_prediction = text_prediction
                        final_confidence = text_confidence
                        st.info("📝 Using text analysis (higher confidence)")
                elif audio_prediction:
                    final_prediction = audio_prediction
                    final_confidence = audio_confidence
                elif text_prediction:
                    final_prediction = text_prediction
                    final_confidence = text_confidence
                else:
                    st.error("Unable to analyze the issue. Please try again.")
                    return
            
            elif method == "🎤📸 Voice + Image":
                # Voice + Image combination  
                col1, col2 = st.columns(2)
                
                with col1:
                    if audio_prediction:
                        st.markdown("### 🎤 Audio Analysis")
                        st.markdown(f"**Category:** {audio_prediction}")
                        st.markdown(f"**Confidence:** {audio_confidence:.1%}")
                
                with col2:
                    if image_prediction:
                        st.markdown("### 📸 Image Analysis")
                        st.markdown(f"**Category:** {image_prediction}")
                        st.markdown(f"**Confidence:** {image_confidence:.1%}")
                
                # Handle image priority logic with audio
                if audio_prediction and image_prediction:
                    # Image takes priority for 'no_issue'
                    if image_prediction == 'no_issue':
                        final_prediction = 'no_issue'
                        final_confidence = image_confidence
                        if audio_prediction != 'no_issue':
                            st.warning("⚠️ **Conflicting Input Detected!**")
                            st.success("🤖 **AI Decision**: **TRUSTING IMAGE** - No issue detected in visual evidence")
                        else:
                            st.success("✅ Both audio and image confirm no issue")
                    elif audio_prediction == 'no_issue' and image_prediction != 'no_issue':
                        final_prediction = image_prediction
                        final_confidence = image_confidence
                        st.info("📸 Image shows issue despite audio indicating normal conditions")
                    elif audio_confidence > image_confidence:
                        final_prediction = audio_prediction
                        final_confidence = audio_confidence
                        st.info("🎤 Using audio analysis (higher confidence)")
                    else:
                        final_prediction = image_prediction
                        final_confidence = image_confidence
                        st.info("📸 Using image analysis (higher confidence)")
                elif audio_prediction:
                    final_prediction = audio_prediction
                    final_confidence = audio_confidence
                elif image_prediction:
                    final_prediction = image_prediction
                    final_confidence = image_confidence
                else:
                    st.error("Unable to analyze the issue. Please try again.")
                    return
            
            elif method == "🎤📸📝 All Methods":
                # All three methods
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if audio_prediction:
                        st.markdown("### 🎤 Audio Analysis")
                        st.markdown(f"**Category:** {audio_prediction}")
                        st.markdown(f"**Confidence:** {audio_confidence:.1%}")
                
                with col2:
                    if image_prediction:
                        st.markdown("### 📸 Image Analysis")
                        st.markdown(f"**Category:** {image_prediction}")
                        st.markdown(f"**Confidence:** {image_confidence:.1%}")
                
                with col3:
                    if text_prediction:
                        st.markdown("### 📝 Text Analysis")
                        st.markdown(f"**Category:** {text_prediction}")
                        st.markdown(f"**Confidence:** {text_confidence:.1%}")
                
                # Complex multimodal logic - image priority, then highest confidence
                predictions = []
                if audio_prediction:
                    predictions.append(('audio', audio_prediction, audio_confidence))
                if image_prediction:
                    predictions.append(('image', image_prediction, image_confidence))
                if text_prediction:
                    predictions.append(('text', text_prediction, text_confidence))
                
                if predictions:
                    # Check for 'no_issue' from image first
                    if image_prediction == 'no_issue':
                        final_prediction = 'no_issue'
                        final_confidence = image_confidence
                        other_issues = [p for p in predictions if p[1] != 'no_issue' and p[0] != 'image']
                        if other_issues:
                            st.warning("⚠️ **Mixed Results Detected!**")
                            st.success("🤖 **AI Decision**: **TRUSTING IMAGE** - No issue detected in visual evidence")
                        else:
                            st.success("✅ All methods confirm no issue")
                    else:
                        # Use highest confidence
                        best_prediction = max(predictions, key=lambda x: x[2])
                        final_prediction = best_prediction[1]
                        final_confidence = best_prediction[2]
                        st.info(f"Using {best_prediction[0]} analysis (highest confidence: {best_prediction[2]:.1%})")
                else:
                    st.error("Unable to analyze the issue. Please try again.")
                    return
            
        elif method == "📸📝 Both Image and Text":
            st.markdown("## 📊 Analysis Results")
            
            # Compare predictions
            col1, col2 = st.columns(2)
            
            with col1:
                if text_prediction:
                    st.markdown("### 📝 Text Analysis")
                    st.markdown(f"**Category:** {text_prediction}")
                    st.markdown(f"**Confidence:** {text_confidence:.1%}")
            
            with col2:
                if image_prediction:
                    st.markdown("### 📸 Image Analysis")
                    st.markdown(f"**Category:** {image_prediction}")
                    st.markdown(f"**Confidence:** {image_confidence:.1%}")
                    
                    # Add debugging info
                    if image_debug_info:
                        with st.expander("🔍 Debug: All Predictions"):
                            st.markdown("**All category probabilities:**")
                            sorted_predictions = sorted(image_debug_info.items(), key=lambda x: x[1], reverse=True)
                            for category, prob in sorted_predictions:
                                st.markdown(f"- **{category}**: {prob:.1%}")
            
            # Final prediction logic with intelligent conflict resolution
            if text_prediction and image_prediction:
                # SPECIAL CASE: Image is not related to civic issues
                if image_prediction == 'not_related':
                    st.warning("❓ **Multimodal Analysis - Image Issue Detected**")
                    st.markdown("### 🤔 Conflicting Input:")
                    st.markdown(f"📸 **Image**: Not related to civic infrastructure (low confidence)")
                    st.markdown(f"📝 **Text**: Describes '{text_prediction}' issue")
                    st.markdown("### 🤖 **AI Recommendation**:")
                    st.markdown("- The image doesn't show civic infrastructure")
                    st.markdown("- Please upload a relevant image that matches your text description")
                    st.markdown("- 💡 **Tip**: Upload images of roads, streetlights, garbage, or manholes")
                    return  # Exit early, no ticket generation for irrelevant images
                
                # CASE 1: Both show no issue - clear consensus
                elif text_prediction == 'no_issue' and image_prediction == 'no_issue':
                    final_prediction = 'no_issue'
                    final_confidence = max(text_confidence, image_confidence)
                    st.success("✅ Both text and image confirm no civic issue")
                
                # CASE 2: Both show issues - use higher confidence
                elif text_prediction != 'no_issue' and image_prediction != 'no_issue':
                    if text_confidence > image_confidence:
                        final_prediction = text_prediction
                        final_confidence = text_confidence
                        st.info("📝 Using text analysis (higher confidence)")
                    else:
                        final_prediction = image_prediction
                        final_confidence = image_confidence
                        st.info("📸 Using image analysis (higher confidence)")
                
                # CASE 3: CONFLICT - Image shows no issue but text describes problem
                elif image_prediction == 'no_issue' and text_prediction != 'no_issue':
                    # ALWAYS trust image when it shows good condition
                    final_prediction = 'no_issue'
                    final_confidence = image_confidence
                    st.warning("⚠️ **Conflicting Input Detected!**")
                    st.markdown(f"📸 **Image Analysis**: Shows good condition ({image_confidence:.1%} confidence)")
                    st.markdown(f"📝 **Text Analysis**: Describes '{text_prediction}' issue")
                    st.success("🤖 **AI Decision**: **TRUSTING IMAGE** - No issue detected in visual evidence")
                    st.markdown("💡 **Note**: Images are more reliable for verifying actual conditions")
                
                # CASE 4: Text shows no issue but image shows problem
                elif text_prediction == 'no_issue' and image_prediction != 'no_issue':
                    final_prediction = image_prediction
                    final_confidence = image_confidence
                    st.info("📸 Image shows issue despite normal text - using visual evidence")
            
            elif text_prediction:
                final_prediction = text_prediction
                final_confidence = text_confidence
            elif image_prediction:
                final_prediction = image_prediction
                final_confidence = image_confidence
            else:
                st.error("Unable to analyze the issue. Please try again.")
                return
            
            st.markdown("---")
            st.markdown("### 🎯 Final Classification")
            
            # Handle final result display
            if final_prediction == 'no_issue':
                st.success("✅ Excellent! No civic issue detected.")
                st.markdown("### 🎉 Overall Status: **NO ISSUES FOUND**")
                st.markdown("Your submission shows infrastructure in good condition:")
                st.markdown("- 🌟 No maintenance required")
                st.markdown("- 🌟 No department action needed")
                st.markdown("- 🌟 Thank you for keeping our city well-maintained!")
            else:
                dept_info = display_department_info(final_prediction, final_confidence)
        
        else:
            st.warning("Please provide either text description or upload an image to analyze.")
            return
        
        # Generate ticket and show next steps
        if 'dept_info' in locals() and dept_info:
            st.markdown("---")
            ticket_id = generate_ticket_id()
            
            st.success(f"**Ticket Generated:** {ticket_id}")
            
            st.markdown("### 📧 Next Steps:")
            st.markdown(f"""
            1. **Notification sent** to {dept_info['department']}
            2. **Expected response** within {dept_info['estimated_time']}
            3. **Track your ticket** using ID: `{ticket_id}`
            4. **Contact department** at: {dept_info['contact']}
            """)
            
            # Mock notification status
            st.info("📱 SMS notification sent to your registered mobile number")
            
    # Footer
    st.markdown("---")
    st.markdown("**Civic Issue Reporting System** | Powered by AI | Making cities better together 🌟")

if __name__ == "__main__":
    main()
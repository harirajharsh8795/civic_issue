"""
Test script to debug image classification issues
"""
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array
from PIL import Image
import numpy as np
import os

def test_image_classification():
    print("🔍 Testing Image Classification Model")
    print("=" * 50)
    
    # Load the model
    try:
        model = load_model('notebooks/best_image_classifier.h5')
        print("✅ Model loaded successfully")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return
    
    # Print model info
    print(f"📊 Model input shape: {model.input_shape}")
    print(f"📊 Model output shape: {model.output_shape}")
    
    # Class names based on training data folders (alphabetical order)
    class_names = ['garbage', 'open_manhole', 'potholes', 'road_normal', 'streetlight bad', 'streetlight good']
    print(f"📋 Expected classes: {class_names}")
    
    # Test with sample images from each category
    print("\n🧪 Testing with sample images...")
    print("-" * 50)
    
    test_folders = ['garbage', 'open_manhole', 'potholes', 'road_normal', 'streetlight bad', 'streetlight good']
    
    for folder in test_folders:
        folder_path = f'data/images/{folder}'
        if os.path.exists(folder_path):
            image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if image_files:
                # Test first image in folder
                test_image_path = os.path.join(folder_path, image_files[0])
                print(f"\n📂 Testing {folder}: {image_files[0]}")
                
                try:
                    # Load and preprocess image
                    image = Image.open(test_image_path).convert('RGB')
                    image = image.resize((224, 224))
                    image_array = img_to_array(image)
                    image_array = np.expand_dims(image_array, axis=0)
                    image_array = image_array / 255.0
                    
                    # Predict
                    predictions = model.predict(image_array, verbose=0)
                    predicted_class_idx = np.argmax(predictions[0])
                    confidence = float(np.max(predictions[0]))
                    predicted_class = class_names[predicted_class_idx]
                    
                    # Show results
                    print(f"   🎯 Expected: {folder}")
                    print(f"   🤖 Predicted: {predicted_class} (confidence: {confidence:.1%})")
                    
                    if predicted_class.replace(' ', '_') == folder.replace(' ', '_'):
                        print("   ✅ CORRECT")
                    else:
                        print("   ❌ INCORRECT")
                        
                    # Show top 3 predictions
                    print("   📊 Top 3 predictions:")
                    sorted_indices = np.argsort(predictions[0])[::-1]
                    for i in range(min(3, len(class_names))):
                        idx = sorted_indices[i]
                        print(f"      {i+1}. {class_names[idx]}: {predictions[0][idx]:.1%}")
                        
                except Exception as e:
                    print(f"   ❌ Error processing image: {e}")
            else:
                print(f"\n📂 {folder}: No images found")
        else:
            print(f"\n📂 {folder}: Folder not found")
    
    print("\n" + "=" * 50)
    print("🔍 Image classification test completed!")
    print("\nIf you see incorrect predictions, the model may need retraining")
    print("or the class mapping in civic_app.py may need adjustment.")

if __name__ == "__main__":
    test_image_classification()
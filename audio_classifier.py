"""
Audio-based Civic Issue Classification Module

This module provides functionality to classify civic issues from audio recordings
by extracting audio features and using a trained machine learning model.
"""

import numpy as np
import librosa
import pickle
import os
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Base path for models
MODELS_PATH = Path(__file__).parent / 'models'

def extract_audio_features(audio_path, sr=16000, n_mfcc=13):
    """
    Extract comprehensive audio features from an audio file.
    
    Args:
        audio_path (str): Path to the audio file
        sr (int): Sample rate for audio loading
        n_mfcc (int): Number of MFCC coefficients
    
    Returns:
        np.ndarray: Extracted feature vector
    """
    try:
        # Load audio file
        audio, sample_rate = librosa.load(audio_path, sr=sr)
        
        # Pad or trim audio to fixed length (3 seconds)
        fixed_length = sr * 3
        if len(audio) > fixed_length:
            audio = audio[:fixed_length]
        else:
            audio = np.pad(audio, (0, fixed_length - len(audio)), mode='constant')
        
        # Extract MFCC features
        mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=n_mfcc)
        mfcc_mean = np.mean(mfcc, axis=1)
        mfcc_std = np.std(mfcc, axis=1)
        
        # Extract spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
        zero_crossing_rate = librosa.feature.zero_crossing_rate(audio)
        
        # Extract rhythm features (handle tempo as scalar)
        tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
        if isinstance(tempo, np.ndarray):
            tempo = float(tempo[0]) if len(tempo) > 0 else 120.0
        else:
            tempo = float(tempo) if tempo else 120.0
        
        # Combine all features - ensure all are 1D
        features = np.concatenate([
            mfcc_mean.flatten(),
            mfcc_std.flatten(),
            [float(np.mean(spectral_centroids))],
            [float(np.mean(spectral_rolloff))],
            [float(np.mean(zero_crossing_rate))],
            [tempo]
        ])
        
        return features
    
    except Exception as e:
        print(f"Error processing {audio_path}: {e}")
        # Return zero features if error
        return np.zeros(n_mfcc * 2 + 4)

def load_audio_models():
    """
    Load the trained audio classification models and metadata.
    
    Returns:
        tuple: (model, label_encoder, metadata)
    """
    try:
        # Load traditional model
        model_path = MODELS_PATH / 'audio_civic_classifier_traditional.pkl'
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        # Load label encoder
        encoder_path = MODELS_PATH / 'audio_label_encoder.pkl'
        with open(encoder_path, 'rb') as f:
            label_encoder = pickle.load(f)
        
        # Load metadata
        metadata_path = MODELS_PATH / 'audio_model_metadata.pkl'
        with open(metadata_path, 'rb') as f:
            metadata = pickle.load(f)
        
        return model, label_encoder, metadata
    
    except Exception as e:
        print(f"Error loading audio models: {e}")
        return None, None, None

def predict_audio_civic_issue(audio_path):
    """
    Predict civic issue category from an audio file.
    
    Args:
        audio_path (str): Path to the audio file
    
    Returns:
        tuple: (predicted_category, confidence, model_info)
    """
    try:
        # Load models
        model, label_encoder, metadata = load_audio_models()
        
        if model is None:
            return 'error', 0.0, 'model_not_found'
        
        # Extract features
        features = extract_audio_features(audio_path)
        features = features.reshape(1, -1)
        
        # Predict
        predicted_class = model.predict(features)[0]
        probabilities = model.predict_proba(features)[0]
        confidence = probabilities[predicted_class]
        
        # Convert to category name
        predicted_category = label_encoder.inverse_transform([predicted_class])[0]
        
        return predicted_category, confidence, 'traditional_ml'
    
    except Exception as e:
        print(f"Error predicting audio: {e}")
        return 'error', 0.0, 'prediction_error'

def classify_audio_civic_issue(audio_path):
    """
    Simple interface for civic app integration.
    Maps model predictions to civic app categories.
    
    Args:
        audio_path (str): Path to the audio file
    
    Returns:
        tuple: (mapped_category, confidence)
    """
    category, confidence, _ = predict_audio_civic_issue(audio_path)
    
    # Map to civic app categories
    category_mapping = {
        'garbage': 'garbage',
        'pothole': 'pothole', 
        'streetlight': 'streetlight',
        'water_supply': 'water_supply',
        'no_issue': 'no_issue',
        'open_manhole': 'open_manhole',
        'error': 'general'
    }
    
    mapped_category = category_mapping.get(category, 'general')
    return mapped_category, confidence

def get_supported_categories():
    """
    Get list of supported audio classification categories.
    
    Returns:
        list: List of supported categories
    """
    try:
        _, label_encoder, _ = load_audio_models()
        if label_encoder is not None:
            return list(label_encoder.classes_)
        else:
            return ['garbage', 'pothole', 'streetlight', 'water_supply', 'no_issue', 'open_manhole']
    except:
        return ['garbage', 'pothole', 'streetlight', 'water_supply', 'no_issue', 'open_manhole']

def get_model_info():
    """
    Get information about the trained model.
    
    Returns:
        dict: Model information and statistics
    """
    try:
        _, _, metadata = load_audio_models()
        if metadata is not None:
            return {
                'model_type': metadata.get('model_type', 'unknown'),
                'accuracy': metadata.get('accuracy', 0.0),
                'training_samples': metadata.get('num_samples', 0),
                'categories': metadata.get('classes', []),
                'dataset_info': metadata.get('dataset_info', {})
            }
        else:
            return {'error': 'Model metadata not found'}
    except Exception as e:
        return {'error': f'Failed to load model info: {e}'}

# Example usage and testing
if __name__ == "__main__":
    print("Audio Civic Issue Classifier")
    print("=" * 40)
    
    # Get model info
    info = get_model_info()
    print(f"Model Info: {info}")
    
    # Get supported categories
    categories = get_supported_categories()
    print(f"Supported categories: {categories}")
    
    # Test with sample file (if available)
    test_audio_path = "data/audio/clips/common_voice_hi_23795238.mp3"
    if os.path.exists(test_audio_path):
        print(f"\nTesting with: {test_audio_path}")
        category, confidence = classify_audio_civic_issue(test_audio_path)
        print(f"Predicted category: {category}")
        print(f"Confidence: {confidence:.4f}")
    else:
        print(f"\nTest audio file not found: {test_audio_path}")
        print("Audio classifier is ready for integration!")
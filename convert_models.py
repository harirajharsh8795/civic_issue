#!/usr/bin/env python3
"""
Convert pickle files to joblib format for better compatibility
"""

import pickle
import joblib
import os
from pathlib import Path

def convert_pickle_to_joblib(pickle_file_path, joblib_file_path):
    """Convert a pickle file to joblib format"""
    try:
        print(f"Converting {pickle_file_path} to {joblib_file_path}...")
        
        # Load from pickle
        with open(pickle_file_path, 'rb') as f:
            data = pickle.load(f)
        
        # Save as joblib
        joblib.dump(data, joblib_file_path)
        print(f"✅ Successfully converted {pickle_file_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error converting {pickle_file_path}: {e}")
        return False

def main():
    models_dir = Path("models")
    
    # List of pickle files to convert
    pickle_files = [
        "text_classifier.pkl",
        "tfidf_vectorizer.pkl", 
        "audio_civic_classifier_traditional.pkl",
        "audio_label_encoder.pkl",
        "audio_model_metadata.pkl"
    ]
    
    print("🔄 Converting pickle files to joblib format...")
    success_count = 0
    
    for pickle_file in pickle_files:
        pickle_path = models_dir / pickle_file
        joblib_path = models_dir / pickle_file.replace('.pkl', '.joblib')
        
        if pickle_path.exists():
            if convert_pickle_to_joblib(pickle_path, joblib_path):
                success_count += 1
        else:
            print(f"⚠️ File not found: {pickle_path}")
    
    print(f"\n✅ Successfully converted {success_count}/{len(pickle_files)} files")
    print("🎯 Models are now ready for joblib loading!")

if __name__ == "__main__":
    main()
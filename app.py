"""
Civic Issue Reporting System - Streamlit Deployment Version
AI-Powered Civic Issue Classification & Reporting
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
from PIL import Image
import tensorflow as tf
import cv2
import re
from datetime import datetime
import os
import tempfile
import uuid

# Page configuration - MUST be first Streamlit command
st.set_page_config(
    page_title="Civic AI - Issue Reporter",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/harirajharsh8795/civic_issue',
        'Report a bug': "https://github.com/harirajharsh8795/civic_issue/issues",
        'About': "AI-powered civic issue classification system"
    }
)

# Constants
DEPARTMENT_MAPPING = {
    'pothole': {
        'department': 'Public Works Department',
        'priority': 'High',
        'color': '#FF6B6B',
        'icon': '🛣️'
    },
    'garbage': {
        'department': 'Sanitation Department', 
        'priority': 'Medium',
        'color': '#4ECDC4',
        'icon': '🗑️'
    },
    'streetlight': {
        'department': 'Electrical Department',
        'priority': 'Medium', 
        'color': '#45B7D1',
        'icon': '💡'
    },
    'open_manhole': {
        'department': 'Public Safety Department',
        'priority': 'Critical',
        'color': '#FF0000',
        'icon': '⚠️'
    },
    'road_normal': {
        'department': 'No Action Required',
        'priority': 'Low',
        'color': '#96CEB4',
        'icon': '✅'
    }
}

@st.cache_resource
def load_models():
    """Load all ML models with caching"""
    models = {}
    
    try:
        # Load image model
        if os.path.exists('notebooks/best_image_classifier.h5'):
            models['image'] = tf.keras.models.load_model('notebooks/best_image_classifier.h5', compile=False)
            st.success("✅ Image classification model loaded")
        else:
            st.warning("⚠️ Image model not found")
            
        # Load text models
        if os.path.exists('models/text_classifier.pkl'):
            models['text_classifier'] = joblib.load('models/text_classifier.pkl')
            models['tfidf_vectorizer'] = joblib.load('models/tfidf_vectorizer.pkl')
            st.success("✅ Text classification models loaded")
        else:
            st.warning("⚠️ Text models not found")
            
    except Exception as e:
        st.error(f"❌ Error loading models: {str(e)}")
        
    return models

def preprocess_image(image, target_size=(224, 224)):
    """Preprocess image for model prediction"""
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    image = image.resize(target_size)
    image_array = np.array(image)
    image_array = np.expand_dims(image_array, axis=0)
    image_array = image_array.astype('float32') / 255.0
    
    return image_array

def predict_image_category(image, model):
    """Predict category from image"""
    try:
        preprocessed = preprocess_image(image)
        predictions = model.predict(preprocessed, verbose=0)
        
        categories = ['garbage', 'open_manhole', 'potholes', 'road_normal', 'streetlight bad']
        category_mapping = {
            'potholes': 'pothole',
            'streetlight bad': 'streetlight',
            'garbage': 'garbage',
            'open_manhole': 'open_manhole',
            'road_normal': 'road_normal'
        }
        
        predicted_idx = np.argmax(predictions[0])
        category = categories[predicted_idx]
        confidence = float(predictions[0][predicted_idx])
        
        mapped_category = category_mapping.get(category, category)
        return mapped_category, confidence
        
    except Exception as e:
        st.error(f"Error in image prediction: {str(e)}")
        return None, 0

def predict_text_category(text, classifier, vectorizer):
    """Predict category from text"""
    try:
        text_vectorized = vectorizer.transform([text])
        prediction = classifier.predict(text_vectorized)[0]
        confidence = float(max(classifier.predict_proba(text_vectorized)[0]))
        
        return prediction, confidence
        
    except Exception as e:
        st.error(f"Error in text prediction: {str(e)}")
        return None, 0

def generate_ticket_id():
    """Generate unique ticket ID"""
    return f"CIV-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"

def main():
    """Main Streamlit application"""
    
    # Header
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🏛️ Civic AI - Issue Reporter")
        st.markdown("### AI-Powered Civic Issue Classification")
        st.markdown("---")
    
    # Load models
    with st.spinner("🔄 Loading AI models..."):
        models = load_models()
    
    if not models:
        st.error("❌ Models could not be loaded. Please check the model files.")
        st.stop()
    
    # Sidebar
    st.sidebar.markdown("## 📋 How to Use")
    st.sidebar.markdown("""
    1. **Choose Input Method**: Select text, image, or both
    2. **Submit Issue**: Provide description and/or upload image  
    3. **Get Classification**: AI analyzes and categorizes your issue
    4. **Track Progress**: Use the ticket ID to follow up
    """)
    
    st.sidebar.markdown("## 🎯 Supported Issues")
    for category, info in DEPARTMENT_MAPPING.items():
        if category != 'road_normal':
            st.sidebar.markdown(f"**{info['icon']} {category.replace('_', ' ').title()}**")
            st.sidebar.markdown(f"└ {info['department']}")
    
    # Main interface
    input_method = st.radio(
        "📝 Choose your input method:",
        ["📝 Text Description", "📸 Upload Image", "📸📝 Both Image and Text"],
        horizontal=True
    )
    
    # Initialize variables
    text_input = None
    image_input = None
    
    # Input sections
    if input_method in ["📝 Text Description", "📸📝 Both Image and Text"]:
        st.markdown("### 📝 Describe the Issue")
        text_input = st.text_area(
            "Please describe the civic issue:",
            placeholder="Example: There is a large pothole on Main Street near the traffic light that is causing damage to vehicles...",
            height=100
        )
    
    if input_method in ["📸 Upload Image", "📸📝 Both Image and Text"]:
        st.markdown("### 📸 Upload Image")
        image_input = st.file_uploader(
            "Choose an image file:",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear photo of the civic issue"
        )
        
        if image_input:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.image(image_input, caption="Uploaded Image", use_container_width=True)
    
    # Additional information
    with st.expander("📍 Additional Information (Optional)"):
        col1, col2 = st.columns(2)
        with col1:
            location = st.text_input("📍 Location:", placeholder="Street name, landmark, etc.")
            urgency = st.select_slider(
                "⚡ Urgency Level:",
                options=["Low", "Medium", "High", "Critical"],
                value="Medium"
            )
        with col2:
            contact = st.text_input("📞 Contact (Optional):", placeholder="Phone or email")
            category_hint = st.selectbox(
                "💡 Issue Type Hint:",
                ["Auto-detect"] + list(DEPARTMENT_MAPPING.keys())
            )
    
    # Analysis button
    if st.button("🔍 Analyze Issue", type="primary", use_container_width=True):
        if not text_input and not image_input:
            st.error("❌ Please provide either text description or image!")
            return
        
        with st.spinner("🤖 AI is analyzing your issue..."):
            results = []
            
            # Text analysis
            if text_input and 'text_classifier' in models:
                category, confidence = predict_text_category(
                    text_input, 
                    models['text_classifier'], 
                    models['tfidf_vectorizer']
                )
                if category:
                    results.append(('text', category, confidence))
            
            # Image analysis  
            if image_input and 'image' in models:
                image = Image.open(image_input)
                category, confidence = predict_image_category(image, models['image'])
                if category:
                    results.append(('image', category, confidence))
            
            if results:
                # Choose best prediction
                best_result = max(results, key=lambda x: x[2])
                analysis_type, predicted_category, confidence = best_result
                
                # Display results
                st.markdown("## 🎯 Analysis Results")
                
                dept_info = DEPARTMENT_MAPPING.get(predicted_category, {})
                
                # Result cards
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                    <div style="background-color: {dept_info.get('color', '#gray')}; padding: 20px; border-radius: 10px; color: white; text-align: center;">
                        <h3>{dept_info.get('icon', '🏛️')} Category</h3>
                        <h2>{predicted_category.replace('_', ' ').title()}</h2>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div style="background-color: #4CAF50; padding: 20px; border-radius: 10px; color: white; text-align: center;">
                        <h3>🎯 Confidence</h3>
                        <h2>{confidence:.1%}</h2>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div style="background-color: #2196F3; padding: 20px; border-radius: 10px; color: white; text-align: center;">
                        <h3>⚡ Priority</h3>
                        <h2>{dept_info.get('priority', 'Medium')}</h2>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Ticket information
                st.markdown("## 🎫 Ticket Information")
                ticket_id = generate_ticket_id()
                
                ticket_col1, ticket_col2 = st.columns(2)
                with ticket_col1:
                    st.info(f"""
                    **🎫 Ticket ID:** `{ticket_id}`  
                    **📅 Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  
                    **🏢 Department:** {dept_info.get('department', 'General')}  
                    **📍 Location:** {location or 'Not specified'}
                    """)
                
                with ticket_col2:
                    st.success(f"""
                    **✅ Status:** Submitted Successfully  
                    **📊 Analysis Method:** {analysis_type.title()} Classification  
                    **⚡ Urgency:** {urgency}  
                    **📞 Contact:** {contact or 'Not provided'}
                    """)
                
                # Next steps
                st.markdown("## 📋 Next Steps")
                st.markdown(f"""
                1. **✅ Issue Recorded:** Your issue has been classified and assigned to {dept_info.get('department', 'the appropriate department')}
                2. **📱 Save Ticket ID:** Keep `{ticket_id}` for tracking
                3. **⏰ Expected Response:** {dept_info.get('priority', 'Medium')} priority issues typically receive attention within:
                   - Critical: 2-4 hours
                   - High: 1-2 days  
                   - Medium: 3-5 days
                   - Low: 1-2 weeks
                4. **📞 Follow Up:** Contact the department directly if urgent
                """)
                
                # Download report
                if st.button("📄 Download Report", use_container_width=True):
                    report_data = {
                        'Ticket ID': ticket_id,
                        'Category': predicted_category,
                        'Department': dept_info.get('department', 'General'),
                        'Priority': dept_info.get('priority', 'Medium'),
                        'Confidence': f"{confidence:.1%}",
                        'Date': datetime.now().strftime('%Y-%m-%d %H:%M'),
                        'Location': location or 'Not specified',
                        'Urgency': urgency,
                        'Description': text_input or 'Image only submission',
                        'Analysis Method': analysis_type.title()
                    }
                    
                    df = pd.DataFrame([report_data])
                    csv = df.to_csv(index=False)
                    st.download_button(
                        "📥 Download CSV Report",
                        csv,
                        f"civic_issue_report_{ticket_id}.csv",
                        "text/csv",
                        use_container_width=True
                    )
            else:
                st.error("❌ Could not analyze the issue. Please try again.")
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align: center; color: #666;">
            <p>🏛️ <strong>Civic AI</strong> - Making cities smarter through AI</p>
            <p>Built with ❤️ using Streamlit | 
            <a href="https://github.com/harirajharsh8795/civic_issue" target="_blank">GitHub</a> | 
            <a href="https://48582ae0786a.ngrok-free.app/docs" target="_blank">API Docs</a>
            </p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
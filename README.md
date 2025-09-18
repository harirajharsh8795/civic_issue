# 🏛️ Civic Issue Reporting System

A comprehensive AI-powered civic issue reporting system that classifies civic complaints using both text and image analysis to automatically route issues to the appropriate municipal departments.

## 🌟 Features

- **Multi-modal Classification**: Analyze both text descriptions and images
- **Automatic Department Routing**: Smart assignment to relevant municipal departments
- **Priority Assessment**: Automatic priority levels based on issue type
- **Ticket Generation**: Unique tracking IDs for each reported issue
- **Real-time Processing**: Instant classification and routing
- **User-friendly Interface**: Clean, intuitive web interface

## 🎯 Supported Issue Categories

| Category | Department | Priority | Icon |
|----------|------------|----------|------|
| Potholes | Public Works Department | High | 🛣️ |
| Garbage Collection | Sanitation Department | Medium | 🗑️ |
| Street Lighting | Electrical Department | Medium | 💡 |
| Open Manholes | Public Safety & Works Department | Critical | ⚠️ |
| Road Maintenance | Public Works Department | Low | 🛤️ |
| Cardboard/Recycling | Recycling Department | Low | 📦 |

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ 
- Trained ML models (text_classifier.pkl, tfidf_vectorizer.pkl, best_image_classifier.h5)

### Installation

1. **Clone or download the project:**
   ```bash
   cd civic_ai_projects
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python run_app.py
   ```
   
   Or directly with Streamlit:
   ```bash
   streamlit run civic_app.py
   ```

4. **Open your browser:**
   Navigate to `http://localhost:8501`

## 📱 How to Use

### Method 1: Text Description
1. Select "📝 Describe in Text"
2. Enter a description of the civic issue
3. Click "🔍 Analyze Issue"
4. View department assignment and ticket details

### Method 2: Image Upload
1. Select "📸 Upload Image"
2. Upload a clear photo of the civic issue
3. Click "🔍 Analyze Issue"
4. View classification results and department routing

### Method 3: Combined Analysis
1. Select "📸📝 Both Image and Text"
2. Provide both image and text description
3. System uses the prediction with higher confidence
4. Get comprehensive analysis results

## 🧠 AI Models

### Text Classification
- **Model**: Linear SVM with TF-IDF vectorization
- **Features**: 10,000 max features, 1-3 n-grams
- **Performance**: 100% accuracy on test set
- **Language Support**: English and Hindi

### Image Classification
- **Model**: MobileNetV2 (transfer learning)
- **Architecture**: Pre-trained CNN + custom classification layers
- **Input Size**: 224×224 pixels
- **Performance**: 93-95% accuracy

## 🏗️ System Architecture

```
User Input (Text/Image)
       ↓
   Preprocessing
       ↓
   AI Classification
       ↓
  Department Mapping
       ↓
  Ticket Generation
       ↓
   Notification
```

## 📁 Project Structure

```
civic_ai_projects/
├── civic_app.py              # Main Streamlit application
├── run_app.py               # App launcher script
├── requirements.txt         # Python dependencies
├── models/
│   ├── text_classifier.pkl    # Trained text classifier
│   └── tfidf_vectorizer.pkl   # TF-IDF vectorizer
├── notebooks/
│   ├── text_classifier.ipynb     # Text model training
│   ├── image_classification.ipynb # Image model training
│   ├── best_image_classifier.h5   # Trained image model
│   └── complaints_dataset.csv     # Training data
└── data/
    ├── images/              # Image training data
    └── audio/              # Audio data (future use)
```

## 🔧 Configuration

### Department Mapping
Departments and their configurations are defined in `DEPARTMENT_MAPPING` within `civic_app.py`:

```python
DEPARTMENT_MAPPING = {
    'pothole': {
        'department': 'Public Works Department',
        'priority': 'High',
        'estimated_time': '2-3 days',
        'contact': 'pwd@city.gov.in',
        'icon': '🛣️'
    },
    # ... other categories
}
```

### Model Paths
- Text models: `models/text_classifier.pkl`, `models/tfidf_vectorizer.pkl`
- Image model: `notebooks/best_image_classifier.h5`

## 📊 Performance Metrics

### Text Classification
- **Accuracy**: 100%
- **Precision**: 1.00 (all categories)
- **Recall**: 1.00 (all categories)
- **F1-Score**: 1.00 (all categories)

### Image Classification
- **Training Accuracy**: ~95%
- **Validation Accuracy**: ~87% (best epoch)
- **Categories**: 6 classes
- **Dataset**: 5,436 training + 1,356 validation images

## 🚨 Troubleshooting

### Common Issues

1. **Models not found error:**
   - Ensure model files are in the correct directories
   - Run training notebooks to generate models

2. **Import errors:**
   - Install all requirements: `pip install -r requirements.txt`
   - Check Python version compatibility

3. **App won't start:**
   - Verify virtual environment is activated
   - Check port 8501 is available

4. **Image upload issues:**
   - Supported formats: JPG, JPEG, PNG
   - Maximum file size depends on Streamlit settings

## 🔮 Future Enhancements

- [ ] Audio complaint analysis
- [ ] GPS location integration
- [ ] Real-time notifications to departments
- [ ] Issue tracking dashboard
- [ ] Multi-language support
- [ ] Mobile app version
- [ ] Integration with municipal systems
- [ ] Analytics and reporting

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is designed for educational and municipal use.

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review model training notebooks
- Test with sample data

---

**Built with ❤️ for smarter cities** 🌆
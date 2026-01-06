# Pneumonia Detection System

An AI-powered web application for detecting pneumonia from chest X-ray images using deep learning.

## Features

- **AI-Powered Detection**: Uses a trained ResNet50 model to analyze chest X-rays
- **Real-time Analysis**: Instant results with confidence scores
- **User-Friendly Interface**: Modern web interface with drag-and-drop upload
- **Detailed Results**: Shows probability breakdown for Normal vs Pneumonia
- **Medical Grade**: Designed to assist healthcare professionals

## Technology Stack

- **Backend**: FastAPI (Python)
- **AI Model**: ResNet50 (PyTorch)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Image Processing**: PIL (Pillow)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Vijaykrishna30/heart_disease_detection-2.git
cd heart_disease_detection-2
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

4. Open your browser and navigate to:
- http://localhost:8000
- http://127.0.0.1:8000

## Usage

1. **Upload Image**: Click "Choose File" or drag and drop a chest X-ray image
2. **Analysis**: The AI model will process the image automatically
3. **Results**: View the prediction with confidence scores and probability breakdown
4. **Repeat**: Click "Analyze Another Image" to test more images

## Model Information

- **Architecture**: ResNet50 with custom classification head
- **Classes**: Normal, Pneumonia
- **Input Size**: 224x224 pixels
- **Preprocessing**: Normalization with ImageNet statistics

## API Endpoints

- `GET /`: Main web interface
- `POST /predict`: Upload image for prediction
- `GET /health`: Health check endpoint

## File Structure

```
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── resnet50_model.pth   # Trained model weights
├── templates/
│   └── index.html       # Web interface
├── static/
│   ├── script.js        # Frontend JavaScript
│   └── style.css        # Styling
└── README.md           # Documentation
```

## Requirements

- Python 3.8+
- PyTorch
- FastAPI
- Uvicorn
- PIL (Pillow)
- NumPy < 2.0.0

## Important Notes

⚠️ **Medical Disclaimer**: This tool is for educational and research purposes only. It should not replace professional medical diagnosis. Always consult with qualified healthcare professionals for medical decisions.

## License

This project is for educational purposes only.
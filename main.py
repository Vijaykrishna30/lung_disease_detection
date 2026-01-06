from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import io
import base64
import json
from typing import Dict, Any
import os

app = FastAPI(title="Pneumonia Detection API", description="AI-powered chest X-ray analysis")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Model configuration
MODEL_PATH = "resnet50_model.pth"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CLASS_NAMES = ["NORMAL", "PNEUMONIA"]

# Image preprocessing pipeline
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

class PneumoniaModel:
    def __init__(self):
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load the trained ResNet50 model"""
        try:
            # Initialize ResNet50 architecture
            self.model = models.resnet50(pretrained=False)
            
            # Modify final layer to match training setup
            self.model.fc = nn.Sequential(
                nn.Linear(self.model.fc.in_features, 256),
                nn.ReLU(),
                nn.Dropout(0.5),
                nn.Linear(256, 2)
            )
            
            # Load trained weights
            self.model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
            self.model.to(DEVICE)
            self.model.eval()
            
            print(f"✅ Pneumonia model loaded successfully on {DEVICE}")
            
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Model loading failed: {str(e)}")
    
    def predict(self, image: Image.Image) -> Dict[str, Any]:
        """Make prediction on input image"""
        try:
            # Preprocess image
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            input_tensor = transform(image).unsqueeze(0).to(DEVICE)
            
            # Make prediction
            with torch.no_grad():
                outputs = self.model(input_tensor)
                probabilities = torch.softmax(outputs, dim=1)
                confidence, predicted_class = torch.max(probabilities, 1)
                
                # Get individual class probabilities
                normal_prob = probabilities[0][0].item()
                pneumonia_prob = probabilities[0][1].item()
                
                prediction = CLASS_NAMES[predicted_class.item()]
                confidence_score = confidence.item()
                
                return {
                    "prediction": prediction,
                    "confidence": round(confidence_score * 100, 2),
                    "probabilities": {
                        "NORMAL": round(normal_prob * 100, 2),
                        "PNEUMONIA": round(pneumonia_prob * 100, 2)
                    },
                    "status": "success"
                }
                
        except Exception as e:
            return {
                "prediction": None,
                "confidence": 0,
                "probabilities": {"NORMAL": 0, "PNEUMONIA": 0},
                "status": "error",
                "error": str(e)
            }

# Initialize model
model_instance = PneumoniaModel()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/predict")
async def predict_pneumonia(file: UploadFile = File(...)):
    """API endpoint for pneumonia prediction"""
    
    print(f"📤 Received file: {file.filename}, Content-Type: {file.content_type}")
    
    # Validate file type
    if not file.content_type.startswith('image/'):
        print(f"❌ Invalid file type: {file.content_type}")
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read and process image
        contents = await file.read()
        print(f"📊 File size: {len(contents)} bytes")
        
        image = Image.open(io.BytesIO(contents))
        print(f"🖼️ Image size: {image.size}, Mode: {image.mode}")
        
        # Make prediction
        print("🔮 Making prediction...")
        result = model_instance.predict(image)
        print(f"✅ Prediction result: {result['prediction']} ({result['confidence']}%)")
        
        # Convert image to base64 for display
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        result["image_data"] = f"data:image/jpeg;base64,{img_base64}"
        result["filename"] = file.filename
        
        return result
        
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model_instance.model is not None,
        "device": str(DEVICE)
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Pneumonia Detection Server...")
    print("📍 Access the application at: http://localhost:8000")
    print("📍 Alternative URL: http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
import os
from pathlib import Path
import platform

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Directories
DATA_DIR = BASE_DIR / 'data'
MEDICINES_DIR = DATA_DIR / 'medicines'
MODELS_DIR = BASE_DIR / 'trained_models'
UPLOAD_DIR = BASE_DIR / 'uploads'
DATABASE_DIR = DATA_DIR

# Create directories if they don't exist
for dir_path in [DATA_DIR, MEDICINES_DIR, MODELS_DIR, UPLOAD_DIR, DATABASE_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Model configurations
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001

# Medicine classes (expandable based on your data)
MEDICINE_CLASSES = [
    'Paracetamol', 'Aspirin', 'Ibuprofen', 'Amoxicillin',
    'Cetirizine', 'Omeprazole', 'Metformin', 'Atorvastatin',
    'Vitamin_D', 'Calcium', 'Multivitamin', 'Cough_Syrup',
    'Antacid', 'Pain_Relief', 'Antibiotic_Cream', 'Eye_Drops',
    'Insulin', 'Blood_Pressure', 'Diabetes', 'Heart_Medicine'
]

# Tesseract OCR Configuration - Auto-detect based on OS
def get_tesseract_path():
    """Auto-detect Tesseract installation path"""
    system = platform.system()
    
    # Common paths for different operating systems
    paths = []
    
    if system == 'Windows':
        paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe'
        ]
    elif system == 'Darwin':  # macOS
        paths = [
            '/usr/local/bin/tesseract',
            '/opt/homebrew/bin/tesseract',
            '/usr/bin/tesseract'
        ]
    else:  # Linux
        paths = [
            '/usr/bin/tesseract',
            '/usr/local/bin/tesseract'
        ]
    
    # Check which path exists
    for path in paths:
        if os.path.exists(path):
            return path
    
    # If none found, return default and let user configure
    print("⚠️ Warning: Tesseract not found. OCR features may not work.")
    print("Please install Tesseract OCR:")
    print("  Windows: https://github.com/UB-Mannheim/tesseract/wiki")
    print("  macOS: brew install tesseract")
    print("  Linux: sudo apt-get install tesseract-ocr")
    
    return 'tesseract'  # Will use system PATH

TESSERACT_PATH = get_tesseract_path()

# Thresholds
EXPIRY_WARNING_DAYS = 60
LOW_STOCK_THRESHOLD = 10
REORDER_SAFETY_STOCK_DAYS = 14
REORDER_LEAD_TIME_DAYS = 7

# API Configuration
API_HOST = '0.0.0.0'
API_PORT = 5000
API_DEBUG = True

# Database Configuration
DATABASE_PATH = DATABASE_DIR / 'inventory.db'

# Model Paths
MEDICINE_DETECTOR_PATH = MODELS_DIR / 'medicine_detector.h5'
STOCK_PREDICTOR_PATH = MODELS_DIR / 'stock_predictor.h5'
CLASS_NAMES_PATH = MODELS_DIR / 'class_names.txt'

# Image Processing
MAX_IMAGE_SIZE = 1920  # Maximum dimension for uploaded images
IMAGE_QUALITY = 95  # JPEG quality for saved images

# Logging
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / 'app.log'

# Print configuration on import
print("=" * 60)
print("Configuration Loaded Successfully")
print("=" * 60)
print(f"Base Directory: {BASE_DIR}")
print(f"Data Directory: {DATA_DIR}")
print(f"Models Directory: {MODELS_DIR}")
print(f"Database: {DATABASE_PATH}")
print(f"Tesseract: {TESSERACT_PATH}")
print("=" * 60)
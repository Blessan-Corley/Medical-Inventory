"""
Setup Script for Medicine Inventory System (Windows)
Run this first to set up your environment
"""

import os
import sys
from pathlib import Path
import subprocess

def create_directories():
    """Create required directories"""
    print("📁 Creating directory structure...")
    
    directories = [
        'data',
        'data/medicines',
        'uploads',
        'trained_models',
        'logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {directory}")
    
    print("✅ Directories created successfully!\n")

def check_python_version():
    """Check Python version"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    
    if version.major == 3 and 8 <= version.minor <= 10:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ⚠️ Python {version.major}.{version.minor}.{version.micro}")
        print("  Recommended: Python 3.8-3.10")
        return True  # Continue anyway

def check_tesseract():
    """Check Tesseract installation"""
    print("\n🔍 Checking Tesseract OCR...")
    
    tesseract_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    ]
    
    found = False
    for path in tesseract_paths:
        if os.path.exists(path):
            print(f"  ✓ Found at: {path}")
            found = True
            break
    
    if not found:
        print("  ⚠️ Tesseract not found!")
        print("  Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("  OCR features may not work without it.\n")
    else:
        print("  ✅ Tesseract installed!\n")
    
    return found

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    print("This may take 5-10 minutes...\n")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("\n✅ Dependencies installed successfully!\n")
        return True
    except subprocess.CalledProcessError:
        print("\n❌ Failed to install dependencies")
        print("Try manually: pip install -r requirements.txt\n")
        return False

def create_sample_readme():
    """Create README file"""
    print("📝 Creating README...")
    
    readme_content = """# Medicine Inventory System

## 🚀 Quick Start (Windows)

### 1. Initial Setup
```bash
python setup.py
```

### 2. Populate Database & Train Models
```bash
python train_models.py
```
Choose option 4 (Train All)

### 3. Start Backend
```bash
python backend/app.py
```
Backend runs on: http://localhost:5000

### 4. Start Frontend (New Terminal)
```bash
streamlit run frontend/dashboard.py
```
Dashboard opens automatically in browser

## 📁 Project Structure
```
medicine-inventory/
├── backend/          # Flask API
├── frontend/         # Streamlit Dashboard
├── data/            # Database and images
├── trained_models/  # ML models
└── uploads/         # Uploaded images
```

## 🔧 Troubleshooting

**Backend won't start:**
- Check if port 5000 is free
- Ensure virtual environment is activated

**Frontend shows connection error:**
- Make sure backend is running first
- Check http://localhost:5000/api/health

**OCR not working:**
- Install Tesseract OCR
- Check path in backend/config.py

## 📚 Features
- 📸 Automatic medicine detection from images
- 📅 Expiry date extraction (OCR)
- 📊 Stock level monitoring
- 📈 Demand prediction (AI)
- 🔔 Low stock & expiry alerts
"""
    
    with open('README.md', 'w') as f:
        f.write(readme_content)
    
    print("  ✓ README.md created\n")

def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║   MEDICINE INVENTORY SYSTEM - WINDOWS SETUP                ║
╚════════════════════════════════════════════════════════════╝
""")
    
    # Run setup steps
    check_python_version()
    create_directories()
    check_tesseract()
    
    print("\n" + "="*60)
    install = input("Install Python dependencies now? (y/n): ").lower()
    
    if install == 'y':
        install_dependencies()
    else:
        print("⚠️ Skipped dependency installation")
        print("Install manually: pip install -r requirements.txt\n")
    
    create_sample_readme()
    
    print("="*60)
    print("✅ SETUP COMPLETE!")
    print("="*60)
    print("\n📝 Next Steps:")
    print("1. Add medicine images to data/medicines/ (optional)")
    print("2. Run: python train_models.py")
    print("3. Run backend: python backend/app.py")
    print("4. Run frontend: streamlit run frontend/dashboard.py")
    print("\n" + "="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
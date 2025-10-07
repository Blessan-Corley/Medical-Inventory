train_models.py """
Training Script for Medicine Inventory System
Run this to train your models before starting the application
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Add backend to path
sys.path.append(str(Path(__file__).parent / 'backend'))

from models.medicine_detector import MedicineDetector
from models.stock_predictor import StockPredictor
from utils.data_generator import generate_consumption_data, generate_medicine_dataset
from database import InventoryDatabase
from config import *

def train_medicine_detector():
    """Train the medicine detection model"""
    print("\n" + "="*60)
    print("TRAINING MEDICINE DETECTOR")
    print("="*60)
    
    # Check if data directory exists and has subdirectories
    if not MEDICINES_DIR.exists():
        print(f"❌ Medicine data directory not found: {MEDICINES_DIR}")
        print("\n📁 Please create the following structure:")
        print(f"{MEDICINES_DIR}/")
        print("  ├── Paracetamol/")
        print("  │   ├── img1.jpg")
        print("  │   ├── img2.jpg")
        print("  │   └── ...")
        print("  ├── Aspirin/")
        print("  │   ├── img1.jpg")
        print("  │   └── ...")
        print("  └── ...")
        return False
    
    # Check for subdirectories
    subdirs = [d for d in MEDICINES_DIR.iterdir() if d.is_dir()]
    if len(subdirs) == 0:
        print(f"❌ No medicine categories found in {MEDICINES_DIR}")
        print("Please create subdirectories for each medicine type")
        return False
    
    print(f"✓ Found {len(subdirs)} medicine categories")
    for subdir in subdirs:
        img_count = len(list(subdir.glob('*.jpg')) + list(subdir.glob('*.png')))
        print(f"  - {subdir.name}: {img_count} images")
    
    # Initialize detector
    detector = MedicineDetector(num_classes=len(subdirs))
    detector.build_model()
    
    print("\n📊 Preparing data...")
    train_gen, val_gen = detector.prepare_data(str(MEDICINES_DIR))
    
    print(f"✓ Training samples: {train_gen.samples}")
    print(f"✓ Validation samples: {val_gen.samples}")
    
    # Train
    print("\n🚀 Starting training...")
    print("This may take 10-30 minutes depending on your hardware")
    
    history = detector.train(train_gen, val_gen, epochs=30)
    
    # Save model
    print("\n💾 Saving model...")
    detector.save_model()
    
    print(f"✓ Model saved to {MODELS_DIR / 'medicine_detector.h5'}")
    print(f"✓ Final accuracy: {history.history['accuracy'][-1]:.2%}")
    print(f"✓ Final validation accuracy: {history.history['val_accuracy'][-1]:.2%}")
    
    return True

def train_stock_predictor():
    """Train the stock prediction model"""
    print("\n" + "="*60)
    print("TRAINING STOCK PREDICTOR")
    print("="*60)
    
    # Generate synthetic consumption data
    print("\n📊 Generating synthetic consumption data...")
    consumption_df = generate_consumption_data(days=365, base_consumption=15)
    
    print(f"✓ Generated {len(consumption_df)} days of consumption data")
    print(f"  Average daily consumption: {consumption_df['quantity'].mean():.1f}")
    print(f"  Min: {consumption_df['quantity'].min()}, Max: {consumption_df['quantity'].max()}")
    
    # Initialize predictor
    predictor = StockPredictor(lookback_days=30)
    
    # Train
    print("\n🚀 Training LSTM model...")
    consumption_data = consumption_df['quantity'].values
    
    history = predictor.train(consumption_data, epochs=50)
    
    # Save model
    print("\n💾 Saving model...")
    predictor.save_model()
    
    print(f"✓ Model saved to {MODELS_DIR / 'stock_predictor.h5'}")
    print(f"✓ Final loss: {history.history['loss'][-1]:.4f}")
    
    # Test prediction
    print("\n🔮 Testing prediction...")
    predictions = predictor.predict_future(consumption_data[-60:], days_ahead=30)
    print(f"✓ Next 30 days predicted demand: {int(predictions.sum())} units")
    print(f"  Average daily: {predictions.mean():.1f} units")
    
    return True

def populate_database():
    """Populate database with sample data"""
    print("\n" + "="*60)
    print("POPULATING DATABASE")
    print("="*60)
    
    db = InventoryDatabase()
    
    # Generate sample medicines
    print("\n📦 Generating sample medicine data...")
    medicines_df = generate_medicine_dataset()
    
    print(f"✓ Adding {len(medicines_df)} medicines to database...")
    
    for idx, row in medicines_df.iterrows():
        db.add_medicine(
            name=row['name'],
            category=row['category'],
            quantity=row['stock'],
            expiry_date=row['expiry_date'],
            batch_number=row['batch_number'],
            image_path=None
        )
        print(f"  ✓ Added {row['name']}")
    
    # Generate consumption history
    print("\n📊 Generating consumption history...")
    
    all_medicines = db.get_all_medicines()
    
    for idx, medicine in all_medicines.iterrows():
        # Generate 60 days of random consumption
        for day in range(60):
            date = datetime.now() - timedelta(days=60-day)
            consumed = np.random.poisson(3)  # Average 3 units per day
            
            if consumed > 0:
                db.update_stock(medicine['id'], -consumed)
    
    print(f"✓ Generated 60 days of consumption history")
    
    return True

def main():
    """Main training function"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║     MEDICINE INVENTORY SYSTEM - MODEL TRAINING             ║
    ║                                                            ║
    ║     This script will train all required models             ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    print("\n📋 Training Options:")
    print("1. Train Medicine Detector (requires medicine images)")
    print("2. Train Stock Predictor (uses synthetic data)")
    print("3. Populate Database with sample data")
    print("4. Train All (recommended)")
    print("5. Exit")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == '1':
        train_medicine_detector()
    
    elif choice == '2':
        train_stock_predictor()
    
    elif choice == '3':
        populate_database()
    
    elif choice == '4':
        print("\n🚀 Starting complete training pipeline...")
        
        # 1. Populate database
        success = populate_database()
        if not success:
            print("❌ Database population failed")
            return
        
        # 2. Train stock predictor (doesn't need images)
        success = train_stock_predictor()
        if not success:
            print("❌ Stock predictor training failed")
            return
        
        # 3. Train medicine detector (optional if images available)
        print("\n" + "="*60)
        print("Note: Medicine detector training requires images")
        train_detector = input("Do you have medicine images ready? (y/n): ").lower()
        
        if train_detector == 'y':
            success = train_medicine_detector()
            if not success:
                print("⚠️ Medicine detector training skipped")
        else:
            print("⚠️ Skipping medicine detector training")
            print("   You can train it later by running this script again")
        
        print("\n" + "="*60)
        print("✅ TRAINING COMPLETE!")
        print("="*60)
        print("\n📝 Next steps:")
        print("1. Start the backend: python backend/app.py")
        print("2. Start the frontend: streamlit run frontend/dashboard.py")
        print("="*60)
    
    elif choice == '5':
        print("👋 Goodbye!")
        return
    
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Training interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
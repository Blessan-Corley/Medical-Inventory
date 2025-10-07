from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from pathlib import Path
import numpy as np
import cv2
from PIL import Image
import io
import base64

from models.medicine_detector import MedicineDetector
from models.expiry_extractor import ExpiryExtractor
from models.stock_predictor import StockPredictor
from database import InventoryDatabase
from utils.data_generator import generate_consumption_data
from config import *

app = Flask(__name__)
CORS(app)

# Initialize components
db = InventoryDatabase()
detector = MedicineDetector()
extractor = ExpiryExtractor()
predictor = StockPredictor()

# Load models if they exist
try:
    detector.load_model()
    print("✓ Medicine detector loaded")
except:
    print("✗ Medicine detector not found - train it first")

try:
    predictor.load_model()
    print("✓ Stock predictor loaded")
except:
    print("✗ Stock predictor not found - train it first")

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'running', 'message': 'Backend is operational'})

@app.route('/api/detect-medicine', methods=['POST'])
def detect_medicine():
    """Detect medicine from uploaded image"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        
        # Read image
        image_bytes = file.read()
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Detect medicine
        result = detector.predict(image)
        
        # Extract expiry date
        expiry = extractor.find_expiry_date(image)
        
        response = {
            'medicine': result['medicine'],
            'confidence': result['confidence'],
            'top_predictions': result['top_3'],
            'expiry_date': expiry
        }
        
        if expiry:
            expiry_status = extractor.check_expiry_status(expiry)
            response['expiry_status'] = expiry_status
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add-medicine', methods=['POST'])
def add_medicine():
    """Add medicine to inventory"""
    try:
        data = request.form
        
        name = data.get('name')
        category = data.get('category', 'General')
        quantity = int(data.get('quantity', 0))
        expiry_date = data.get('expiry_date')
        batch_number = data.get('batch_number', 'N/A')
        
        # Handle image if provided
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            image_path = str(UPLOAD_DIR / file.filename)
            file.save(image_path)
        
        # Add to database
        medicine_id = db.add_medicine(
            name, category, quantity, expiry_date, batch_number, image_path
        )
        
        return jsonify({
            'success': True,
            'medicine_id': medicine_id,
            'message': f'Added {name} to inventory'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/medicines', methods=['GET'])
def get_medicines():
    """Get all medicines"""
    try:
        medicines = db.get_all_medicines()
        return jsonify(medicines.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/medicines/<int:medicine_id>', methods=['GET'])
def get_medicine(medicine_id):
    """Get specific medicine"""
    try:
        medicines = db.get_all_medicines()
        medicine = medicines[medicines['id'] == medicine_id]
        
        if medicine.empty:
            return jsonify({'error': 'Medicine not found'}), 404
        
        return jsonify(medicine.to_dict(orient='records')[0])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update-stock', methods=['POST'])
def update_stock():
    """Update medicine stock"""
    try:
        data = request.json
        medicine_id = data.get('medicine_id')
        quantity_change = data.get('quantity_change')
        
        db.update_stock(medicine_id, quantity_change)
        
        return jsonify({
            'success': True,
            'message': 'Stock updated successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/expiring-soon', methods=['GET'])
def get_expiring_soon():
    """Get medicines expiring soon"""
    try:
        days = request.args.get('days', 60, type=int)
        medicines = db.get_expiring_soon(days)
        return jsonify(medicines.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/low-stock', methods=['GET'])
def get_low_stock():
    """Get low stock medicines"""
    try:
        threshold = request.args.get('threshold', 10, type=int)
        medicines = db.get_low_stock(threshold)
        return jsonify(medicines.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/consumption-history', methods=['GET'])
def get_consumption_history():
    """Get consumption history"""
    try:
        medicine_id = request.args.get('medicine_id', type=int)
        days = request.args.get('days', 30, type=int)
        
        history = db.get_consumption_history(medicine_id, days)
        return jsonify(history.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict-demand', methods=['POST'])
def predict_demand():
    """Predict future demand"""
    try:
        data = request.json
        medicine_id = data.get('medicine_id')
        days_ahead = data.get('days_ahead', 30)
        
        # Get consumption history
        history = db.get_consumption_history(medicine_id, days=90)
        
        if len(history) < 30:
            return jsonify({
                'error': 'Insufficient historical data',
                'message': 'Need at least 30 days of data'
            }), 400
        
        # Prepare data
        consumption_data = history['quantity_used'].values
        
        # Train model if needed
        try:
            predictor.load_model()
        except:
            predictor.train(consumption_data)
            predictor.save_model()
        
        # Predict
        predictions = predictor.predict_future(consumption_data, days_ahead)
        
        # Calculate reorder point
        avg_consumption = np.mean(consumption_data[-30:])
        reorder_point = predictor.calculate_reorder_point(avg_consumption)
        
        return jsonify({
            'predictions': predictions.tolist(),
            'average_daily_consumption': float(avg_consumption),
            'reorder_point': int(reorder_point),
            'days_ahead': days_ahead
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get active alerts"""
    try:
        alerts = db.get_active_alerts()
        return jsonify(alerts.to_dict(orient='records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        all_medicines = db.get_all_medicines()
        expiring_soon = db.get_expiring_soon(60)
        low_stock = db.get_low_stock(10)
        alerts = db.get_active_alerts()
        
        stats = {
            'total_medicines': len(all_medicines),
            'total_stock': int(all_medicines['quantity'].sum()),
            'expiring_soon': len(expiring_soon),
            'low_stock_count': len(low_stock),
            'active_alerts': len(alerts),
            'categories': all_medicines['category'].value_counts().to_dict()
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/train-detector', methods=['POST'])
def train_detector():
    """Train medicine detector model"""
    try:
        data_dir = request.json.get('data_dir', str(MEDICINES_DIR))
        
        detector.build_model()
        train_gen, val_gen = detector.prepare_data(data_dir)
        
        history = detector.train(train_gen, val_gen, epochs=30)
        detector.save_model()
        
        return jsonify({
            'success': True,
            'message': 'Model trained successfully',
            'final_accuracy': float(history.history['accuracy'][-1])
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("Medicine Inventory System - Backend")
    print("=" * 50)
    print(f"Data directory: {DATA_DIR}")
    print(f"Models directory: {MODELS_DIR}")
    print(f"Upload directory: {UPLOAD_DIR}")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
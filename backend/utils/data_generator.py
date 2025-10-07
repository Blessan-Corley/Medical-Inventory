import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_consumption_data(days=365, base_consumption=15, seasonality=True):
    """Generate synthetic consumption data for testing"""
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Base consumption with random variation
    consumption = np.random.poisson(base_consumption, days)
    
    if seasonality:
        # Add seasonal pattern (higher in winter months)
        seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * (dates.dayofyear - 80) / 365)
        consumption = (consumption * seasonal_factor).astype(int)
    
    # Add weekly pattern (lower on weekends)
    weekly_pattern = np.where(dates.dayofweek >= 5, 0.7, 1.0)
    consumption = (consumption * weekly_pattern).astype(int)
    
    # Ensure no negative values
    consumption = np.maximum(consumption, 0)
    
    df = pd.DataFrame({
        'date': dates,
        'quantity': consumption
    })
    
    return df

def generate_medicine_dataset():
    """Generate sample medicine data"""
    medicines = [
        {'name': 'Paracetamol', 'category': 'Pain Relief', 'stock': 50},
        {'name': 'Aspirin', 'category': 'Pain Relief', 'stock': 30},
        {'name': 'Ibuprofen', 'category': 'Anti-inflammatory', 'stock': 40},
        {'name': 'Amoxicillin', 'category': 'Antibiotic', 'stock': 25},
        {'name': 'Cetirizine', 'category': 'Antihistamine', 'stock': 35},
        {'name': 'Omeprazole', 'category': 'Antacid', 'stock': 20},
        {'name': 'Metformin', 'category': 'Diabetes', 'stock': 45},
        {'name': 'Atorvastatin', 'category': 'Cholesterol', 'stock': 30},
    ]
    
    # Add random expiry dates
    for med in medicines:
        days_to_expiry = np.random.randint(30, 730)  # 1 month to 2 years
        expiry = datetime.now() + timedelta(days=days_to_expiry)
        med['expiry_date'] = expiry.strftime('%Y-%m-%d')
        med['batch_number'] = f"BATCH{np.random.randint(1000, 9999)}"
    
    return pd.DataFrame(medicines)
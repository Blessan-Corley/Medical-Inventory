import numpy as np
import pandas as pd
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.preprocessing import MinMaxScaler
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import MODELS_DIR

class StockPredictor:
    def __init__(self, lookback_days=30):
        self.lookback_days = lookback_days
        self.model = None
        self.scaler = MinMaxScaler()
    
    def build_model(self, input_shape):
        """Build LSTM model"""
        model = Sequential([
            LSTM(64, activation='relu', return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(32, activation='relu', return_sequences=False),
            Dropout(0.2),
            Dense(16, activation='relu'),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        self.model = model
        return model
    
    def prepare_sequences(self, data):
        """Prepare sequences for LSTM"""
        X, y = [], []
        
        for i in range(len(data) - self.lookback_days):
            X.append(data[i:i + self.lookback_days])
            y.append(data[i + self.lookback_days])
        
        return np.array(X), np.array(y)
    
    def train(self, consumption_data, epochs=50):
        """Train the LSTM model"""
        # Scale data
        scaled_data = self.scaler.fit_transform(consumption_data.reshape(-1, 1))
        
        # Prepare sequences
        X, y = self.prepare_sequences(scaled_data)
        X = X.reshape((X.shape[0], X.shape[1], 1))
        
        # Build model
        self.build_model((self.lookback_days, 1))
        
        # Train
        callback = EarlyStopping(monitor='loss', patience=5, restore_best_weights=True)
        history = self.model.fit(
            X, y,
            epochs=epochs,
            batch_size=16,
            callbacks=[callback],
            verbose=0
        )
        
        return history
    
    def predict_future(self, recent_data, days_ahead=30):
        """Predict future consumption"""
        predictions = []
        current_sequence = recent_data[-self.lookback_days:].reshape(-1, 1)
        current_sequence = self.scaler.transform(current_sequence)
        
        for _ in range(days_ahead):
            # Reshape for prediction
            x_input = current_sequence[-self.lookback_days:].reshape(1, self.lookback_days, 1)
            
            # Predict next value
            next_pred = self.model.predict(x_input, verbose=0)[0, 0]
            predictions.append(next_pred)
            
            # Update sequence
            current_sequence = np.append(current_sequence, [[next_pred]], axis=0)
        
        # Inverse transform predictions
        predictions = np.array(predictions).reshape(-1, 1)
        predictions = self.scaler.inverse_transform(predictions)
        
        return predictions.flatten()
    
    def calculate_reorder_point(self, avg_daily_consumption, lead_time_days=7, safety_stock_days=14):
        """Calculate reorder point"""
        reorder_point = (avg_daily_consumption * lead_time_days) + \
                       (avg_daily_consumption * safety_stock_days)
        return int(np.ceil(reorder_point))
    
    def save_model(self, path=None):
        """Save model"""
        if path is None:
            path = MODELS_DIR / 'stock_predictor.h5'
        self.model.save(str(path))
    
    def load_model(self, path=None):
        """Load model"""
        if path is None:
            path = MODELS_DIR / 'stock_predictor.h5'
        from tensorflow.keras.models import load_model
        self.model = load_model(str(path))
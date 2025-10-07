import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import json

class InventoryDatabase:
    def __init__(self, db_path='data/inventory.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Medicines table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                quantity INTEGER DEFAULT 0,
                expiry_date DATE,
                batch_number TEXT,
                added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                image_path TEXT
            )
        ''')
        
        # Consumption history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS consumption_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER,
                quantity_used INTEGER,
                date DATE,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id)
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER,
                alert_type TEXT,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_resolved BOOLEAN DEFAULT 0,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_medicine(self, name, category, quantity, expiry_date, batch_number, image_path):
        """Add new medicine to inventory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO medicines (name, category, quantity, expiry_date, batch_number, image_path)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, category, quantity, expiry_date, batch_number, image_path))
        
        medicine_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.check_alerts(medicine_id)
        return medicine_id
    
    def update_stock(self, medicine_id, quantity_change):
        """Update medicine stock"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE medicines 
            SET quantity = quantity + ?,
                last_updated = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (quantity_change, medicine_id))
        
        if quantity_change < 0:
            cursor.execute('''
                INSERT INTO consumption_history (medicine_id, quantity_used, date)
                VALUES (?, ?, DATE('now'))
            ''', (medicine_id, abs(quantity_change)))
        
        conn.commit()
        conn.close()
        
        self.check_alerts(medicine_id)
    
    def get_all_medicines(self):
        """Get all medicines"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM medicines ORDER BY name', conn)
        conn.close()
        return df
    
    def get_expiring_soon(self, days=60):
        """Get medicines expiring soon"""
        conn = sqlite3.connect(self.db_path)
        query = f'''
            SELECT * FROM medicines 
            WHERE DATE(expiry_date) <= DATE('now', '+{days} days')
            AND DATE(expiry_date) >= DATE('now')
            ORDER BY expiry_date
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def get_low_stock(self, threshold=10):
        """Get medicines with low stock"""
        conn = sqlite3.connect(self.db_path)
        query = f'SELECT * FROM medicines WHERE quantity < {threshold} ORDER BY quantity'
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def get_consumption_history(self, medicine_id=None, days=30):
        """Get consumption history"""
        conn = sqlite3.connect(self.db_path)
        
        if medicine_id:
            query = f'''
                SELECT ch.*, m.name 
                FROM consumption_history ch
                JOIN medicines m ON ch.medicine_id = m.id
                WHERE ch.medicine_id = {medicine_id}
                AND ch.date >= DATE('now', '-{days} days')
                ORDER BY ch.date DESC
            '''
        else:
            query = f'''
                SELECT ch.*, m.name 
                FROM consumption_history ch
                JOIN medicines m ON ch.medicine_id = m.id
                WHERE ch.date >= DATE('now', '-{days} days')
                ORDER BY ch.date DESC
            '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def check_alerts(self, medicine_id):
        """Check and create alerts for a medicine"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,))
        medicine = cursor.fetchone()
        
        if not medicine:
            conn.close()
            return
        
        # Check expiry
        expiry_date = datetime.strptime(medicine[4], '%Y-%m-%d')
        days_to_expiry = (expiry_date - datetime.now()).days
        
        if 0 <= days_to_expiry <= 60:
            cursor.execute('''
                INSERT INTO alerts (medicine_id, alert_type, message)
                VALUES (?, 'expiry_warning', ?)
            ''', (medicine_id, f'{medicine[1]} expires in {days_to_expiry} days'))
        
        # Check low stock
        if medicine[3] < 10:
            cursor.execute('''
                INSERT INTO alerts (medicine_id, alert_type, message)
                VALUES (?, 'low_stock', ?)
            ''', (medicine_id, f'{medicine[1]} stock is low: {medicine[3]} units'))
        
        conn.commit()
        conn.close()
    
    def get_active_alerts(self):
        """Get all active alerts"""
        conn = sqlite3.connect(self.db_path)
        query = '''
            SELECT a.*, m.name 
            FROM alerts a
            JOIN medicines m ON a.medicine_id = m.id
            WHERE a.is_resolved = 0
            ORDER BY a.created_at DESC
        '''
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
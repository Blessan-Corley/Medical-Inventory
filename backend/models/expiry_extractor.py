import cv2
import pytesseract
import re
from datetime import datetime
import numpy as np
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import TESSERACT_PATH

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

class ExpiryExtractor:
    def __init__(self):
        self.date_patterns = [
            r'(\d{2})[/-](\d{2})[/-](\d{4})',  # DD/MM/YYYY or DD-MM-YYYY
            r'(\d{2})[/-](\d{4})',              # MM/YYYY or MM-YYYY
            r'(\d{4})[/-](\d{2})[/-](\d{2})',  # YYYY/MM/DD
            r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*(\d{4})',  # Mon YYYY
            r'EXP[:\s]*(\d{2})[/-](\d{2})[/-](\d{4})',  # EXP: DD/MM/YYYY
            r'MFG[:\s]*(\d{2})[/-](\d{2})[/-](\d{4})',  # MFG: DD/MM/YYYY
        ]
        
        self.month_map = {
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
    
    def preprocess_image(self, image):
        """Preprocess image for better OCR"""
        if isinstance(image, str):
            image = cv2.imread(image)
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to reduce noise
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Dilate to make text clearer
        kernel = np.ones((1, 1), np.uint8)
        dilated = cv2.dilate(thresh, kernel, iterations=1)
        
        return dilated
    
    def extract_text(self, image):
        """Extract text using OCR"""
        processed = self.preprocess_image(image)
        
        # OCR with multiple PSM modes
        text_results = []
        for psm in [3, 6, 11]:  # Different page segmentation modes
            custom_config = f'--oem 3 --psm {psm}'
            text = pytesseract.image_to_string(processed, config=custom_config)
            text_results.append(text)
        
        # Combine all results
        combined_text = '\n'.join(text_results)
        return combined_text
    
    def parse_date(self, text):
        """Parse dates from text"""
        found_dates = []
        
        for pattern in self.date_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    groups = match.groups()
                    
                    if len(groups) == 3:
                        # DD/MM/YYYY format
                        day, month, year = groups
                        if day.isdigit() and month.isdigit() and year.isdigit():
                            date_obj = datetime(int(year), int(month), int(day))
                            found_dates.append(date_obj)
                    
                    elif len(groups) == 2:
                        if groups[0].isalpha():
                            # Month name format
                            month_name = groups[0].lower()[:3]
                            year = groups[1]
                            if month_name in self.month_map:
                                month = self.month_map[month_name]
                                date_obj = datetime(int(year), month, 1)
                                found_dates.append(date_obj)
                        else:
                            # MM/YYYY format
                            month, year = groups
                            date_obj = datetime(int(year), int(month), 1)
                            found_dates.append(date_obj)
                
                except (ValueError, AttributeError):
                    continue
        
        return found_dates
    
    def find_expiry_date(self, image):
        """Find expiry date in image"""
        text = self.extract_text(image)
        dates = self.parse_date(text)
        
        if not dates:
            return None
        
        # Filter dates (expiry dates are usually in future or recent past)
        current_date = datetime.now()
        valid_dates = [d for d in dates if d.year >= current_date.year - 1]
        
        if not valid_dates:
            return None
        
        # Return the furthest date (most likely expiry)
        expiry_date = max(valid_dates)
        
        return expiry_date.strftime('%Y-%m-%d')
    
    def check_expiry_status(self, expiry_date_str):
        """Check if medicine is expired or expiring soon"""
        try:
            expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d')
            current_date = datetime.now()
            days_until_expiry = (expiry_date - current_date).days
            
            if days_until_expiry < 0:
                return {'status': 'expired', 'days': abs(days_until_expiry)}
            elif days_until_expiry <= 60:
                return {'status': 'expiring_soon', 'days': days_until_expiry}
            else:
                return {'status': 'valid', 'days': days_until_expiry}
        
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
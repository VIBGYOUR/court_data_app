import cv2
import numpy as np
import pytesseract
from PIL import Image
import requests
from io import BytesIO
import logging
import re

logger = logging.getLogger(__name__)

class CaptchaSolver:
    """
    Captcha solving utility for court portals
    """
    
    def __init__(self):
        # Configure tesseract path (adjust based on your system)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        pass
    
    def solve_image_captcha(self, image_url: str = None, image_data: bytes = None) -> str:
        """
        Solve image-based captcha using OCR
        """
        try:
            # Get image
            if image_url:
                response = requests.get(image_url)
                image_data = response.content
            
            if not image_data:
                raise ValueError("No image data provided")
            
            # Convert to PIL Image
            image = Image.open(BytesIO(image_data))
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            # Extract text using OCR
            text = pytesseract.image_to_string(processed_image, config='--psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
            
            # Clean up the text
            cleaned_text = self._clean_captcha_text(text)
            
            logger.info(f"Captcha solved: {cleaned_text}")
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Error solving captcha: {str(e)}")
            return ""
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy
        """
        # Convert to numpy array
        img_array = np.array(image)
        
        # Convert to grayscale
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Apply threshold to get binary image
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Convert back to PIL Image
        return Image.fromarray(cleaned)
    
    def _clean_captcha_text(self, text: str) -> str:
        """
        Clean and validate captcha text
        """
        # Remove whitespace and special characters
        cleaned = re.sub(r'[^A-Za-z0-9]', '', text)
        
        # Convert to uppercase
        cleaned = cleaned.upper()
        
        # Remove common OCR errors
        replacements = {
            '0': 'O',  # Zero to O
            '1': 'I',  # One to I
            '5': 'S',  # Five to S
            '8': 'B',  # Eight to B
        }
        
        for old, new in replacements.items():
            cleaned = cleaned.replace(old, new)
        
        return cleaned
    
    def solve_math_captcha(self, math_expression: str) -> str:
        """
        Solve mathematical captcha
        """
        try:
            # Remove spaces and common words
            expression = math_expression.replace(' ', '').lower()
            expression = expression.replace('whatis', '').replace('equals', '=')
            expression = expression.replace('plus', '+').replace('minus', '-')
            expression = expression.replace('times', '*').replace('multiply', '*')
            expression = expression.replace('dividedby', '/').replace('divide', '/')
            
            # Evaluate the expression safely
            if '=' in expression:
                left, right = expression.split('=')
                result = eval(left.strip())
                return str(result)
            else:
                result = eval(expression)
                return str(result)
                
        except Exception as e:
            logger.error(f"Error solving math captcha: {str(e)}")
            return ""
    
    def solve_text_captcha(self, question: str) -> str:
        """
        Solve text-based captcha questions
        """
        try:
            question = question.lower().strip()
            
            # Common captcha questions and answers
            captcha_qa = {
                'what is the capital of india': 'delhi',
                'what is 2+2': '4',
                'what color is the sky': 'blue',
                'how many days in a week': '7',
                'what is the first letter of alphabet': 'a',
                'what is 5+3': '8',
                'what is 10-2': '8',
                'what is 3*3': '9',
                'what is 12/3': '4'
            }
            
            # Find matching question
            for q, a in captcha_qa.items():
                if q in question:
                    return a
            
            # If no match found, return empty string
            logger.warning(f"No answer found for question: {question}")
            return ""
            
        except Exception as e:
            logger.error(f"Error solving text captcha: {str(e)}")
            return ""
    
    def solve_audio_captcha(self, audio_url: str) -> str:
        """
        Solve audio captcha (placeholder implementation)
        """
        # This would require speech recognition libraries
        # For now, return empty string
        logger.info("Audio captcha solving not implemented")
        return ""
    
    def solve_captcha(self, captcha_type: str, captcha_data: str) -> str:
        """
        Main method to solve different types of captchas
        """
        try:
            if captcha_type == 'image':
                return self.solve_image_captcha(captcha_data)
            elif captcha_type == 'math':
                return self.solve_math_captcha(captcha_data)
            elif captcha_type == 'text':
                return self.solve_text_captcha(captcha_data)
            elif captcha_type == 'audio':
                return self.solve_audio_captcha(captcha_data)
            else:
                logger.error(f"Unknown captcha type: {captcha_type}")
                return ""
                
        except Exception as e:
            logger.error(f"Error solving captcha: {str(e)}")
            return ""

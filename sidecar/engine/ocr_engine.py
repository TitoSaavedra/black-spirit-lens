import time

from paddleocr import PaddleOCR
import cv2
import numpy as np
import logging
import os

os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'
logging.getLogger("ppocr").setLevel(logging.ERROR)

class OCRProcessor:
    def __init__(self):
        self.ocr = PaddleOCR(use_angle_cls=False, lang='es', enable_mkldnn=True)

    def clean_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 170, 255, cv2.THRESH_BINARY)
        return thresh

    def read_slot(self, slot_img):
        if slot_img is None or slot_img.size == 0:
            return None, 0

        clean = self.clean_image(slot_img)
        
        # Validación: Si la imagen está casi toda negra, no procesar
        if cv2.countNonZero(clean) < 50: # Menos de 50 píxeles blancos
            return None, 0

        try:
            # Aquí es donde ocurría el IndexError
            result = self.ocr.predict(clean)

            # Validaciones de estructura de PaddleOCR
            if not result or len(result) == 0 or result[0] is None:
                return None, 0

            full_text = ""
            for line in result[0]:
                # line[1][0] es el texto detectado
                if len(line) > 1:
                    full_text += str(line[1][0]) + " "
            
            if not full_text.strip():
                return None, 0

            return self.parse_loot(full_text)

        except (IndexError, TypeError, Exception) as e:
            logging.error(f"OCR Error: {e}")
            return None, 0
   
    def parse_loot(self, text):
        text = text.lower()
        if ' x ' in text:
            parts = text.split(' x ')
            name = parts[0].strip()
            qty = parts[1].strip()
        elif ' x' in text:
            parts = text.split(' x')
            name = parts[0].strip()
            qty = parts[1].strip()
        else:
            name = text.strip()
            qty = "1"
        
        qty = ''.join(filter(str.isdigit, qty))
        qty = qty if qty else "1"
        
        return name.capitalize(), qty
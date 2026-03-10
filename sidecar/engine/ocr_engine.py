import cv2
import time
import os
import logging
import numpy as np
from paddleocr import PaddleOCR

logging.getLogger("ppocr").setLevel(logging.ERROR)
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'

class OCRProcessor:
    def __init__(self):
        # Quitamos show_log para evitar el ValueError
        self.ocr = PaddleOCR(use_angle_cls=False, lang='es')

    def clean_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
        return thresh

    def read_slot(self, slot_img):
        if slot_img is None or slot_img.size == 0:
            return None, 0

        img_resized = cv2.resize(slot_img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        clean = self.clean_image(img_resized)

        try:
            result = self.ocr.ocr(clean, cls=False)

            if not result or not isinstance(result, list) or len(result) == 0 or result[0] is None:
                return None, 0

            full_text = ""
            for line in result[0]:
                if isinstance(line, list) and len(line) > 1:
                    full_text += str(line[1][0]) + " "
            
            if not full_text.strip():
                return None, 0

            return self.parse_loot(full_text)

        except Exception:
            return None, 0

    def parse_loot(self, text):
        if ' x ' in text.lower():
            parts = text.lower().split(' x ')
            name, qty = parts[0].strip(), parts[1].strip()
        elif ' x' in text.lower():
            parts = text.lower().split(' x')
            name, qty = parts[0].strip(), parts[1].strip()
        else:
            name, qty = text.strip(), "1"
        
        qty = ''.join(filter(str.isdigit, qty))
        return name.title(), (int(qty) if qty else 1)
import cv2
import re
from rapidocr_onnxruntime import RapidOCR


class OCRProcessor:
    def __init__(self):
        self.ocr = RapidOCR()

    def clean_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
        return thresh

    def read_slot(self, slot_img):
        if slot_img is None or slot_img.size == 0:
            return None, 0

        img_resized = cv2.resize(
            slot_img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC
        )

        clean = self.clean_image(img_resized)

        try:
            result, _ = self.ocr(clean)

            if not result:
                return None, 0

            full_text = ""

            for line in result:
                bbox, text, conf = line
                full_text += text + " "

            if not full_text.strip():
                return None, 0

            return self.parse_loot(full_text)

        except Exception:
            return None, 0

    def parse_loot(self, text):
        match = re.search(r"(.+?)\s*[xX×]\s*(\d+)", text)

        if match:
            name = match.group(1).strip()
            qty = int(match.group(2))
            return name.title(), qty

        return text.title(), 1
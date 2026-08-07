import cv2
import re
import easyocr


class OCRProcessor:
    def __init__(self):
        self.reader = easyocr.Reader(['es'], gpu=False)

    def clean_image(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        return blurred

    def read_slot(self, slot_img):
        if slot_img is None or slot_img.size == 0:
            return None, 0

        img_resized = cv2.resize(
            slot_img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC
        )

        clean = self.clean_image(img_resized)

        try:
            result = self.reader.readtext(clean, detail=0)
            text = ' '.join(result)

            if not text.strip():
                return None, 0

            return self.parse_loot(text)

        except Exception as e:
            print(f"Error procesando imagen para OCR: {e}")
            return None, 0

    def parse_loot(self, text):
        match = re.search(r"(.+?)\s*[xX×]\s*(\d+)", text)

        if match:
            name = match.group(1).strip()
            qty = int(match.group(2))
            return name.title(), qty

        return text.title(), 1
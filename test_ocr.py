import os
import cv2
import easyocr

debug_dir = os.path.join(os.path.dirname(__file__), 'debug_output', 'frames', 'ocr')

if not os.path.exists(debug_dir):
    print(f"No hay imagenes en {debug_dir}")
    exit(1)

images = sorted([f for f in os.listdir(debug_dir) if f.endswith('.png')])

if not images:
    print(f"No hay imagenes PNG en {debug_dir}")
    exit(1)

print(f"Encontradas {len(images)} imagenes\n")

reader = easyocr.Reader(['es'], gpu=False)

for img_file in images[-10:]:
    img_path = os.path.join(debug_dir, img_file)
    img = cv2.imread(img_path)

    result = reader.readtext(img, detail=0)
    text = ' '.join(result)

    print(f"{img_file}")
    print(f"OCR: {text.strip()}")
    print()

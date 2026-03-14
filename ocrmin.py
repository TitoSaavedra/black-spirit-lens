from rapidocr_onnxruntime import RapidOCR
import cv2
import os

ocr = RapidOCR()

ocr_folder = "debug_output/frames/ocr/"

for filename in os.listdir(ocr_folder):
    if filename.lower().endswith(".png"):

        img_path = os.path.join(ocr_folder, filename)
        img = cv2.imread(img_path)
        img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

        if img is None:
            print(f"No se pudo leer {filename}")
            continue

        result, elapse = ocr(img)

        total_time = sum(elapse) if isinstance(elapse, list) else elapse

        print(f"Resultados para {filename} ({total_time:.3f}s):")

        if result:
            for line in result:
                bbox, text, conf = line
                print(f"{text} ({conf:.2f})")
        else:
            print("No detectó texto")

        print()
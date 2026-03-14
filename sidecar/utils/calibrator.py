import cv2
import json
import pyautogui
import os
import numpy as np

# Configuración de rutas
CONFIG_PATH = "resources/config.json"

def calibrar_region_fija():
    print("🛰️ Black Spirit Lens: Iniciando calibración rápida...")
    print("1. Asegúrate de que el juego esté visible y con el Historial de Items abierto.")
    print("2. Presiona ENTER en la terminal para tomar la captura de pantalla...")
    input() # Espera a que el usuario esté listo

    # 1. Tomar Pantallazo
    print("📸 Tomando captura...")
    screenshot = pyautogui.screenshot()
    
    # Convertir la imagen de pyautogui (PIL) a formato OpenCV (BGR)
    img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # 2. Seleccionar Región
    print("\n✅ Captura lista.")
    print("INSTRUCCIONES:")
    print("1. Usa el ratón para dibujar un rectángulo sobre la zona completa de los 5 slots de drops.")
    print("2. Presiona ESPACIO o ENTER para confirmar la selección.")
    print("3. Presiona 'c' para cancelar y salir.")

    # Usamos WINDOW_NORMAL para que se ajuste a la pantalla
    cv2.namedWindow("BSL Calibrador", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("BSL Calibrador", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    
    # Esta es la función mágica de OpenCV que te deja dibujar
    roi = cv2.selectROI("BSL Calibrador", img, fromCenter=False, showCrosshair=True)
    
    cv2.destroyAllWindows()

    # Validar la selección
    if roi[2] == 0 or roi[3] == 0:
        print("❌ Calibración cancelada o región inválida.")
        return

    # 3. Guardar Configuración
    x, y, w, h = [int(v) for v in roi]
    
    config = {
        "data_region": {
            "x": x,
            "y": y,
            "w": w,
            "h": h
        }
    }

    # Asegurarnos de que la carpeta existe
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=4)
        
    print(f"\n✅ CALIBRACIÓN COMPLETADA")
    print(f"Coordenadas guardadas en: {CONFIG_PATH}")
    print(f"VALORES: X={x}, Y={y}, W={w}, H={h}")
    print("Ya puedes ejecutar el main.py")

if __name__ == "__main__":
    calibrar_region_fija()
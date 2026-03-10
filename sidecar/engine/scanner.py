import cv2
import numpy as np
import json
import os

class LootScanner:
    def __init__(self):
        with open('resources/config.json', 'r') as f:
            self.config = json.load(f)
        
        self.num_slots = 5
        # Guardamos el último estado de cada slot para comparar
        self.last_slots_frames = [None] * self.num_slots
        self.data_region_coords = None # X, Y, W, H fijos después de encontrar el ancla

    def find_data_region_once(self, frame):
        """Busca el ancla una vez para fijar la región de lectura."""
        anchor_img = cv2.imread('resources/anchor_ref.png')
        res = cv2.matchTemplate(frame, anchor_img, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        if max_val > 0.6: # Umbral más bajo porque en grind no hay cuadro gris
            ax, ay = max_loc
            conf = self.config["data_region"]
            self.data_region_coords = (ax + conf["offset_x"], ay + conf["offset_y"], conf["w"], conf["h"])
            print(f"🎯 Región de grind fijada en: {self.data_region_coords}")
            return True
        return False

    def has_changed(self, slot_index, current_slot_frame):
        """Detecta si hay píxeles nuevos (un drop apareciendo)."""
        prev_frame = self.last_slots_frames[slot_index]
        
        if prev_frame is None:
            self.last_slots_frames[slot_index] = current_slot_frame
            return False

        # Diferencia absoluta entre el frame actual y el anterior
        diff = cv2.absdiff(current_slot_frame, prev_frame)
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 25, 255, cv2.THRESH_BINARY)
        
        change_amount = np.sum(thresh > 0)
        self.last_slots_frames[slot_index] = current_slot_frame

        # Si cambian más de 100 píxeles, es que hay un drop nuevo o moviéndose
        return change_amount > 100

    def get_slots(self, frame):
        if self.data_region_coords is None: return []
        
        x, y, w, h = self.data_region_coords
        region = frame[y:y+h, x:x+w]
        
        slot_h = h // self.num_slots
        slots = []
        for i in range(self.num_slots):
            y_start = i * slot_h
            y_end = (i + 1) * slot_h
            slots.append(region[y_start:y_end, 0:w])
        return slots

if __name__ == "__main__":
    import dxcam
    
    # Configuramos la cámara para captura ultra rápida
    camera = dxcam.create(output_color="BGR")
    scanner = LootScanner()
    initialized = False

    print("🛰️ Black Spirit Lens: ESPERANDO ACTIVACIÓN...")
    print("Abre el juego y asegúrate de que el Historial de Items sea visible.")

    # El loop ahora corre a la velocidad de tu monitor
    while True:
        frame = camera.grab()
        if frame is None: continue

        if not initialized:
            # Busca el ancla en vivo
            initialized = scanner.find_data_region_once(frame)
            continue

        # Una vez detectado, monitorea los slots en silencio
        slots = scanner.get_slots(frame)
        for i, slot in enumerate(slots):
            if scanner.has_changed(i, slot):
                # Por ahora solo imprimimos, luego esto activará el OCR
                print(f"✨ Detectado Item en Slot {i+1}")
                # Quitamos los cv2.imshow para que no te molesten mientras juegas
        
        # Opcional: una tecla de emergencia para recalibrar o salir
        # (Aunque en modo background usaremos atajos de teclado globales)
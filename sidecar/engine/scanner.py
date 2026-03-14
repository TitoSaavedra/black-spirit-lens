import cv2
import numpy as np
import json

class LootScanner:
    def __init__(self):
        # Cargamos la configuración de la región fija
        self.config_path = 'resources/config.json'
        self.load_config()
        
        self.num_slots = 5
        # Guardamos el estado anterior para detectar movimiento
        self.last_slots_frames = [None] * self.num_slots

    def load_config(self):
        """Carga las coordenadas X, Y, W, H desde el JSON."""
        try:
            with open(self.config_path, 'r') as f:
                conf = json.load(f)["data_region"]
                self.x = conf["x"]
                self.y = conf["y"]
                self.w = conf["w"]
                self.h = conf["h"]
                self.data_region_coords = (self.x, self.y, self.w, self.h)
        except Exception as e:
            print(f"❌ Error al cargar config.json: {e}")
            # Valores por defecto si falla la carga
            self.data_region_coords = (0, 0, 100, 100)

    def find_data_region_once(self, frame):
        """
        En modo región fija, solo valida que las coordenadas 
        estén dentro de los límites de la pantalla capturada.
        """
        fh, fw = frame.shape[:2]
        if self.x + self.w <= fw and self.y + self.h <= fh:
            return True
        print(f"⚠️ Alerta: La región ({self.x}+{self.w}) excede la resolución ({fw}x{fh})")
        return False

    def has_changed(self, slot_index, current_slot_frame):
        """Detecta si hay un ítem real basado en bordes y brillo."""
        # 1. Convertir a Gris
        gray = cv2.cvtColor(current_slot_frame, cv2.COLOR_BGR2GRAY)
        
        # 2. Filtro de bordes (Canny)
        # Esto detecta las líneas de las letras y los bordes de los iconos.
        # Si solo hay pasto o fondo borroso, habrá pocos bordes.
        edges = cv2.Canny(gray, 100, 200)
        
        # 3. Máscara de Brillo
        # El texto de los drops en BDO es blanco brillante.
        _, brightness = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        
        # Combinamos: buscamos zonas que tengan bordes (texto) Y sean brillantes
        combined = cv2.bitwise_and(edges, brightness)
        
        # Contamos cuánta "densidad de objeto" hay
        pixel_count = np.sum(combined > 0)
        
        # Guardamos para la siguiente comparación (opcional)
        self.last_slots_frames[slot_index] = current_slot_frame

        # Umbral de seguridad: 
        # Si hay más de 150 píxeles que parecen "texto brillante", hay loot.
        return pixel_count > 150

    def get_slots_with_coords(self, frame):
        """Divide la región fija en 5 y devuelve los frames y sus posiciones."""
        slot_h = self.h // self.num_slots
        results = []
        
        for i in range(self.num_slots):
            # Invertimos el orden: i=0 es el slot de abajo (más reciente)
            # Calculamos y_start desde el fondo de la región hacia arriba
            y_start = self.y + self.h - ((i + 1) * slot_h)
            
            # Extraemos el recorte del slot
            slot_frame = frame[y_start:y_start + slot_h, self.x:self.x + self.w]
            
            # Guardamos coordenadas para que el Monitor OpenCV sepa dónde dibujar
            coords = (self.x, y_start, self.w, slot_h)
            results.append((slot_frame, coords))
            
        return results
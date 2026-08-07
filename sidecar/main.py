import dxcam
import time

from engine.scanner import LootScanner
from engine.ocr_engine import OCRProcessor
from drops import add_drop

def run_lens():
    camera = dxcam.create(output_color="BGR")
    scanner = LootScanner()
    ocr = OCRProcessor()

    last_slot_loot = [None] * 5
    slot_cooldown = [0] * 5
    COOLDOWN_FRAMES = 30

    print("🛰️ Black Spirit Lens: Motor Activo")
    print("Capturando región fija desde config.json...")

    while True:
        frame = camera.grab()
        if frame is None:
            continue

        for i in range(len(slot_cooldown)):
            if slot_cooldown[i] > 0:
                slot_cooldown[i] -= 1

        slots_data = scanner.get_slots_with_coords(frame)

        for i, (slot_frame, coords) in enumerate(slots_data):
            if scanner.has_changed(i, slot_frame) and slot_cooldown[i] == 0:
                name, qty = ocr.read_slot(slot_frame)

                if name:
                    loot_id = f"{name}_{qty}"

                    if last_slot_loot[i] != loot_id:
                        print(f"✨ DROP DETECTADO: {name} x{qty}")
                        total, normalized_name = add_drop(name, qty)
                        last_slot_loot[i] = loot_id
                        slot_cooldown[i] = COOLDOWN_FRAMES



if __name__ == "__main__":
    run_lens()
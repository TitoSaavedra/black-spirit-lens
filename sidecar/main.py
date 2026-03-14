import dxcam
import cv2

from engine.scanner import LootScanner
from engine.ocr_engine import OCRProcessor


LIVE_MONITOR = False


def process_slots(frame, scanner, ocr, last_slot_loot, monitor_frame=None):
    slots_data = scanner.get_slots_with_coords(frame)

    for i, (slot_frame, coords) in enumerate(slots_data):
        x, y, w, h = coords

        if scanner.has_changed(i, slot_frame):
            name, qty = ocr.read_slot(slot_frame)

            if name:
                loot_id = f"{name}_{qty}"

                if last_slot_loot[i] != loot_id:
                    print(f"✨ DROP DETECTADO: {name} x{qty}")
                    last_slot_loot[i] = loot_id

                    if monitor_frame is not None:
                        cv2.rectangle(monitor_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        cv2.putText(monitor_frame, f"{name} x{qty}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            elif monitor_frame is not None:
                cv2.rectangle(monitor_frame, (x, y), (x + w, y + h), (0, 0, 255), 1)


def draw_live_monitor(frame, scanner):
    monitor_frame = frame.copy()

    rx, ry, rw, rh = scanner.data_region_coords
    y1, y2 = max(0, ry - 40), min(monitor_frame.shape[0], ry + rh + 40)
    x1, x2 = max(0, rx - 40), min(monitor_frame.shape[1], rx + rw + 40)

    display_crop = monitor_frame[y1:y2, x1:x2]

    cv2.imshow("BSL - Live Loot Monitor", display_crop)


def run_lens():
    camera = dxcam.create(output_color="BGR")
    scanner = LootScanner()
    ocr = OCRProcessor()

    last_slot_loot = [None] * 5

    print("🛰️ Black Spirit Lens: Motor Activo")
    print("Capturando región fija desde config.json...")

    if LIVE_MONITOR:
        cv2.namedWindow("BSL - Live Loot Monitor", cv2.WINDOW_NORMAL)

    while True:
        frame = camera.grab()
        if frame is None:
            continue

        monitor_frame = frame.copy() if LIVE_MONITOR else None

        process_slots(frame, scanner, ocr, last_slot_loot, monitor_frame)

        if LIVE_MONITOR:
            draw_live_monitor(monitor_frame, scanner)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    if LIVE_MONITOR:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run_lens()
import tkinter as tk
import json


class OverlayWindow:
    def __init__(self, scanner):
        self.root = tk.Tk()
        self.root.title("BSL - Overlay Ajustable")
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.3)
        self.root.overrideredirect(True)

        self.canvas = tk.Canvas(self.root, bg="black", highlightthickness=0, cursor="sizing")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.scanner = scanner
        self.dragging = False
        self.resizing = False
        self.last_x = 0
        self.last_y = 0
        self.button_id = None
        self.button_rect = None

        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Button-3>", self.on_right_click)

        rx, ry, rw, rh = scanner.data_region_coords
        self.root.geometry(f"{rw}x{rh}+{rx}+{ry}")

    def draw_slots(self):
        self.canvas.delete("all")
        w = self.root.winfo_width()
        h = self.root.winfo_height()

        slot_h = h // 5

        for i in range(5):
            y = i * slot_h
            self.canvas.create_rectangle(0, y, w, y + slot_h, outline="lime", width=2)

        button_width = 120
        button_height = 40
        button_x = (w - button_width) // 2
        button_y = (h - button_height) // 2

        self.canvas.create_rectangle(button_x, button_y, button_x + button_width, button_y + button_height, fill="cyan", outline="white", width=2)
        self.canvas.create_text(button_x + button_width // 2, button_y + button_height // 2, text="Guardar", fill="black", font=("Arial", 10, "bold"))

        self.button_rect = (button_x, button_y, button_x + button_width, button_y + button_height)

        self.canvas.create_rectangle(w - 25, h - 25, w, h, fill="yellow", outline="white", width=2)

        self.root.update()

    def on_mouse_down(self, event):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()

        if self.button_rect and self.is_in_button(event.x, event.y):
            self.update_config()
        elif event.x > w - 30 and event.y > h - 30:
            self.resizing = True
            self.last_x = event.x_root
            self.last_y = event.y_root
        else:
            self.dragging = True
            self.last_x = event.x_root
            self.last_y = event.y_root

    def on_mouse_drag(self, event):
        if self.resizing:
            dx = event.x_root - self.last_x
            dy = event.y_root - self.last_y
            new_w = max(200, self.root.winfo_width() + dx)
            new_h = max(200, self.root.winfo_height() + dy)
            self.root.geometry(f"{new_w}x{new_h}+{self.root.winfo_x()}+{self.root.winfo_y()}")
            self.last_x = event.x_root
            self.last_y = event.y_root
        elif self.dragging:
            dx = event.x_root - self.last_x
            dy = event.y_root - self.last_y
            new_x = self.root.winfo_x() + dx
            new_y = self.root.winfo_y() + dy
            self.root.geometry(f"+{new_x}+{new_y}")
            self.last_x = event.x_root
            self.last_y = event.y_root

    def on_mouse_up(self, event):
        self.dragging = False
        self.resizing = False

    def on_right_click(self, event):
        self.update_config()

    def is_in_button(self, x, y):
        if self.button_rect:
            x1, y1, x2, y2 = self.button_rect
            return x1 <= x <= x2 and y1 <= y <= y2
        return False

    def update_config(self):
        new_x = self.root.winfo_x()
        new_y = self.root.winfo_y()
        new_w = self.root.winfo_width()
        new_h = self.root.winfo_height()

        with open('resources/config.json', 'r') as f:
            config = json.load(f)

        config['data_region'] = {
            'x': new_x,
            'y': new_y,
            'w': new_w,
            'h': new_h
        }

        with open('resources/config.json', 'w') as f:
            json.dump(config, f, indent=4)

        self.scanner.load_config()
        print(f"✅ Región guardada: X={new_x}, Y={new_y}, W={new_w}, H={new_h}")

    def is_running(self):
        try:
            self.root.winfo_exists()
            return True
        except:
            return False


if __name__ == "__main__":
    from engine.scanner import LootScanner
    scanner = LootScanner()
    overlay = OverlayWindow(scanner)

    while overlay.is_running():
        overlay.draw_slots()
        import time
        time.sleep(0.016)

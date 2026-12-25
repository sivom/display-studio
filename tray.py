import threading
import pystray
from PIL import Image, ImageDraw

def create_tray_image():
    img = Image.new("RGBA", (64, 64), (16, 16, 18, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([6, 10, 58, 44], radius=6, outline="#3b82f6", width=4, fill="#1a1a1e")
    draw.rectangle([12, 16, 26, 38], fill="#eab308")
    draw.rectangle([28, 16, 40, 38], fill="#22c55e")
    draw.rectangle([42, 16, 52, 38], fill="#3b82f6")
    draw.rectangle([26, 44, 38, 52], fill="#8e8e98")
    draw.rectangle([18, 52, 46, 56], fill="#8e8e98")
    return img

class TrayController:
    def __init__(self, on_open, on_reapply, on_exit):
        menu = pystray.Menu(
            pystray.MenuItem("Open Display Studio", lambda icon, item: on_open(), default=True),
            pystray.MenuItem("Re-Apply Saved Profiles", lambda icon, item: on_reapply()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", lambda icon, item: on_exit()),
        )
        self.icon = pystray.Icon("DisplayStudio", create_tray_image(), "Display Studio", menu)

    def start(self):
        threading.Thread(target=self.icon.run, daemon=True).start()

    def stop(self):
        self.icon.stop()

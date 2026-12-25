import sys
import tkinter as tk
from gamma_engine import get_display_devices, load_data, set_gamma
from ui import MonitorApp
from win_integration import unregister_windows_app

def apply_saved_only():
    data = load_data()
    for dev, _, _ in get_display_devices():
        if dev in data.get("monitors", {}):
            set_gamma(dev, data["monitors"][dev])

if __name__ == "__main__":
    if "--uninstall" in sys.argv:
        unregister_windows_app()
    elif "--apply" in sys.argv:
        apply_saved_only()
    else:
        root = tk.Tk()
        app = MonitorApp(root)
        if "--tray" in sys.argv:
            app.reapply_saved()
            root.withdraw()
        root.mainloop()

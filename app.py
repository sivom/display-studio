import sys
import threading
import tkinter as tk
import pystray
from PIL import Image, ImageDraw
from tkinter import ttk, simpledialog
from gamma_engine import DEFAULT_PRESETS, get_display_devices, get_monitor_metadata, set_gamma, load_data, save_data

class MonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dual Monitor Studio Controller")
        self.root.geometry("740x730")
        self.root.resizable(False, False)

        self.bg, self.card, self.fg, self.muted, self.accent = "#101012", "#1a1a1e", "#f2f2f4", "#8e8e98", "#3b82f6"
        self.root.configure(bg=self.bg)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.bg)
        style.configure("Card.TFrame", background=self.card)
        style.configure("TLabel", background=self.bg, foreground=self.fg, font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=self.card, foreground=self.fg, font=("Segoe UI", 9))
        style.configure("Header.TLabel", background=self.bg, foreground=self.muted, font=("Segoe UI", 8, "bold"))
        style.configure("TButton", background="#2f2f3d", foreground=self.fg, borderwidth=0, padding=(6, 6), font=("Segoe UI", 9))
        style.map("TButton", background=[("active", self.accent)])
        style.configure("Accent.TButton", background=self.accent, foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        style.map("Accent.TButton", background=[("active", "#2563eb")])
        style.map("TCombobox", fieldbackground=[("readonly", "#1a1a1e")], foreground=[("readonly", self.fg)], selectbackground=[("readonly", "#1a1a1e")], selectforeground=[("readonly", self.fg)])
        for b_name, (bg_c, act_c) in {
            "Standard": ("#3b5998", "#4c70ba"), "Office": ("#0f766e", "#14968c"),
            "Coding": ("#15803d", "#1c9c4c"), "Reading": ("#b45309", "#d4650c"),
            "Movie": ("#6d28d9", "#813cf0"), "Photo": ("#0284c7", "#0ea5e9"),
            "Video": ("#db2777", "#ec4899"), "Custom": ("#be185d", "#db2777"),
            "NewMode": ("#059669", "#10b981"), "Reset": ("#b91c1c", "#dc2626"),
        }.items():
            style.configure(f"{b_name}.TButton", background=bg_c, foreground="#ffffff", font=("Segoe UI", 9, "bold"))
            style.map(f"{b_name}.TButton", background=[("active", act_c)])
        for s_key, (thumb_c, trough_c) in {
            "brightness": ("#eab308", "#423815"), "gamma": ("#38bdf8", "#163647"),
            "black_lift": ("#a855f7", "#2e1a47"), "warmth": ("#f97316", "#452310"),
            "vibrance": ("#ec4899", "#45162e"), "red": ("#ef4444", "#451616"),
            "green": ("#22c55e", "#143d23"), "blue": ("#3b82f6", "#172c4f"),
        }.items():
            style.configure(f"{s_key}.Horizontal.TScale", background=thumb_c, troughcolor=trough_c)
            style.map(f"{s_key}.Horizontal.TScale", background=[("active", "#ffffff")])
        style.configure("Horizontal.TScale", background=self.card, troughcolor="#0d0d0f")
        style.configure("TEntry", fieldbackground="#0d0d0f", foreground=self.fg, insertcolor=self.fg, borderwidth=0)
        style.configure("TCombobox", fieldbackground="#1a1a1e", background="#28282e", foreground=self.fg); style.map("TCombobox", fieldbackground=[("readonly", "#23232e")], foreground=[("readonly", self.fg)], selectbackground=[("readonly", "#23232e")], selectforeground=[("readonly", self.fg)])

        self.data = load_data()
        self.displays = get_display_devices()
        self.label_to_dev = {label: dev for dev, label, _ in self.displays}
        self.dev_to_rect = {dev: rect for dev, _, rect in self.displays}

        labels = [label for _, label, _ in self.displays]
        self.selected_label = tk.StringVar(value=labels[-1] if labels else "")

        top = ttk.Frame(root)
        top.pack(fill="x", padx=22, pady=(16, 8))
        ttk.Label(top, text="TARGET DISPLAY", style="Header.TLabel").pack(anchor="w")

        sel_row = ttk.Frame(top)
        sel_row.pack(fill="x", pady=(4, 0))
        self.combo = ttk.Combobox(sel_row, textvariable=self.selected_label, values=labels, state="readonly", width=42)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self.on_device_change)
        ttk.Button(sel_row, text="Identify", command=self.identify_screen).pack(side="left", padx=6)
        ttk.Button(sel_row, text="Sync All", style="Accent.TButton", command=self.apply_to_all_now).pack(side="right")

        ttk.Label(root, text="ACTIVITY MODES", style="Header.TLabel").pack(anchor="w", padx=22, pady=(8, 4))
        mode_card = ttk.Frame(root, style="Card.TFrame")
        mode_card.pack(fill="x", padx=22, pady=2)

        row1 = ttk.Frame(mode_card, style="Card.TFrame")
        row1.pack(fill="x", padx=10, pady=(10, 4))
        for name in DEFAULT_PRESETS:
            ttk.Button(row1, text=name, style=f"{name}.TButton", command=lambda n=name: self.apply_preset(DEFAULT_PRESETS[n], n == "Standard")).pack(side="left", padx=3, expand=True, fill="x")

        self.custom_row = ttk.Frame(mode_card, style="Card.TFrame")
        self.custom_row.pack(fill="x", padx=10, pady=(2, 10))
        self.rebuild_custom_buttons()

        ttk.Label(root, text="PICTURE & COLOR CALIBRATION (SCROLL WHEEL TO FINE-TUNE)", style="Header.TLabel").pack(anchor="w", padx=22, pady=(10, 4))
        slider_card = ttk.Frame(root, style="Card.TFrame")
        slider_card.pack(fill="x", padx=22, pady=2)

        self.controls = {}
        specs = [
            ("Brightness (%)", "brightness", 20, 100, 100, False, 1),
            ("Contrast / Gamma (1.00 = Normal)", "gamma", 0.70, 1.40, 1.00, True, 0.01),
            ("Shadow Detail / Black Lift (%)", "black_lift", 0, 25, 0, False, 1),
            ("Warmth / Blue Light Filter (%)", "warmth", 0, 100, 0, False, 1),
            ("Color Vibrance (-30 to +30)", "vibrance", -30, 30, 0, False, 1),
            ("Red Trim (%)", "red", 70, 100, 100, False, 1),
            ("Green Trim (%)", "green", 70, 100, 100, False, 1),
            ("Blue Trim (%)", "blue", 70, 100, 100, False, 1),
        ]
        for idx, (label, key, min_v, max_v, def_v, is_float, step) in enumerate(specs):
            self.add_slider(slider_card, label, key, min_v, max_v, def_v, is_float, step, 12 if idx == 0 else 4, 12 if idx == 7 else 4)

        bottom = ttk.Frame(root)
        bottom.pack(fill="x", padx=22, pady=16)
        ttk.Button(bottom, text="Save Monitor Profile", style="Accent.TButton", command=self.save_monitor_profile).pack(side="left", padx=(0, 6))
        ttk.Button(bottom, text="+ Save New Mode", style="NewMode.TButton", command=self.add_custom_preset).pack(side="left", padx=6)
        ttk.Button(bottom, text="Reset Display", style="Reset.TButton", command=lambda: self.apply_preset(DEFAULT_PRESETS["Standard"], True)).pack(side="right")

        meta_card = ttk.Frame(root, style="Card.TFrame")
        meta_card.pack(fill="x", padx=22, pady=(0, 8))
        self.meta_var = tk.StringVar(value="")
        ttk.Label(meta_card, textvariable=self.meta_var, style="Card.TLabel", foreground="#d4d4dc", font=("Consolas", 10)).pack(anchor="w", padx=14, pady=10)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status, style="Header.TLabel").pack(anchor="w", padx=22)
        self.on_device_change()
        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.root.bind("<Unmap>", lambda e: self.hide_to_tray() if e.widget is self.root and self.root.state() == "iconic" else None)
        self.start_tray()

    def current_dev(self):
        return self.label_to_dev.get(self.selected_label.get(), "")

    def rebuild_custom_buttons(self):
        for w in self.custom_row.winfo_children():
            w.destroy()
        customs = self.data.get("custom_presets", {})
        if not customs:
            ttk.Label(self.custom_row, text="No custom modes saved yet. Click '+ Save New Mode' below.", style="Card.TLabel").pack(side="left", padx=4)
            return
        for name, cfg in customs.items():
            ttk.Button(self.custom_row, text=f"* {name}", style="Custom.TButton", command=lambda c=cfg: self.apply_preset(c, False)).pack(side="left", padx=3)

    def add_custom_preset(self):
        name = simpledialog.askstring("New Custom Mode", "Enter a name for this mode:", parent=self.root)
        if name and name.strip():
            self.data.setdefault("custom_presets", {})[name.strip()] = self.get_current_cfg()
            save_data(self.data)
            self.rebuild_custom_buttons()
            self.status.set(f"Saved custom mode: {name.strip()}")

    def identify_screen(self):
        rect = self.dev_to_rect.get(self.current_dev())
        if not rect:
            return
        x1, y1, x2, y2 = rect
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg=self.accent)
        popup.geometry(f"320x120+{(x1+x2)//2-160}+{(y1+y2)//2-60}")
        tk.Label(popup, text=self.selected_label.get(), bg=self.accent, fg="white", font=("Segoe UI", 13, "bold"), wraplength=290).pack(expand=True)
        self.root.after(1400, popup.destroy)

    def add_slider(self, parent, label, key, min_v, max_v, default_v, is_float, step, pad_top, pad_bot):
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", padx=14, pady=(pad_top, pad_bot))
        ttk.Label(row, text=label, style="Card.TLabel", width=31).pack(side="left")

        var = tk.DoubleVar(value=default_v)
        txt = tk.StringVar(value=f"{default_v:.2f}" if is_float else str(int(default_v)))

        def set_val(raw):
            try:
                v = round(float(raw), 2) if is_float else int(round(float(raw)))
                v = max(min_v, min(max_v, v))
            except ValueError:
                v = var.get()
            var.set(v)
            txt.set(f"{v:.2f}" if is_float else str(v))
            self.update_display()

        def on_wheel(event):
            set_val(var.get() + (step if event.delta > 0 else -step))

        slider = ttk.Scale(row, from_=min_v, to=max_v, variable=var, style=f"{key}.Horizontal.TScale", command=set_val)
        slider.pack(side="left", fill="x", expand=True, padx=(4, 10))
        slider.bind("<MouseWheel>", on_wheel)

        entry = ttk.Entry(row, textvariable=txt, width=6, justify="center")
        entry.pack(side="left")
        entry.bind("<Return>", lambda _: set_val(txt.get()))
        entry.bind("<FocusOut>", lambda _: set_val(txt.get()))
        entry.bind("<MouseWheel>", on_wheel)
        self.controls[key] = (var, txt, default_v, is_float)

    def get_current_cfg(self):
        return {k: v[0].get() for k, v in self.controls.items()}

    def set_controls(self, cfg):
        for k, (var, txt, default_v, is_float) in self.controls.items():
            val = cfg.get(k, default_v)
            var.set(val)
            txt.set(f"{val:.2f}" if is_float else str(int(val)))
        self.update_display()

    def apply_preset(self, preset_cfg, reset_rgb=False):
        rgb = {c: self.controls[c][0].get() for c in ("red", "green", "blue")}
        new_cfg = preset_cfg.copy()
        if not reset_rgb:
            new_cfg.update(rgb)
        self.set_controls(new_cfg)
        self.status.set("Applied activity mode")

    def update_display(self):
        dev = self.current_dev()
        if dev:
            cfg = self.get_current_cfg(); self.data.setdefault("monitors", {})[dev] = cfg; self.data.setdefault("monitors", {})[dev] = cfg.copy(); set_gamma(dev, cfg)

    def apply_to_all_now(self):
        cfg = self.get_current_cfg()
        for dev, _, _ in self.displays:
            self.data.setdefault("monitors", {})[dev] = cfg.copy(); set_gamma(dev, cfg)
        self.status.set("Synced settings to ALL connected monitors")

    def save_monitor_profile(self):
        dev = self.current_dev()
        if dev:
            self.data.setdefault("monitors", {})[dev] = self.get_current_cfg()
            save_data(self.data)
            self.status.set(f"Saved calibration for {self.selected_label.get()}")

    def on_device_change(self, _=None):
        self.combo.selection_clear()
        self.combo.selection_clear()
        dev = self.current_dev()
        self.meta_var.set(get_monitor_metadata(dev))
        self.set_controls(self.data.get("monitors", {}).get(dev, DEFAULT_PRESETS["Standard"]))

    def create_tray_image(self):
        img = Image.new("RGBA", (64, 64), (16, 16, 18, 255))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([6, 10, 58, 44], radius=6, outline="#3b82f6", width=4, fill="#1a1a1e")
        draw.rectangle([12, 16, 26, 38], fill="#eab308")
        draw.rectangle([28, 16, 40, 38], fill="#22c55e")
        draw.rectangle([42, 16, 52, 38], fill="#3b82f6")
        draw.rectangle([26, 44, 38, 52], fill="#8e8e98")
        draw.rectangle([18, 52, 46, 56], fill="#8e8e98")
        return img

    def start_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Open Display Studio", self.show_window, default=True),
            pystray.MenuItem("Re-Apply Saved Profiles", lambda icon, item: self.reapply_saved()),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self.quit_app)
        )
        self.tray_icon = pystray.Icon("DisplayStudio", self.create_tray_image(), "Display Studio", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def reapply_saved(self):
        self.data = load_data()
        for dev, _, _ in self.displays:
            if dev in self.data.get("monitors", {}):
                cfg = self.data["monitors"][dev]
                self.session_state[dev] = cfg.copy()
                set_gamma(dev, cfg)

    def hide_to_tray(self):
        self.root.withdraw()

    def show_window(self, icon=None, item=None):
        self.root.after(0, self._restore_window)

    def _restore_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def quit_app(self, icon=None, item=None):
        self.tray_icon.stop()
        self.root.after(0, self.root.destroy)

if __name__ == "__main__":
    if "--apply" in sys.argv:
        data = load_data()
        for dev, _, _ in get_display_devices():
            if dev in data.get("monitors", {}):
                set_gamma(dev, data["monitors"][dev])
    else:
        root = tk.Tk()
        app = MonitorApp(root)
        if "--tray" in sys.argv:
            app.reapply_saved()
            root.withdraw()
        root.mainloop()



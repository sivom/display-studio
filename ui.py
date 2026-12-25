@'
import tkinter as tk
from tkinter import ttk, simpledialog
from gamma_engine import DEFAULT_PRESETS, get_display_devices, get_monitor_metadata, set_gamma, load_data, save_data
from theme import ACCENT_COLOR, apply_studio_theme
from tray import TrayController
from win_integration import is_registered, register_windows_app, unregister_windows_app

SLIDER_SPECS = [
    ("Brightness (%)", "brightness", 20, 100, 100, False, 1),
    ("Contrast / Gamma (1.00 = Normal)", "gamma", 0.70, 1.40, 1.00, True, 0.01),
    ("Shadow Detail / Black Lift (%)", "black_lift", 0, 25, 0, False, 1),
    ("Warmth / Blue Light Filter (%)", "warmth", 0, 100, 0, False, 1),
    ("Color Vibrance (-30 to +30)", "vibrance", -30, 30, 0, False, 1),
    ("Red Trim (%)", "red", 70, 100, 100, False, 1),
    ("Green Trim (%)", "green", 70, 100, 100, False, 1),
    ("Blue Trim (%)", "blue", 70, 100, 100, False, 1),
]

class MonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dual Monitor Studio Controller")
        self.root.geometry("760x730")
        self.root.resizable(False, False)
        apply_studio_theme(self.root)

        self.data = load_data()
        self.displays = get_display_devices()
        self.label_to_dev = {label: dev for dev, label, _ in self.displays}
        self.dev_to_rect = {dev: rect for dev, _, rect in self.displays}
        self.session_state = {
            dev: self.data.get("monitors", {}).get(dev, DEFAULT_PRESETS["Standard"]).copy()
            for dev, _, _ in self.displays
        }

        labels = [label for _, label, _ in self.displays]
        self.selected_label = tk.StringVar(value=labels[-1] if labels else "")
        self.controls = {}

        self._build_header(labels)
        self._build_modes()
        self._build_sliders()
        self._build_footer()

        self.on_device_change()
        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.root.bind("<Unmap>", lambda e: self.hide_to_tray() if e.widget is self.root and self.root.state() == "iconic" else None)

        self.tray = TrayController(self.show_window, self.reapply_saved, self.quit_app)
        self.tray.start()

    def _build_header(self, labels):
        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=22, pady=(16, 8))
        ttk.Label(top, text="TARGET DISPLAY", style="Header.TLabel").pack(anchor="w")

        row = ttk.Frame(top)
        row.pack(fill="x", pady=(4, 0))
        self.combo = ttk.Combobox(row, textvariable=self.selected_label, values=labels, state="readonly", width=44)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self.on_device_change)
        ttk.Button(row, text="Identify", command=self.identify_screen).pack(side="left", padx=8)
        ttk.Button(row, text="Sync All", style="Accent.TButton", command=self.apply_to_all_now).pack(side="right")

    def _build_modes(self):
        ttk.Label(self.root, text="ACTIVITY MODES", style="Header.TLabel").pack(anchor="w", padx=22, pady=(8, 4))
        card = ttk.Frame(self.root, style="Card.TFrame")
        card.pack(fill="x", padx=22, pady=2)

        row1 = ttk.Frame(card, style="Card.TFrame")
        row1.pack(fill="x", padx=10, pady=(10, 4))
        for name in DEFAULT_PRESETS:
            ttk.Button(
                row1, text=name, style=f"{name}.TButton",
                command=lambda n=name: self.apply_preset(DEFAULT_PRESETS[n], n == "Standard", n)
            ).pack(side="left", padx=3, expand=True, fill="x")

        self.custom_row = ttk.Frame(card, style="Card.TFrame")
        self.custom_row.pack(fill="x", padx=10, pady=(2, 10))
        self.rebuild_custom_buttons()

    def _build_sliders(self):
        ttk.Label(self.root, text="PICTURE & COLOR CALIBRATION (SCROLL WHEEL TO FINE-TUNE)", style="Header.TLabel").pack(anchor="w", padx=22, pady=(10, 4))
        card = ttk.Frame(self.root, style="Card.TFrame")
        card.pack(fill="x", padx=22, pady=2)

        for idx, (label, key, min_v, max_v, def_v, is_float, step) in enumerate(SLIDER_SPECS):
            self._add_slider(card, label, key, min_v, max_v, def_v, is_float, step, 12 if idx == 0 else 4, 12 if idx == 7 else 4)

    def _build_footer(self):
        bottom = ttk.Frame(self.root)
        bottom.pack(fill="x", padx=22, pady=14)
        ttk.Button(bottom, text="Save Monitor Profile", style="Accent.TButton", command=self.save_monitor_profile).pack(side="left", padx=(0, 6))
        ttk.Button(bottom, text="+ Save New Mode", style="NewMode.TButton", command=self.add_custom_preset).pack(side="left", padx=6)

        self.reg_text = tk.StringVar(value="Unregister Windows" if is_registered() else "Register in Windows")
        ttk.Button(bottom, textvariable=self.reg_text, command=self.toggle_windows_registration).pack(side="left", padx=6)
        ttk.Button(bottom, text="Reset Display", style="Reset.TButton", command=lambda: self.apply_preset(DEFAULT_PRESETS["Standard"], True, "Standard")).pack(side="right")

        meta_card = ttk.Frame(self.root, style="Card.TFrame")
        meta_card.pack(fill="x", padx=22, pady=(0, 8))
        self.meta_var = tk.StringVar(value="")
        ttk.Label(meta_card, textvariable=self.meta_var, style="Card.TLabel", foreground="#d4d4dc", font=("Consolas", 10)).pack(anchor="w", padx=14, pady=10)

        self.status = tk.StringVar(value="Ready")
        ttk.Label(self.root, textvariable=self.status, style="Header.TLabel").pack(anchor="w", padx=22)

    def _add_slider(self, parent, label, key, min_v, max_v, default_v, is_float, step, pad_top, pad_bot):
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

    def current_dev(self):
        return self.label_to_dev.get(self.selected_label.get(), "")

    def get_current_cfg(self):
        return {k: v[0].get() for k, v in self.controls.items()}

    def set_controls(self, cfg):
        for k, (var, txt, default_v, is_float) in self.controls.items():
            val = cfg.get(k, default_v)
            var.set(val)
            txt.set(f"{val:.2f}" if is_float else str(int(val)))
        self.update_display()

    def rebuild_custom_buttons(self):
        for w in self.custom_row.winfo_children():
            w.destroy()
        customs = self.data.get("custom_presets", {})
        if not customs:
            ttk.Label(self.custom_row, text="No custom modes saved yet. Click '+ Save New Mode' below.", style="Card.TLabel").pack(side="left", padx=4)
            return
        for name, cfg in customs.items():
            ttk.Button(self.custom_row, text=f"* {name}", style="Custom.TButton", command=lambda c=cfg, n=name: self.apply_preset(c, False, n)).pack(side="left", padx=3)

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
        popup.configure(bg=ACCENT_COLOR)
        popup.geometry(f"360x120+{(x1+x2)//2-180}+{(y1+y2)//2-60}")
        tk.Label(popup, text=self.selected_label.get(), bg=ACCENT_COLOR, fg="white", font=("Segoe UI", 13, "bold"), wraplength=330).pack(expand=True)
        self.root.after(1400, popup.destroy)

    def apply_preset(self, preset_cfg, reset_rgb=False, mode_name="Mode"):
        rgb = {c: self.controls[c][0].get() for c in ("red", "green", "blue")}
        new_cfg = preset_cfg.copy()
        if not reset_rgb:
            new_cfg.update(rgb)
        self.set_controls(new_cfg)
        self.status.set(f"Applied {mode_name} mode")

    def update_display(self):
        dev = self.current_dev()
        if dev:
            cfg = self.get_current_cfg()
            self.session_state[dev] = cfg
            set_gamma(dev, cfg)

    def apply_to_all_now(self):
        cfg = self.get_current_cfg()
        for dev, _, _ in self.displays:
            self.session_state[dev] = cfg.copy()
            set_gamma(dev, cfg)
        self.status.set("Synced settings to ALL connected monitors")

      def save_monitor_profile(self):
        dev = self.current_dev()
        if dev:
            cfg = self.get_current_cfg()
            self.session_state[dev] = cfg.copy()
            self.data.setdefault("monitors", {})[dev] = cfg
            save_data(self.data)
            self.status.set(f"Saved permanent profile for {self.selected_label.get()}")

    def toggle_windows_registration(self):
        if is_registered():
            unregister_windows_app()
            self.reg_text.set("Register in Windows")
            self.status.set("Removed from Windows Start Menu, Startup & Installed Apps")
        else:
            register_windows_app()
            self.reg_text.set("Unregister Windows")
            self.status.set("Registered in Windows Start Menu, Startup & Installed Apps")

    def on_device_change(self, _=None):
        self.combo.selection_clear()
        dev = self.current_dev()
        self.meta_var.set(get_monitor_metadata(dev))
        self.set_controls(self.session_state.get(dev, DEFAULT_PRESETS["Standard"]))

    def reapply_saved(self):
        self.data = load_data()
        for dev, _, _ in self.displays:
            if dev in self.data.get("monitors", {}):
                cfg = self.data["monitors"][dev]
                self.session_state[dev] = cfg.copy()
                set_gamma(dev, cfg)

    def hide_to_tray(self):
        self.root.withdraw()

    def show_window(self):
        self.root.after(0, self._restore_window)

    def _restore_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def quit_app(self):
        self.tray.stop()
        self.root.after(0, self.root.destroy)

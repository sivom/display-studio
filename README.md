# Display Studio

A lightweight, dark-themed Windows utility for calibrating brightness, gamma, warmth, and RGB color balance across multiple displays. 

Built using Python's standard library (`tkinter` and `ctypes` via `gdi32.SetDeviceGammaRamp`), **Display Studio** works universally across external monitors, laptop screens, and docking stations—even when DisplayPort MST hubs or HDMI adapters block hardware DDC/CI commands.

## Features

* **Universal Multi-Monitor Support:** Dynamically detects all active Windows displays (`DISPLAY1`, `DISPLAY2`, etc.) with an on-screen **Identify** overlay.
* **Works Behind Docks & Adapters:** Adjusts color and luminance at the GPU driver level, bypassing DDC/CI hardware blocks.
* **Precision Picture & Color Sliders:**
  * **Brightness (`20% – 100%`)**
  * **Contrast / Gamma (`0.70 – 1.40`)**
  * **Shadow Detail / Black Lift (`0% – 25%`)**
  * **Warmth / Blue Light Filter (`0% – 100%`)**
  * **Color Vibrance (`-30 to +30`)**
  * **Individual Red, Green, and Blue Trims (`70% – 100%`)** for matching different monitor panels side-by-side
* **Built-in & Custom Activity Modes:** One-click switching between *Standard*, *Office Work*, *Text / Coding*, *Reading*, and *Video / Movie*—while preserving your custom RGB white-balance calibration—plus unlimited user-saved custom modes.
* **Sync & Per-Monitor Profiles:** Save individual calibrations per monitor or sync settings across all screens at once.
* **Zero External Dependencies:** Runs on standard Python 3 on Windows with no third-party `pip` packages required.

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/sivom/display-studio.git
   cd display-studio
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Silent Startup Mode (Optional):**
   Apply your saved monitor profiles automatically on Windows boot without opening the UI:
   ```bash
   pythonw.exe app.py --apply
   ```

## Notes & Limitations

* **Windows HDR:** Windows bypasses legacy GDI gamma ramps while HDR is enabled on a display. Disable HDR in Windows Display Settings if sliders do not affect a specific screen.
* **Full-Screen Exclusive Games:** Some legacy full-screen games override Windows gamma tables while active; borderless windowed mode preserves your settings.

## License

MIT

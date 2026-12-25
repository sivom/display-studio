# Display Studio

A dark-themed Windows utility for adjusting screen luminance, contrast, warmth, and RGB color balance across multiple displays.

![UI Preview](screenshot.png)

## Features
- **Multi-Screen Control:** Detects attached monitors and reads hardware resolution, refresh rate, GPU name, and EDID details.
- **Dock Compatible:** Modifies output through Windows GDI (`SetDeviceGammaRamp`), working even when docks or adapters block DDC/CI.
- **Activity Modes:** Includes *Standard*, *Office*, *Coding*, *Reading*, *Movie*, *Photo*, and *Video* presets plus custom user profiles.
- **System Tray & Auto-Start:** Minimizes to the Windows notification area and can register itself in Start Menu, Installed Apps, and Startup.

## Setup & Usage

1. **Clone and create a virtual environment:**
   ```powershell
   git clone https://github.com
   cd display-studio
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Run from Python:**
   ```powershell
   python main.py
   ```

3. **Build a Standalone Executable (Optional):**
   ```powershell
   pip install pyinstaller
   pyinstaller --noconfirm --onefile --windowed --name "Display Studio" --icon="icon.ico" main.py
   ```
   Launch `dist\Display Studio.exe` and click **Register in Windows** inside the window to add Start Menu, Startup (`--tray`), and Installed Apps entries.

## License
MIT


## Support

If this tool helped calibrate your monitors, you can support the project via [Buy Me a Coffee](https://buymeacoffee.com).


## Support

If **Display Studio** helped calibrate your monitors, you can support the project here:

[![Buy Me A Coffee](https://shields.io)](https://buymeacoffee.com)

# Display Studio

A dark-themed Windows utility for calibrating brightness, contrast, warmth, and RGB color balance across multiple monitors using Python's built-in libraries.

![Display Studio UI](assets/screenshot.png)

## Highlights

* **Multi-Monitor Support:** Detects connected screens and displays hardware resolution, refresh rate, GPU adapter, and EDID info.
* **Dock & Adapter Friendly:** Adjusts color and luminance via Windows GDI (`SetDeviceGammaRamp`), bypassing DDC/CI blocks.
* **7 Built-in Presets:** Switch between *Standard*, *Office*, *Coding*, *Reading*, *Movie*, *Photo*, and *Video*, or save custom modes.
* **8 Calibration Sliders:** Tune Brightness, Gamma, Black Lift, Warmth, Vibrance, and individual Red/Green/Blue trims.

## Usage

```bash
git clone https://github.com
cd display-studio
python app.py
```

Run `pythonw.exe app.py --apply` on startup to load saved monitor profiles silently.

## License

MIT

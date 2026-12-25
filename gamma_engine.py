import ctypes
from ctypes import wintypes
import json
import os

gdi32 = ctypes.WinDLL("gdi32.dll")
user32 = ctypes.WinDLL("user32.dll")
CONFIG_FILE = "calibration.json"

DEFAULT_PRESETS = {
    "Standard":      {"brightness": 100, "gamma": 1.00, "black_lift": 0,  "warmth": 0,  "vibrance": 0,   "red": 100, "green": 100, "blue": 100},
    "Office":   {"brightness": 85,  "gamma": 1.02, "black_lift": 2,  "warmth": 15, "vibrance": 0,   "red": 100, "green": 100, "blue": 100},
    "Coding": {"brightness": 78,  "gamma": 1.08, "black_lift": 4,  "warmth": 25, "vibrance": -10, "red": 100, "green": 100, "blue": 100},
    "Reading":  {"brightness": 78,  "gamma": 0.98, "black_lift": 2,  "warmth": 45, "vibrance": -10, "red": 100, "green": 100, "blue": 100},
    "Movie":         {"brightness": 100, "gamma": 1.15, "black_lift": 3,  "warmth": 5,  "vibrance": 20,  "red": 100, "green": 100, "blue": 100},
    "Photo":    {"brightness": 90,  "gamma": 1.00, "black_lift": 0,  "warmth": 0,  "vibrance": 0,   "red": 100, "green": 100, "blue": 100},
    "Video":    {"brightness": 100, "gamma": 1.05, "black_lift": 2,  "warmth": 0,  "vibrance": 5,   "red": 100, "green": 100, "blue": 100},
}

class MONITORINFOEX(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD),
        ("szDevice", wintypes.WCHAR * 32),
    ]

class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("DeviceName", wintypes.WCHAR * 32),
        ("DeviceString", wintypes.WCHAR * 128),
        ("StateFlags", wintypes.DWORD),
        ("DeviceID", wintypes.WCHAR * 128),
        ("DeviceKey", wintypes.WCHAR * 128),
    ]

def get_display_devices():
    results = []
    def callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
        info = MONITORINFOEX()
        info.cbSize = ctypes.sizeof(MONITORINFOEX)
        if user32.GetMonitorInfoW(hMonitor, ctypes.byref(info)):
            dev_path = info.szDevice
            dd = DISPLAY_DEVICEW()
            dd.cb = ctypes.sizeof(DISPLAY_DEVICEW)
            friendly = dev_path.replace("\\\\.\\", "")
            if user32.EnumDisplayDevicesW(dev_path, 0, ctypes.byref(dd), 0):
                mon_name = dd.DeviceString.strip()
                if mon_name and mon_name != "Generic PnP Monitor":
                    friendly = f"{friendly} - {mon_name}"
                else:
                    friendly = f"{friendly} (External/PnP)"
            rect = (info.rcMonitor.left, info.rcMonitor.top, info.rcMonitor.right, info.rcMonitor.bottom)
            results.append((dev_path, friendly, rect))
        return True

    MonitorEnumProc = ctypes.WINFUNCTYPE(
        wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
    )
    user32.EnumDisplayMonitors(0, 0, MonitorEnumProc(callback), 0)
    return results

class DEVMODEW(ctypes.Structure):
    _fields_ = [
        ("dmDeviceName", wintypes.WCHAR * 32),
        ("dmSpecVersion", wintypes.WORD),
        ("dmDriverVersion", wintypes.WORD),
        ("dmSize", wintypes.WORD),
        ("dmDriverExtra", wintypes.WORD),
        ("dmFields", wintypes.DWORD),
        ("dmPositionX", wintypes.LONG),
        ("dmPositionY", wintypes.LONG),
        ("dmDisplayOrientation", wintypes.DWORD),
        ("dmDisplayFixedOutput", wintypes.DWORD),
        ("dmColor", wintypes.SHORT),
        ("dmDuplex", wintypes.SHORT),
        ("dmYResolution", wintypes.SHORT),
        ("dmTTOption", wintypes.SHORT),
        ("dmCollate", wintypes.SHORT),
        ("dmFormName", wintypes.WCHAR * 32),
        ("dmLogPixels", wintypes.WORD),
        ("dmBitsPerPel", wintypes.DWORD),
        ("dmPelsWidth", wintypes.DWORD),
        ("dmPelsHeight", wintypes.DWORD),
        ("dmDisplayFlags", wintypes.DWORD),
        ("dmDisplayFrequency", wintypes.DWORD),
    ]

def get_monitor_metadata(device_name):
    dm = DEVMODEW()
    dm.dmSize = ctypes.sizeof(DEVMODEW)
    res_str = "Unknown"
    if user32.EnumDisplaySettingsW(device_name, -1, ctypes.byref(dm)):
        res_str = f"{dm.dmPelsWidth}x{dm.dmPelsHeight} @ {dm.dmDisplayFrequency}Hz ({dm.dmBitsPerPel}-bit) • Pos ({dm.dmPositionX}, {dm.dmPositionY})"

    adapter = "Unknown GPU"
    dd_adapt = DISPLAY_DEVICEW()
    dd_adapt.cb = ctypes.sizeof(DISPLAY_DEVICEW)
    if user32.EnumDisplayDevicesW(None, 0, ctypes.byref(dd_adapt), 0):
        # Match adapter to device_name
        idx = 0
        while user32.EnumDisplayDevicesW(None, idx, ctypes.byref(dd_adapt), 0):
            if dd_adapt.DeviceName == device_name:
                adapter = dd_adapt.DeviceString.strip()
                break
            idx += 1

    mon_id = ""
    dd_mon = DISPLAY_DEVICEW()
    dd_mon.cb = ctypes.sizeof(DISPLAY_DEVICEW)
    if user32.EnumDisplayDevicesW(device_name, 0, ctypes.byref(dd_mon), 0):
        parts = dd_mon.DeviceID.split("\\")
        mon_id = f" • ID: {parts[1]}" if len(parts) > 1 else ""

    return f"{res_str}\nAdapter: {adapter}{mon_id}"

def set_gamma(device_name, cfg):
    hdc = gdi32.CreateDCW("DISPLAY", device_name, None, None)
    if not hdc:
        return
    ramp = (wintypes.WORD * 256 * 3)()
    bright = cfg.get("brightness", 100) / 100.0
    gamma = cfg.get("gamma", 1.0)
    lift = (cfg.get("black_lift", 0) / 100.0) * 0.15
    warmth = cfg.get("warmth", 0) / 100.0
    vibrance = cfg.get("vibrance", 0) / 100.0

    r_mult = bright * (cfg.get("red", 100) / 100.0)
    g_mult = bright * (cfg.get("green", 100) / 100.0) * (1.0 - warmth * 0.15)
    b_mult = bright * (cfg.get("blue", 100) / 100.0) * (1.0 - warmth * 0.45)

    for i in range(256):
        norm = i / 255.0
        val = pow(norm, gamma)
        if vibrance != 0:
            s_curve = val - (vibrance * 0.12) * (val * (1.0 - val) * (0.5 - val) * 4.0)
            val = max(0.0, min(1.0, s_curve))
        val = lift + val * (1.0 - lift)
        base = val * 65535.0
        ramp[0][i] = min(65535, max(0, int(base * r_mult)))
        ramp[1][i] = min(65535, max(0, int(base * g_mult)))
        ramp[2][i] = min(65535, max(0, int(base * b_mult)))

    gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp))
    gdi32.DeleteDC(hdc)

def load_data():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"monitors": {}, "custom_presets": {}}

def save_data(data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=2)





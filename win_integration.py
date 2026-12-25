import os
import subprocess
import sys
import winreg

APP_NAME = "Display Studio"
REG_UNINSTALL_PATH = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\DisplayStudio"
REG_RUN_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"

def get_launch_command():
    if getattr(sys, "frozen", False):
        exe_path = sys.executable
        work_dir = os.path.dirname(exe_path)
        return exe_path, "", work_dir, exe_path
    else:
        script_path = os.path.abspath(sys.argv[0])
        work_dir = os.path.dirname(script_path)
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if not os.path.exists(pythonw):
            pythonw = sys.executable
        ico = os.path.join(work_dir, "icon.ico")
        return pythonw, f'"{script_path}"', work_dir, ico if os.path.exists(ico) else pythonw

def get_start_menu_shortcut():
    return os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs", f"{APP_NAME}.lnk")

def is_registered():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_PATH):
            return True
    except OSError:
        return False

def _create_shortcut(lnk_path, target, args, work_dir, icon):
    ps = (
        f'$ws = New-Object -ComObject WScript.Shell; '
        f'$s = $ws.CreateShortcut("{lnk_path}"); '
        f'$s.TargetPath = "{target}"; '
        f'$s.Arguments = \'{args}\'; '
        f'$s.WorkingDirectory = "{work_dir}"; '
        f'$s.IconLocation = "{icon}"; '
        f'$s.Save()'
    )
    subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps], check=False)

def register_windows_app():
    target, args, work_dir, icon = get_launch_command()
    tray_args = f"{args} --tray".strip()
    startup_cmd = f'"{target}" {tray_args}'.strip()

    _create_shortcut(get_start_menu_shortcut(), target, args, work_dir, icon)

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH) as key:
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, startup_cmd)

    uninstall_cmd = f'"{target}" --uninstall'.strip()
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_PATH) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "sivom")
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, icon)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, work_dir)
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, uninstall_cmd)
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)

def unregister_windows_app():
    lnk = get_start_menu_shortcut()
    if os.path.exists(lnk):
        try:
            os.remove(lnk)
        except OSError:
            pass
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, APP_NAME)
    except OSError:
        pass
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_PATH)
    except OSError:
        pass

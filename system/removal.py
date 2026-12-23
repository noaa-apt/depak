import shutil, subprocess, sys, time

from core.config import DATA, HIDE, ID_KEY, RUN_KEY, STOP
from system.process import running

def uninstall():
    if not input("Type y to uninstall depak (y/n): ").strip().lower() == "y":
        return print("Cancelled.")
    import winreg
    DATA.mkdir(parents=True, exist_ok=True)
    STOP.touch()
    print("Stopping depak (waits for any unzip in progress)...")
    while running():
        time.sleep(0.5)
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, "depak")
    except FileNotFoundError:
        pass
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, ID_KEY)
    except FileNotFoundError:
        pass
    shutil.rmtree(DATA, ignore_errors=True)
    subprocess.Popen(f'cmd /c ping -n 5 127.0.0.1 >nul & del /f /q "{sys.executable}"', creationflags=HIDE)
    print("depak uninstalled. Your files were not touched.")

import importlib.util, subprocess, sys, time
from pathlib import Path

from core.config import FROZEN, ID_KEY, RUN_KEY, STOP, VERSION, load, save
from system.process import running, start_background

def install_libraries():
    needed = {"watchdog": "watchdog", "windows_toasts": "windows-toasts", "PyInstaller": "pyinstaller"}
    missing = [pkg for mod, pkg in needed.items() if not importlib.util.find_spec(mod)]
    if missing:
        print("Installing:", ", ".join(missing))
        if subprocess.call([sys.executable, "-m", "pip", "install", *missing]):
            sys.exit("Library install failed. See the pip messages shown here, then run depak again.")
        importlib.invalidate_caches()
    else:
        print("All libraries are installed.")

def register():
    import winreg
    for key, name, value in ((ID_KEY, "DisplayName", "depak"), (RUN_KEY, "depak", f'conhost.exe --headless "{sys.executable}" --run')):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key) as k:
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, value)

def build_exe():
    here = Path(__file__).resolve().parents[1]
    if running():
        print("Stopping the old depak first...")
        STOP.touch()
        while running():
            time.sleep(0.5)
        time.sleep(2)
    collect = [a for m in ("windows_toasts", "winrt") for a in ("--collect-all", m)]
    subprocess.check_call([sys.executable, "-m", "PyInstaller", "--onefile", "--console", "--clean", "--noconfirm",
                           "--name", "depak", *collect, "--paths", str(here), str(here / "depak.py")], cwd=here)
    exe = here / "dist" / "depak.exe"
    print("\nBuilt:", exe, "\nStarting it now...")
    subprocess.call([str(exe)])

def wizard():
    print(f"\n  depak {VERSION} setup: FurPride Systems\n")
    if not FROZEN:
        print("[1/3] Libraries")
        install_libraries()
    print("\n[2/3] Pick an alert style\n  1. Windows Notification\n  2. Popup")
    choice = ""
    while choice not in ("1", "2"):
        choice = input("Choose 1 or 2: ").strip()
    save({**load(), "alert": "windows" if choice == "1" else "popup"})
    print("\n[3/3] Finish")
    if FROZEN:
        register()
        start_background()
        print("depak is running and will start with Windows.\nTry:  .\\depak.exe --help")
        input("Press Enter to close...")
    else:
        build_exe()

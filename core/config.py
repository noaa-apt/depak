import json, os, sys, time
from pathlib import Path

VERSION, URL = "1.0.0", "https://furpri.de/software/depak"
APP_ID, MUTEX = "FurPride.Depak", "Local\\FurPrideDepak"
EXTS = (".zip", ".7z", ".rar")
FROZEN, HIDE = getattr(sys, "frozen", False), 0x08000000
DATA = Path(os.getenv("APPDATA") or Path.home()) / "depak"
CONFIG, STOP, LOG = DATA / "config.json", DATA / "stop", DATA / "depak.log"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
ID_KEY = rf"Software\Classes\AppUserModelId\{APP_ID}"

def load():
    cfg = {"alert": "popup", "muted": False}
    try:
        cfg.update(json.loads(CONFIG.read_text("utf-8")))
    except (OSError, ValueError):
        pass
    return cfg

def save(cfg):
    DATA.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(cfg), "utf-8")

def log(msg):
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%F %T')}  {msg}\n")
    except OSError:
        pass

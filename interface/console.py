import os, sys, time

from core.config import CONFIG, FROZEN, URL, VERSION, load, save
from system.provisioning import register, wizard
from system.removal import uninstall
from system.process import start_background
from system.service import run_background

HELP = "depak by FurPride Systems (www.furpri.de)\n\n" + "\n".join(f"  depak.exe {c:14}{d}" for c, d in (
    ("--help", "show commands"), ("--mute", "mute all popups and notifications"), ("--unmute", "unmute"), ("--uninstall", "safely uninstall depak"), ("--version", "show version and link"), ("--setup", "change alert style")))

def main():
    if not os.name == "nt":
        sys.exit("depak runs on Windows only.")
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    if not FROZEN:
        if arg:
            sys.exit("Commands work in depak.exe only. Run: python depak.py")
        return wizard()
    if arg == "--run":
        run_background()
    elif arg == "--help":
        print(HELP)
    elif arg == "--version":
        print(f"depak {VERSION}\n{URL}")
    elif arg in ("--mute", "--unmute"):
        muted = arg == "--mute"
        save({**load(), "muted": muted})
        print("depak muted." if muted else "depak unmuted.")
        if not muted:
            start_background()
    elif arg == "--uninstall":
        uninstall()
    elif arg == "--setup" or (not arg and not CONFIG.exists()):
        wizard()
    elif not arg:
        register()
        start_background()
        print("depak is running. See --help for commands.")
        time.sleep(3)
    else:
        print(f"Unknown command: {arg}\n\n{HELP}")

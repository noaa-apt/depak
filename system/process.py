import ctypes, os, subprocess, sys

from core.config import HIDE, MUTEX, STOP

def running():
    k = ctypes.windll.kernel32
    h = k.OpenMutexW(0x00100000, False, MUTEX)
    if h:
        k.CloseHandle(h)
    return bool(h)

def start_background():
    if not running():
        STOP.unlink(missing_ok=True)
        subprocess.Popen([sys.executable, "--run"], creationflags=HIDE, env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"),
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)

import ctypes, os, queue, threading
from pathlib import Path

from core.config import MUTEX, STOP, load, log
from core.extractor import extract
from system.provisioning import register
from system.sentinel import start_watching
from interface.native import NativeAlerts
from interface.overlay import OverlayAlerts

class App(NativeAlerts, OverlayAlerts):
    def __init__(self):
        import tkinter as tk
        self.tk, self.root = tk, tk.Tk()
        self.root.withdraw()
        self.found, self.results = queue.Queue(), queue.Queue()
        self.waiting, self.popup, self.toasts = [], None, []
        self.observer = start_watching(self.found)
        self.tick()

    def tick(self):
        cfg = load()
        if STOP.exists():
            self.observer.stop()
            return self.root.destroy()
        while not self.found.empty():
            path = self.found.get()
            if not cfg["muted"]:
                self.alert(cfg, "Unzip this file", path, lambda p=path: self.unzip(p))
        while not self.results.empty():
            title, detail = self.results.get()
            if not cfg["muted"]:
                self.alert(cfg, title, detail)
        if cfg["muted"]:
            self.waiting.clear()
            self.close()
        elif self.waiting and not self.popup:
            self.show(*self.waiting.pop(0))
        self.root.after(300, self.tick)

    def unzip(self, path):
        def work():
            try:
                out = extract(path)
                self.results.put(("Unzipped!", str(out)))
                os.startfile(out)
            except Exception as e:
                log(f"{path}: {e}")
                self.results.put(("Could not unzip", f"{Path(path).name}: {e}"))
        threading.Thread(target=work).start()

    def alert(self, cfg, title, detail, yes=None):
        text = Path(detail).name if yes else detail
        if cfg["alert"] == "windows":
            try:
                return self.toast(title, text, yes)
            except Exception as e:
                log(f"toast failed, using popup: {e}")
        self.waiting.append((title, text, yes))

def run_background():
    k = ctypes.windll.kernel32
    handle = k.CreateMutexW(None, False, MUTEX)
    if k.GetLastError() == 183:
        return
    STOP.unlink(missing_ok=True)
    try:
        register()
        ctypes.windll.user32.SetProcessDPIAware()
        App().root.mainloop()
    except Exception as e:
        log(f"fatal: {repr(e)}")
    finally:
        k.CloseHandle(handle)

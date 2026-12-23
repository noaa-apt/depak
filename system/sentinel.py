import os, threading, time
from pathlib import Path

from core.config import EXTS

def watch_folders():
    home = Path.home()
    found = [home] + [home / n for n in ("Downloads", "Documents", "Desktop", "Music", "Pictures", "Videos")]
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
        for name in ("Personal", "Desktop", "My Music", "My Pictures", "My Video", "{374DE290-123F-4565-9164-39C4925E467B}"):
            try:
                found.append(Path(os.path.expandvars(winreg.QueryValueEx(k, name)[0])))
            except OSError:
                pass
    return list({str(p).lower(): p for p in found if p.is_dir()}.values())

def signature(path):
    s = os.stat(path)
    return s.st_size, s.st_mtime_ns

def start_watching(found):
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer
    seen, pending, lock = {}, set(), threading.Lock()
    folders = watch_folders()
    for folder in folders:
        for p in folder.iterdir():
            try:
                if p.suffix.lower() in EXTS:
                    seen[str(p)] = signature(p)
            except OSError:
                pass

    def settle(path):
        last = None
        try:
            while os.path.isfile(path):
                time.sleep(1)
                now = signature(path)
                if now == last and now[0]:
                    try:
                        os.rename(path, path)
                        if not seen.get(path) == now:
                            seen[path] = now
                            found.put(path)
                        return
                    except OSError:
                        pass
                last = now
        except OSError:
            pass
        finally:
            with lock:
                pending.discard(path)

    class Handler(FileSystemEventHandler):
        def on_any_event(self, e):
            if e.is_directory or e.event_type not in ("created", "moved", "modified"):
                return
            path = os.fsdecode(e.dest_path if e.event_type == "moved" else e.src_path)
            if path.lower().endswith(EXTS):
                with lock:
                    if path in pending:
                        return
                    pending.add(path)
                threading.Thread(target=settle, args=(path,), daemon=True).start()

    obs = Observer()
    for folder in folders:
        obs.schedule(Handler(), str(folder), recursive=False)
    obs.start()
    return obs

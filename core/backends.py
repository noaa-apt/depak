import os, shutil, subprocess, threading, zipfile
from concurrent.futures import ThreadPoolExecutor

from core.config import HIDE
from core.safety import safe_parts

def unzip_fast(src, dest):
    with zipfile.ZipFile(src) as z:
        infos = z.infolist()
    if any(i.flag_bits & 1 for i in infos):
        raise RuntimeError("Password protected archive")
    if sum(i.file_size for i in infos) > shutil.disk_usage(dest).free:
        raise RuntimeError("Not enough disk space")
    files, dirs = {}, set()
    for i in infos:
        parts = safe_parts(i.filename)
        if parts:
            t = dest.joinpath(*parts)
            dirs.add(t if i.is_dir() else t.parent)
            if not i.is_dir():
                files[str(t).lower()] = (i, t)
    for d in sorted(dirs):
        d.mkdir(parents=True, exist_ok=True)
    local, handles = threading.local(), []

    def write(job):
        if not hasattr(local, "z"):
            local.z = zipfile.ZipFile(src)
            handles.append(local.z)
        with local.z.open(job[0]) as r, open(job[1], "wb") as w:
            shutil.copyfileobj(r, w, 1 << 20)

    try:
        with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as pool:
            list(pool.map(write, sorted(files.values(), key=lambda j: -j[0].file_size)))
    finally:
        for h in handles:
            h.close()

def find_7z():
    for p in (shutil.which("7z"), os.path.expandvars(r"%ProgramFiles%\7-Zip\7z.exe"),
              os.path.expandvars(r"%ProgramFiles(x86)%\7-Zip\7z.exe")):
        if p and os.path.isfile(p):
            return p

def run_tool(cmd):
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", creationflags=HIDE)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:] or "Extraction failed")

def unpack(src, dest):
    exe = os.path.expandvars(r"%ProgramFiles%\WinRAR\UnRAR.exe")
    if src.suffix.lower() == ".rar" and os.path.isfile(exe):
        run_tool([exe, "x", "-o+", "-p-", str(src), str(dest) + os.sep])
    else:
        tar = os.path.expandvars(r"%SystemRoot%\System32\tar.exe")
        run_tool([tar, "-xf", str(src), "-C", str(dest)])

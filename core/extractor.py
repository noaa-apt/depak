import shutil
from pathlib import Path

from core.backends import find_7z, run_tool, unpack, unzip_fast
from core.safety import keep_web_mark, safe_parts

def extract(src):
    src = Path(src)
    base = (safe_parts(src.stem) or ["archive"])[-1]
    final, n = src.parent / base, 2
    while final.exists():
        final, n = src.parent / f"{base} ({n})", n + 1
    temp = src.parent / f"{final.name}.depak-part"
    temp.mkdir()
    try:
        seven = find_7z()
        if seven:
            run_tool([seven, "x", "-y", "-pdepak-none", f"-o{temp}", str(src)])
        else:
            (unzip_fast if src.suffix.lower() == ".zip" else unpack)(src, temp)
        keep_web_mark(src, temp)
        temp.rename(final)
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    return final

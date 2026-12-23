BAD = '<>:"*' + chr(63) + chr(124)

def safe_parts(name):
    out = []
    for p in name.replace("\\", "/").split("/"):
        p = "".join("_" if c in BAD or ord(c) < 32 else c for c in p).rstrip(" .")
        s = p.split(".")[0].upper()
        if s in ("CON", "PRN", "AUX", "NUL") or (len(s) == 4 and s[:3] in ("COM", "LPT") and s[3].isdigit()):
            p = "_" + p
        if p:
            out.append(p)
    return out

def keep_web_mark(src, folder):
    try:
        with open(f"{src}:Zone.Identifier", "rb") as f:
            mark = f.read()
    except OSError:
        return
    for p in folder.rglob("*"):
        if p.is_file():
            try:
                with open(f"{p}:Zone.Identifier", "wb") as f:
                    f.write(mark)
            except OSError:
                pass

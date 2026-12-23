import ctypes

BG, FG, BLUE, GRAY = "#202124", "#f1f1f1", "#3b82f6", "#3c4043"

class OverlayAlerts:
    def work_area(self):
        from ctypes import wintypes
        r = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(r), 0)
        return r.right, r.bottom

    def show(self, title, text, yes):
        tk = self.tk
        win = self.popup = tk.Toplevel(self.root, bg=BLUE)
        win.withdraw()
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        box = tk.Frame(win, bg=BG, padx=12, pady=8)
        box.pack(fill="both", expand=True, padx=(3, 0))
        text = text if len(text) <= 42 else "..." + text[-39:]
        for txt, font, color in ((f"depak: {title}", ("Segoe UI", 10, "bold"), FG), (text, ("Segoe UI", 9), "#b0b0b0")):
            tk.Label(box, text=txt, font=font, fg=color, bg=BG, anchor="w").pack(fill="x")
        row = tk.Frame(box, bg=BG)
        row.pack(anchor="e", pady=(6, 0))
        buttons = [("Yes", BLUE, lambda: (self.close(), yes())), ("No", GRAY, self.close)] if yes else [("OK", GRAY, self.close)]
        for txt, color, action in buttons:
            tk.Button(row, text=txt, width=7, bg=color, fg=FG, bd=0, activebackground=color, activeforeground=FG, command=action).pack(side="left", padx=(6, 0))
        win.update_idletasks()
        w, h = max(300, win.winfo_reqwidth()), win.winfo_reqheight()
        right, bottom = self.work_area()
        x, end = right - w - 10, bottom - h - 10

        def slide(y):
            if win.winfo_exists():
                win.geometry(f"{w}x{h}+{x}+{y}")
                if y > end:
                    win.after(12, slide, max(end, y - max(2, (y - end) // 4)))

        win.deiconify()
        slide(bottom)
        win.after(30000 if yes else 6000, lambda: win.winfo_exists() and self.close())

    def close(self):
        if self.popup:
            self.popup.destroy()
            self.popup = None

from core.config import APP_ID

class NativeAlerts:
    def toast(self, title, text, yes):
        from windows_toasts import InteractableWindowsToaster, Toast, ToastButton
        toaster, t = InteractableWindowsToaster("depak", APP_ID), Toast([title, text[:200]])
        if yes:
            t.AddAction(ToastButton("Yes", "yes"))
            t.AddAction(ToastButton("No", "no"))
            t.on_activated = lambda e: yes() if e.arguments == "yes" else None
        toaster.show_toast(t)
        self.toasts = (self.toasts + [(toaster, t)])[-20:]

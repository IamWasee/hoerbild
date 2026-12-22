"""
start.py – Startet Hörbild mit Startbild (Splash) und eigenem Icon.

Das Laden von librosa/matplotlib dauert einige Sekunden. Solange zeigt ein
randloses Fenster das Startbild mit Ladeanzeige; danach öffnet die App.
Aufruf: pythonw start.py [optional: datei.mp3]
"""
import sys
import time
import tkinter as tk
from pathlib import Path

HIER = Path(__file__).resolve().parent
ASSETS = HIER / "assets"
ICON_ICO = ASSETS / "icon.ico"
ICON_PNG = ASSETS / "icon.png"
SPLASH = ASSETS / "splash.png"

BG, ACCENT, MUTED, LINE = "#0e0e10", "#ff6b4a", "#8a8893", "#2a2a30"


def windows_vorbereiten() -> None:
    """Eigenes Taskleisten-Icon (statt Python-Logo) und scharfe Darstellung."""
    try:
        from ctypes import windll
        windll.shell32.SetCurrentProcessExplicitAppUserModelID("Hoerbild.App.2")
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:  # noqa: BLE001 – nicht Windows oder alte Version
        pass


def icon_setzen(fenster: tk.Misc) -> None:
    try:
        if ICON_ICO.is_file():
            fenster.iconbitmap(default=str(ICON_ICO))
        if ICON_PNG.is_file():
            fenster._icon_img = tk.PhotoImage(file=str(ICON_PNG))  # Referenz halten
            fenster.iconphoto(True, fenster._icon_img)
    except tk.TclError:
        pass


class Splash:
    """Randloses Startfenster mit Bild, Statuszeile und Fortschrittsbalken."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.configure(bg=BG)
        icon_setzen(self.root)
        try:
            self.bild = tk.PhotoImage(file=str(SPLASH))
            w, h = self.bild.width(), self.bild.height()
        except tk.TclError:
            self.bild, w, h = None, 760, 440
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 3}")

        self.c = tk.Canvas(self.root, width=w, height=h, bg=BG, highlightthickness=0)
        self.c.pack()
        if self.bild:
            self.c.create_image(0, 0, image=self.bild, anchor="nw")
        else:
            self.c.create_text(52, 200, text="Hörbild", fill="#e8e6e1",
                               font=("Segoe UI", 60, "bold"), anchor="w")
        self.w, self.h = w, h
        self.status = self.c.create_text(40, h - 22, text="Starte …", fill=MUTED,
                                         font=("Segoe UI", 9), anchor="w")
        self.c.create_line(40, h - 40, w - 40, h - 40, fill=LINE, width=2)
        self.balken = self.c.create_line(40, h - 40, 40, h - 40, fill=ACCENT, width=2)
        self.anteil = 0.0
        self._einblenden()

    def _einblenden(self):
        try:
            for a in range(0, 11):
                self.root.attributes("-alpha", a / 10)
                self.root.update()
                time.sleep(0.015)
        except tk.TclError:
            pass

    def schritt(self, anteil: float, text: str) -> None:
        """Fortschritt sanft bis `anteil` animieren und Text zeigen."""
        self.c.itemconfigure(self.status, text=text)
        ziel = max(self.anteil, min(1.0, anteil))
        while self.anteil < ziel - 1e-3:
            self.anteil += (ziel - self.anteil) * 0.35 + 0.002
            x = 40 + (self.w - 80) * min(self.anteil, 1.0)
            self.c.coords(self.balken, 40, self.h - 40, x, self.h - 40)
            self.root.update()
            time.sleep(0.012)
        self.root.update()

    def schliessen(self) -> None:
        try:
            for a in range(10, -1, -2):
                self.root.attributes("-alpha", a / 10)
                self.root.update()
                time.sleep(0.015)
        except tk.TclError:
            pass
        self.root.destroy()


def main() -> None:
    windows_vorbereiten()
    t0 = time.time()
    splash = Splash()
    try:
        splash.schritt(0.15, "Lade Rechenbibliotheken (NumPy) …")
        import numpy  # noqa: F401
        splash.schritt(0.35, "Lade Audio-Analyse (librosa) …")
        import librosa  # noqa: F401
        splash.schritt(0.60, "Lade Grafik (matplotlib) …")
        import matplotlib  # noqa: F401
        matplotlib.use("TkAgg")
        splash.schritt(0.80, "Lade Psychoakustik, Gesang und Text …")
        sys.path.insert(0, str(HIER))
        import hoerbild_app
        splash.schritt(1.0, "Bereit")
        while time.time() - t0 < 1.4:  # Startbild kurz stehen lassen
            splash.root.update()
            time.sleep(0.02)
    except Exception as exc:  # noqa: BLE001
        splash.root.destroy()
        fehler = tk.Tk()
        fehler.withdraw()
        from tkinter import messagebox
        messagebox.showerror("Hörbild konnte nicht starten",
                             f"{exc}\n\nFehlende Pakete installieren mit:\n"
                             f"python -m pip install -r requirements.txt")
        fehler.destroy()
        return
    splash.schliessen()

    app = hoerbild_app.HoerbildApp(sys.argv[1] if len(sys.argv) > 1 else None)
    icon_setzen(app)
    app.mainloop()


if __name__ == "__main__":
    main()

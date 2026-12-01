"""Grafische Oberfläche für spiegeln.py.

Starten:  Doppelklick auf spiegeln.pyw (ohne Konsolenfenster)
     oder:  python spiegeln.pyw

Die eigentliche Bildverarbeitung steckt in spiegeln.py, das weiterhin
auch direkt über die Kommandozeile benutzt werden kann.
"""

from __future__ import annotations

import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

HERE = Path(__file__).resolve().parent
TITEL = "Bilder spiegeln"


def _venv_python() -> Path | None:
    """Pfad zum (konsolenlosen) Python einer .venv neben dem Skript, falls vorhanden."""
    if sys.platform == "win32":
        kandidaten = [HERE / ".venv" / "Scripts" / "pythonw.exe",
                      HERE / ".venv" / "Scripts" / "python.exe"]
    else:
        kandidaten = [HERE / ".venv" / "bin" / "python"]
    return next((p for p in kandidaten if p.exists()), None)


def _fehler_anzeigen(text: str) -> None:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(TITEL, text)
    root.destroy()


class SpiegelApp(tk.Tk):
    def __init__(self, spiegle_bild, finde_bilder) -> None:
        super().__init__()
        self._spiegle_bild = spiegle_bild
        self._finde_bilder = finde_bilder
        self._meldungen: queue.Queue = queue.Queue()
        self._laeuft = False

        self.title(TITEL)
        self.minsize(520, 420)

        self.ordner = tk.StringVar()
        self.richtung = tk.StringVar(value="horizontal")
        self.ueberschreiben = tk.BooleanVar(value=False)
        self.rekursiv = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Bereit.")

        self._baue_oberflaeche()

    # ---------------------------------------------------------------- Aufbau
    def _baue_oberflaeche(self) -> None:
        rahmen = ttk.Frame(self, padding=12)
        rahmen.pack(fill="both", expand=True)
        rahmen.columnconfigure(1, weight=1)

        ttk.Label(rahmen, text="Ordner:").grid(row=0, column=0, sticky="w")
        ttk.Entry(rahmen, textvariable=self.ordner).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(rahmen, text="Durchsuchen…", command=self._ordner_waehlen).grid(row=0, column=2)

        ttk.Label(rahmen, text="Richtung:").grid(row=1, column=0, sticky="w", pady=(10, 0))
        richtungen = ttk.Frame(rahmen)
        richtungen.grid(row=1, column=1, columnspan=2, sticky="w", padx=6, pady=(10, 0))
        ttk.Radiobutton(richtungen, text="Horizontal (links ↔ rechts)",
                        variable=self.richtung, value="horizontal").pack(side="left")
        ttk.Radiobutton(richtungen, text="Vertikal (oben ↕ unten)",
                        variable=self.richtung, value="vertikal").pack(side="left", padx=(12, 0))

        optionen = ttk.Frame(rahmen)
        optionen.grid(row=2, column=1, columnspan=2, sticky="w", padx=6, pady=(6, 0))
        ttk.Checkbutton(optionen, text="Unterordner einbeziehen",
                        variable=self.rekursiv).pack(side="left")
        ttk.Checkbutton(optionen, text="Originale überschreiben",
                        variable=self.ueberschreiben).pack(side="left", padx=(12, 0))

        self.start_knopf = ttk.Button(rahmen, text="Spiegeln", command=self._starten)
        self.start_knopf.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(12, 6))

        self.fortschritt = ttk.Progressbar(rahmen, mode="determinate")
        self.fortschritt.grid(row=4, column=0, columnspan=3, sticky="ew")

        protokoll_rahmen = ttk.Frame(rahmen)
        protokoll_rahmen.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=(8, 0))
        rahmen.rowconfigure(5, weight=1)
        self.protokoll = tk.Text(protokoll_rahmen, height=10, state="disabled", wrap="word")
        leiste = ttk.Scrollbar(protokoll_rahmen, command=self.protokoll.yview)
        self.protokoll.configure(yscrollcommand=leiste.set)
        self.protokoll.pack(side="left", fill="both", expand=True)
        leiste.pack(side="right", fill="y")

        ttk.Label(rahmen, textvariable=self.status).grid(row=6, column=0, columnspan=3,
                                                         sticky="w", pady=(6, 0))

    # ---------------------------------------------------------------- Aktionen
    def _ordner_waehlen(self) -> None:
        gewaehlt = filedialog.askdirectory(title="Ordner mit Bildern wählen")
        if gewaehlt:
            self.ordner.set(gewaehlt)

    def _schreibe(self, text: str) -> None:
        self.protokoll.configure(state="normal")
        self.protokoll.insert("end", text + "\n")
        self.protokoll.see("end")
        self.protokoll.configure(state="disabled")

    def _starten(self) -> None:
        if self._laeuft:
            return
        ordner = Path(self.ordner.get().strip())
        if not self.ordner.get().strip() or not ordner.is_dir():
            messagebox.showwarning(TITEL, "Bitte einen gültigen Ordner auswählen.")
            return

        bilder = self._finde_bilder(ordner, self.rekursiv.get())
        if not bilder:
            messagebox.showinfo(TITEL, f"Keine unterstützten Bilder in\n{ordner}\ngefunden.")
            return

        if self.ueberschreiben.get() and not messagebox.askyesno(
            TITEL,
            f"{len(bilder)} Originalbild(er) werden überschrieben.\n"
            "Das lässt sich nicht rückgängig machen.\n\nFortfahren?",
            icon="warning",
        ):
            return

        self._laeuft = True
        self.start_knopf.state(["disabled"])
        self.protokoll.configure(state="normal")
        self.protokoll.delete("1.0", "end")
        self.protokoll.configure(state="disabled")
        self.fortschritt.configure(maximum=len(bilder), value=0)
        self._schreibe(f"Gefunden: {len(bilder)} Bild(er). Richtung: {self.richtung.get()}.")
        self.status.set("Spiegle Bilder…")

        threading.Thread(
            target=self._arbeite,
            args=(bilder, self.richtung.get(), self.ueberschreiben.get()),
            daemon=True,
        ).start()
        self.after(100, self._meldungen_abholen)

    def _arbeite(self, bilder, richtung: str, ueberschreiben: bool) -> None:
        """Läuft im Hintergrund-Thread, damit das Fenster nicht einfriert."""
        erfolgreich = fehler = 0
        for pfad in bilder:
            try:
                self._spiegle_bild(pfad, richtung, ueberschreiben)
                erfolgreich += 1
            except Exception as e:  # noqa: BLE001 – jede Datei einzeln melden
                fehler += 1
                self._meldungen.put(("text", f"Fehler – {pfad.name}: {e}"))
            self._meldungen.put(("schritt", None))
        self._meldungen.put(("fertig", (erfolgreich, fehler)))

    def _meldungen_abholen(self) -> None:
        try:
            while True:
                art, inhalt = self._meldungen.get_nowait()
                if art == "text":
                    self._schreibe(inhalt)
                elif art == "schritt":
                    self.fortschritt.step(1)
                elif art == "fertig":
                    self._abschliessen(*inhalt)
                    return
        except queue.Empty:
            pass
        self.after(100, self._meldungen_abholen)

    def _abschliessen(self, erfolgreich: int, fehler: int) -> None:
        self._laeuft = False
        self.start_knopf.state(["!disabled"])
        self._schreibe("=" * 40)
        self._schreibe(f"Erfolgreich verarbeitet: {erfolgreich}")
        self._schreibe(f"Fehlgeschlagen:          {fehler}")
        self.status.set(f"Fertig: {erfolgreich} gespiegelt, {fehler} Fehler.")


def main() -> None:
    try:
        import PIL  # noqa: F401
    except ImportError:
        # Mit globalem Python ohne Pillow gestartet, aber eine .venv existiert -> dort neu starten.
        venv_python = _venv_python()
        if sys.prefix == sys.base_prefix and venv_python is not None:
            subprocess.Popen([str(venv_python), str(Path(__file__).resolve())], cwd=HERE)
            return
        _fehler_anzeigen("Das Paket 'Pillow' fehlt.\n\nInstallieren mit:\n  pip install Pillow")
        return

    sys.path.insert(0, str(HERE))
    from spiegeln import finde_bilder, spiegle_bild

    SpiegelApp(spiegle_bild, finde_bilder).mainloop()


if __name__ == "__main__":
    main()

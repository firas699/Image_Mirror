"""Grafische Oberfläche für spiegeln.py.

Starten:  Doppelklick auf spiegeln.pyw (ohne Konsolenfenster)
     oder:  python spiegeln.pyw

Die eigentliche Bildverarbeitung steckt in spiegeln.py, das weiterhin
auch direkt über die Kommandozeile benutzt werden kann.

Diese Datei darf auch allein liegen (z. B. als Kopie auf dem Desktop). Der
Projektordner (mit ``spiegeln.py``) wird in dieser Reihenfolge gesucht:

1. Ordner aus der Umgebungsvariable ``IMAGE_MIRROR_HOME``
2. Ordner, in dem diese Datei liegt
3. ``PROJEKT_ORDNER`` (unten fest eingetragen – bei Umzug des Projekts anpassen)

Jeder Startfehler landet in ``%LOCALAPPDATA%\\Image_Mirror\\spiegeln.log``,
weil eine .pyw-Datei keine Konsole hat.
"""

from __future__ import annotations

import logging
import os
import queue
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import traceback
from logging.handlers import RotatingFileHandler
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

TITEL = "Bilder spiegeln"
APP_ORDNER = "Image_Mirror"
MODUL_DATEI = "spiegeln.py"
UMGEBUNGSVARIABLE = "IMAGE_MIRROR_HOME"

# Fest eingetragener Projektordner (für Kopien des Starters außerhalb des Projekts).
PROJEKT_ORDNER = Path(r"C:\Users\Benfraj\Downloads\Image_Mirror")

log = logging.getLogger("spiegeln_gui")


# ---------------------------------------------------------------- Protokoll
def _protokoll_einrichten() -> Path:
    """Logdatei als Allererstes einrichten, damit auch Importfehler protokolliert werden."""
    ordner = Path(tempfile.gettempdir())
    for basis in (os.environ.get("LOCALAPPDATA"), str(Path.home())):
        if basis:
            try:
                (Path(basis) / APP_ORDNER).mkdir(parents=True, exist_ok=True)
                ordner = Path(basis) / APP_ORDNER
                break
            except OSError:
                continue
    datei = ordner / "spiegeln.log"
    try:
        handler: logging.Handler = RotatingFileHandler(
            datei, maxBytes=500_000, backupCount=2, encoding="utf-8")
    except OSError:
        handler = logging.NullHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-7s  %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    return datei


def _ausnahmen_protokollieren() -> None:
    """Unbehandelte Fehler (auch in Threads und Tk-Callbacks) ins Log schreiben."""
    def text(typ, wert, tb) -> str:
        return "".join(traceback.format_exception(typ, wert, tb))

    sys.excepthook = lambda t, v, tb: log.critical("Unbehandelter Fehler:\n%s", text(t, v, tb))
    threading.excepthook = lambda a: log.critical(
        "Unbehandelter Fehler im Thread:\n%s", text(a.exc_type, a.exc_value, a.exc_traceback))
    tk.Tk.report_callback_exception = lambda _s, t, v, tb: log.error(
        "Fehler in der Oberfläche:\n%s", text(t, v, tb))


def _fehler_anzeigen(text: str) -> None:
    """Ohne Konsole wären Fehler sonst unsichtbar."""
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(TITEL, text)
        root.destroy()
    except Exception:  # noqa: BLE001 – das Log hat den Fehler trotzdem
        log.exception("Fehlermeldung konnte nicht angezeigt werden")


# ---------------------------------------------------------------- Projekt finden
def _kandidaten() -> list[Path]:
    liste = []
    if os.environ.get(UMGEBUNGSVARIABLE):
        liste.append(Path(os.environ[UMGEBUNGSVARIABLE]))
    liste += [Path(__file__).resolve().parent, PROJEKT_ORDNER]
    return list(dict.fromkeys(liste))


def _projekt_finden() -> Path | None:
    return next((o for o in _kandidaten() if (o / MODUL_DATEI).is_file()), None)


def _venv_python(projekt: Path) -> Path | None:
    """Pfad zum (konsolenlosen) Python einer .venv im Projektordner, falls vorhanden."""
    if sys.platform == "win32":
        kandidaten = [projekt / ".venv" / "Scripts" / "pythonw.exe",
                      projekt / ".venv" / "Scripts" / "python.exe"]
    else:
        kandidaten = [projekt / ".venv" / "bin" / "python"]
    return next((p for p in kandidaten if p.exists()), None)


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
    logdatei = _protokoll_einrichten()
    _ausnahmen_protokollieren()
    log.info("Starter: %s (Python %s, %s)", Path(__file__).resolve(),
             sys.version.split()[0], sys.executable)

    projekt = _projekt_finden()
    if projekt is None:
        gesucht = "\n".join(f"  • {p}" for p in _kandidaten())
        log.error("'%s' nicht gefunden. Gesucht in:\n%s", MODUL_DATEI, gesucht)
        _fehler_anzeigen(
            f"Die Programmdatei „{MODUL_DATEI}“ wurde nicht gefunden.\n\nGesucht in:\n{gesucht}\n\n"
            f"Abhilfe: In dieser Datei PROJEKT_ORDNER anpassen, die Umgebungsvariable "
            f"{UMGEBUNGSVARIABLE} setzen oder statt einer Kopie eine Verknüpfung "
            f"auf den Desktop legen.\n\nProtokoll:\n{logdatei}"
        )
        return
    log.info("Projektordner: %s", projekt)

    try:
        import PIL  # noqa: F401
    except ImportError:
        # Mit globalem Python ohne Pillow gestartet, aber eine .venv existiert -> dort neu starten.
        venv_python = _venv_python(projekt)
        if sys.prefix == sys.base_prefix and venv_python is not None:
            log.info("Pillow fehlt – Neustart mit %s", venv_python)
            try:
                subprocess.Popen([str(venv_python), str(Path(__file__).resolve())], cwd=projekt)
            except OSError as exc:
                log.exception("Neustart mit der .venv fehlgeschlagen")
                _fehler_anzeigen(f"Neustart mit der .venv fehlgeschlagen:\n{exc}\n\nProtokoll:\n{logdatei}")
            return
        log.error("Pillow fehlt (Python: %s)", sys.executable)
        _fehler_anzeigen("Das Paket 'Pillow' fehlt.\n\nInstallieren mit:\n  pip install Pillow"
                         f"\n\nProtokoll:\n{logdatei}")
        return

    sys.path.insert(0, str(projekt))
    try:
        from spiegeln import finde_bilder, spiegle_bild
    except BaseException as exc:  # noqa: BLE001 – spiegeln.py ruft bei Fehlern sys.exit() auf
        log.exception("Programm konnte nicht geladen werden")
        _fehler_anzeigen(f"Programm konnte nicht geladen werden:\n{exc!r}\n\nProtokoll:\n{logdatei}")
        return

    try:
        SpiegelApp(spiegle_bild, finde_bilder).mainloop()
    except Exception as exc:  # noqa: BLE001 – letzte Rettung, sonst stirbt die App stumm
        log.exception("Unerwarteter Fehler")
        _fehler_anzeigen(f"Unerwarteter Fehler:\n{exc}\n\nProtokoll:\n{logdatei}")


if __name__ == "__main__":
    main()

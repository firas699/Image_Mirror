# Image_Mirror

Spiegelt alle Bilder in einem Ordner – horizontal (links ↔ rechts) oder vertikal (oben ↕ unten).
Es gibt eine **Fensterversion** (`spiegeln.pyw`) und eine **Kommandozeilenversion** (`spiegeln.py`).

## Voraussetzungen

- Python 3.9 oder neuer – unter Windows das offizielle Python von [python.org](https://www.python.org/downloads/)
  (nicht das MSYS2/MinGW-Python aus manchen Git-Bash-Installationen)
- [Pillow](https://pypi.org/project/Pillow/)

**Windows – PowerShell**

```powershell
py -3 -m pip install Pillow
```

**Windows – Git Bash**

```bash
py -3 -m pip install Pillow    # falls "py" nicht gefunden wird: vollständigen Pfad zur python.exe von python.org verwenden
```

**macOS / Linux**

```bash
python3 -m pip install Pillow
```

> Optional mit virtueller Umgebung: `py -3 -m venv .venv` und dann
> `.venv\Scripts\python.exe -m pip install Pillow` (PowerShell) bzw. `.venv/Scripts/python.exe -m pip install Pillow` (Git Bash).
> `spiegeln.pyw` nutzt eine vorhandene `.venv` automatisch.

## Fensterversion (Doppelklick)

Unter Windows einfach **`spiegeln.pyw` doppelklicken** – es öffnet sich ein Fenster ohne Konsole:

1. **Durchsuchen…** – Ordner mit den Bildern wählen.
2. **Richtung** – horizontal oder vertikal.
3. Optional **Unterordner einbeziehen** und/oder **Originale überschreiben** (mit Sicherheitsabfrage).
4. **Spiegeln** klicken – Fortschritt und Ergebnis erscheinen im Fenster.

Aus dem Terminal startet man das Fenster mit `python spiegeln.pyw`.

**Starter auf dem Desktop:** Am saubersten ist eine Verknüpfung (Rechtsklick auf `spiegeln.pyw` →
*Senden an* → *Desktop (Verknüpfung erstellen)*). Eine **Kopie** von `spiegeln.pyw` funktioniert
ebenfalls. Sie sucht den Projektordner (mit `spiegeln.py`) in dieser Reihenfolge:

1. Ordner aus der Umgebungsvariable `IMAGE_MIRROR_HOME`
2. Ordner, in dem der Starter liegt
3. `PROJEKT_ORDNER` – oben in `spiegeln.pyw` fest eingetragen; nach einem Umzug des Projekts anpassen

**Startfehler** werden in `%LOCALAPPDATA%\Image_Mirror\spiegeln.log` protokolliert. Eine `.pyw`
hat keine Konsole – erscheint das Fenster nicht, steht der Grund dort.

## Kommandozeile – Schnellstart

Alle Bilder im Ordner `Screenshots` vertikal spiegeln und die Originale direkt ersetzen:

```powershell
python spiegeln.py Screenshots --richtung vertikal --ueberschreiben
```

> ⚠️ **Achtung:** Mit `--ueberschreiben` werden die Originaldateien ersetzt. Das lässt sich nicht rückgängig machen – vorher am besten eine Sicherungskopie des Ordners anlegen.

## Verwendung

```
python spiegeln.py <ordner> [--richtung horizontal|vertikal] [--ueberschreiben] [--rekursiv]
```

| Option | Beschreibung | Standard |
|---|---|---|
| `<ordner>` | Pfad zum Ordner mit den Bildern (Pflichtangabe) | – |
| `--richtung horizontal` | Spiegelt links ↔ rechts | ✔ |
| `--richtung vertikal` | Spiegelt oben ↕ unten | |
| `--ueberschreiben` | Überschreibt die Originalbilder | aus |
| `--rekursiv` | Durchsucht auch alle Unterordner | aus |

Ohne `--ueberschreiben` wird neben jedem Bild eine neue Datei mit dem Zusatz `_gespiegelt` angelegt, z. B. `bild.png` → `bild_gespiegelt.png`.

## Weitere Beispiele

```powershell
# Horizontal spiegeln, Originale bleiben erhalten
python spiegeln.py Screenshots

# Vertikal spiegeln, als neue Dateien
python spiegeln.py Screenshots --richtung vertikal

# Inklusive aller Unterordner, Originale überschreiben
python spiegeln.py C:\Bilder --rekursiv --ueberschreiben
```

## Unterstützte Formate

`.png`, `.jpg`, `.jpeg`, `.bmp`, `.gif`, `.tiff`, `.webp` (Groß-/Kleinschreibung egal)

## Ausgabe

Nach dem Durchlauf zeigt das Skript eine Zusammenfassung:

```
Gefunden: 12 Bild(er). Richtung: vertikal.
ACHTUNG: Originaldateien werden überschrieben!
========================================
Spiegeln abgeschlossen
========================================
Erfolgreich verarbeitet: 12
Fehlgeschlagen:           0
========================================
```

Fehlgeschlagene Dateien werden am Ende mit Fehlermeldung aufgelistet.

## Hinweise

- **EXIF-Drehung:** Die Ausrichtung aus den EXIF-Daten (z. B. bei Handyfotos) wird vor dem Spiegeln angewendet, damit das Ergebnis richtig herum ist.
- **Metadaten:** Beim Speichern gehen EXIF-Metadaten verloren.
- **JPEG-Qualität:** JPEGs werden neu komprimiert, dabei kann die Qualität leicht sinken.
- **Animierte GIFs:** Es wird nur das erste Einzelbild gespiegelt und gespeichert.
- **Mehrfaches Ausführen:** Ohne `--ueberschreiben` werden bei einem erneuten Lauf auch die `_gespiegelt`-Dateien wieder erfasst (→ `bild_gespiegelt_gespiegelt.png`).

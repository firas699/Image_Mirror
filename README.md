# spiegeln.py

Spiegelt alle Bilder in einem Ordner – horizontal (links ↔ rechts) oder vertikal (oben ↕ unten).

## Voraussetzungen

- Python 3.9 oder neuer
- [Pillow](https://pypi.org/project/Pillow/)

```powershell
pip install Pillow
```

## Schnellstart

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

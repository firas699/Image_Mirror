#!/usr/bin/env python3
r"""
Spiegelt alle Bilder in einem Ordner (horizontal oder vertikal).

Verwendung:
python spiegeln.py <ordner> [--richtung horizontal|vertikal] [--ueberschreiben]

Beispiele:
python spiegeln.py C:\Bilder --richtung horizontal
python spiegeln.py C:\Bilder --richtung vertikal --ueberschreiben
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Fehler: Das Paket 'Pillow' wird benötigt. Installiere es mit:")
    print("  pip install Pillow")
    sys.exit(1)

# Unterstützte Bildformate
UNTERSTUETZTE_FORMATE = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".webp"}


def spiegle_bild(pfad: Path, richtung: str, ueberschreiben: bool) -> Path:
    """Spiegelt ein einzelnes Bild und speichert es."""
    with Image.open(pfad) as bild:
        # EXIF-Rotation berücksichtigen (wichtig bei Handyfotos)
        bild = ImageOps.exif_transpose(bild)

        if richtung == "horizontal":
            gespiegelt = bild.transpose(Image.FLIP_LEFT_RIGHT)
        else:  # vertikal
            gespiegelt = bild.transpose(Image.FLIP_TOP_BOTTOM)

        if ueberschreiben:
            ziel = pfad
        else:
            ziel = pfad.with_stem(pfad.stem + "_gespiegelt")

        gespiegelt.save(ziel)
    return ziel


def finde_bilder(ordner: Path, rekursiv: bool) -> list[Path]:
    """Alle unterstützten Bilddateien im Ordner (optional mit Unterordnern)."""
    muster = "**/*" if rekursiv else "*"
    return [
        p for p in ordner.glob(muster)
        if p.is_file() and p.suffix.lower() in UNTERSTUETZTE_FORMATE
    ]


def main():
    parser = argparse.ArgumentParser(description="Spiegelt alle Bilder in einem Ordner.")
    parser.add_argument("ordner", type=str, help="Pfad zum Ordner mit den Bildern")
    parser.add_argument(
        "--richtung",
        choices=["horizontal", "vertikal"],
        default="horizontal",
        help="Spiegelrichtung (Standard: horizontal)",
    )
    parser.add_argument(
        "--ueberschreiben",
        action="store_true",
        help="Originalbilder überschreiben statt neue Dateien zu erstellen",
    )
    parser.add_argument(
        "--rekursiv",
        action="store_true",
        help="Auch Unterordner durchsuchen",
    )
    args = parser.parse_args()

    ordner = Path(args.ordner)
    if not ordner.is_dir():
        print(f"Fehler: '{ordner}' ist kein gültiger Ordner.")
        sys.exit(1)

    bilddateien = finde_bilder(ordner, args.rekursiv)

    if not bilddateien:
        print(f"Keine unterstützten Bilder in '{ordner}' gefunden.")
        return

    print(f"Gefunden: {len(bilddateien)} Bild(er). Richtung: {args.richtung}.")
    if args.ueberschreiben:
        print("ACHTUNG: Originaldateien werden überschrieben!")

    erfolgreich = 0
    fehler = 0
    fehlerdetails = []
    for pfad in bilddateien:
        try:
            spiegle_bild(pfad, args.richtung, args.ueberschreiben)
            erfolgreich += 1
        except Exception as e:
            fehler += 1
            fehlerdetails.append(f"{pfad.name}: {e}")

    print("=" * 40)
    print("Spiegeln abgeschlossen")
    print("=" * 40)
    print(f"Erfolgreich verarbeitet: {erfolgreich}")
    print(f"Fehlgeschlagen:           {fehler}")
    print("=" * 40)

    if fehlerdetails:
        print("\nDetails zu Fehlern:")
        for detail in fehlerdetails:
            print(f"  - {detail}")


if __name__ == "__main__":
    main()
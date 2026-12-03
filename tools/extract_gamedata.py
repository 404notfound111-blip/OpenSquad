# Holt die Spieldaten-CSVs (assets/csv_logic/*.csv) aus der Original-APK in den Ordner GameData des Servers.
# Aufruf (einmalig):  python tools\extract_gamedata.py <Pfad\zur\OpenSquad-r1.apk> [Zielordner]
# Ohne Zielordner wird der Ordner GameData neben dem Ordner "tools" benutzt.
import os
import sys
import zipfile

PREFIX = "assets/csv_logic/"


def main():
    if len(sys.argv) not in (2, 3):
        print("Aufruf: python tools\\extract_gamedata.py <APK-Datei> [Zielordner]")
        sys.exit(1)
    apk = sys.argv[1]
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "GameData")
    out = os.path.abspath(sys.argv[2] if len(sys.argv) == 3 else default)
    if not os.path.isfile(apk):
        print(f"FEHLER: APK nicht gefunden: {apk}")
        sys.exit(1)
    try:
        zin = zipfile.ZipFile(apk)
    except zipfile.BadZipFile:
        print("FEHLER: Das ist keine gültige APK-Datei.")
        sys.exit(1)
    os.makedirs(out, exist_ok=True)
    count = 0
    with zin:
        for info in zin.infolist():
            name = info.filename
            if name.startswith(PREFIX) and name.lower().endswith(".csv") and ".." not in name:
                target = os.path.join(out, os.path.basename(name))   # nur der Dateiname, nie fremde Pfade
                with zin.open(info) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                count += 1
    if count == 0:
        print(f"FEHLER: In der APK wurden keine CSV-Dateien unter {PREFIX} gefunden.")
        sys.exit(1)
    print(f"Fertig: {count} Dateien nach {out} entpackt.")


if __name__ == "__main__":
    main()

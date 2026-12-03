# Setzt die Serveradresse in der gepatchten Squad-Busters-APK (Datei lib/arm64-v8a/libhaccycat.so, ein Frida-Skript als Klartext).
# Aufruf:  python patch_ip.py <Original.apk> <Ausgabe.apk> <IP-Adresse>
# Die Original-APK wird nicht verändert. Die Ausgabe ist UNSIGNIERT und muss danach signiert werden (siehe Anleitung).
import re
import sys
import zipfile

SCRIPT_ENTRY = "lib/arm64-v8a/libhaccycat.so"
OLD = b'Memory.allocUtf8String("127.0.0.1")'


def main():
    if len(sys.argv) != 4:
        print("Aufruf: python patch_ip.py <Original.apk> <Ausgabe.apk> <IP-Adresse>")
        sys.exit(1)
    src, dst, ip = sys.argv[1], sys.argv[2], sys.argv[3].strip()
    if not re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", ip) or any(int(p) > 255 for p in ip.split(".")):
        print(f"FEHLER: '{ip}' ist keine gültige IPv4-Adresse (Beispiel: 100.121.4.71).")
        sys.exit(1)
    if src == dst:
        print("FEHLER: Original und Ausgabe müssen verschiedene Dateien sein.")
        sys.exit(1)
    new = f'Memory.allocUtf8String("{ip}")'.encode()

    patched = dropped = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        names = zin.namelist()
        if SCRIPT_ENTRY not in names:
            print(f"FEHLER: {SCRIPT_ENTRY} nicht in der APK gefunden.")
            sys.exit(1)
        for info in zin.infolist():
            name = info.filename
            # Alte Signatur-Dateien entfernen, sonst passt die neue Signatur nicht dazu
            if name.startswith("META-INF/") and name.upper().endswith((".SF", ".RSA", ".DSA", ".EC", "MANIFEST.MF")):
                dropped += 1
                continue
            data = zin.read(info)
            if name == SCRIPT_ENTRY:
                if data.count(OLD) != 1:
                    print(f"FEHLER: Die erwartete Stelle kommt {data.count(OLD)}x vor (erwartet: 1x). "
                          "Ist die APK schon geändert oder eine andere Version?")
                    sys.exit(1)
                data = data.replace(OLD, new)
                patched += 1
            info.extra = b""                       # alte Ausrichtungsreste weg, zipalign macht das später neu
            zout.writestr(info, data, compress_type=info.compress_type)
    print(f"Fertig: Adresse auf {ip} gesetzt ({patched} Stelle), {dropped} alte Signatur-Dateien entfernt.")
    print(f"Ausgabe (unsigniert): {dst}")


if __name__ == "__main__":
    main()

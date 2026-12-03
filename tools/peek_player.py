# Zeigt den gespeicherten Spielstand (nur lesen, ändert nichts). Läuft auf dem PC und in Termux.
# Aufruf:  python tools/peek_player.py [Pfad/zur/players.sqlite]
# Ohne Pfad wird Classes/DataBase/players.sqlite im Server-Ordner benutzt.
import json
import os
import pathlib
import sqlite3
import sys
import time


def main():
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Classes", "DataBase", "players.sqlite")
    path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else default).resolve()
    if not path.exists():
        print(f"FEHLER: Datenbank nicht gefunden: {path}")
        sys.exit(1)
    con = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    rows = con.execute("select high, low, data from playerTable order by high, low").fetchall()
    print(f"Datenbank: {path}  ({len(rows)} Konten)")
    for high, low, raw in rows:
        d = json.loads(raw)
        res = d.get("resources", [])
        gems = res[0].get("val") if res else None
        others = {r.get("id"): r.get("val") for r in res[1:]}
        lock = d.get("elixirLockUntil", 0)
        lockText = time.strftime("%d.%m. %H:%M", time.localtime(lock)) if lock and lock > time.time() else "keine"
        print(f"\n=== Konto [{high}, {low}] '{d.get('name')}' | Stufe {d.get('expLevel')} ({d.get('expTokens')} XP) | Trophäen {d.get('trophies')}")
        print(f"Diamanten: {gems} | weitere Resources (ID: Wert): {others}")
        print(f"Skins ({len(d.get('skins', []))}): {d.get('skins')}")
        print(f"Pins ({len(d.get('pins', []))}): {d.get('pins')}")
        print(f"Ausgewählte Pins (Platz 0-3): {d.get('selPins')}")
        print("Charaktere mit Besonderheiten (ID: Skin / Elixir pts / Level):")
        for m in d.get("members", []):
            if any(k in m for k in ("skin", "pts", "lvl")):
                print(f"  {m.get('id')}: skin={m.get('skin')} pts={m.get('pts', 0)} lvl={m.get('lvl', 0)}")
        print(f"Elixir-Sperre bis: {lockText} | gekaufte Elixir-Karten im Durchgang: {d.get('elixirBought', [])} | Gratis-Geschenk zuletzt am Tag: {d.get('freebieDay')}")


if __name__ == "__main__":
    main()

# Liest die Spieldaten-CSV-Dateien aus dem Ordner GameData im Projektordner.
# Speicherort: Classes/Utilities/GameData.py
import csv, os

_BASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "GameData"))
_cache: dict = {}

MILESTONE_BASE = 4700000  # Meilenstein-ID = 4700000 + Zeile in exp_milestones.csv


def _rows(name: str) -> list:
    if name in _cache:
        return _cache[name]
    rows = []
    try:
        with open(os.path.join(_BASE, name), encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))[1:]  # erste Zeile nach der Kopfzeile ist die Typzeile
    except OSError:
        print(f"[GameData::] {name} nicht gefunden in {_BASE}")
    _cache[name] = rows
    return rows


def _indexByName(csvName: str, name: str):
    for i, row in enumerate(_rows(csvName)):
        if row.get("Name") == name:
            return i
    return None


def resourceIdByName(name: str):
    return _indexByName("resources.csv", name)


def characterIdByName(name: str):
    """Charakter-ID = Nummer unter den BENANNTEN Zeilen (Zeilen ohne Namen zählen nicht, wie bei skins.csv)."""
    for idx, row in namedRows("characters.csv"):
        if row.get("Name") == name:
            return idx
    return None


def characterNameById(characterID: int):
    for idx, row in namedRows("characters.csv"):
        if idx == characterID:
            return row.get("Name")
    return None


def resourceCap(resourceID: int):
    rows = _rows("resources.csv")
    if 0 <= resourceID < len(rows):
        value = rows[resourceID].get("MaxCapacity")
        if value:
            try:
                return int(value)
            except ValueError:
                return None
    return None


TROPHY_MILESTONE_BASE = 1600000  # Trophy-League-Belohnung = 1600000 + Zeile in trophy_milestones.csv


def _rewardFrom(csvName: str, index: int):
    """{"resource": Name, "amount": int, "character": Name} für eine Zeile (Felder können leer sein)."""
    rows = _rows(csvName)
    if not 0 <= index < len(rows):
        return None
    row = rows[index]
    amount = row.get("ResourceAmount") or "0"
    return {
        "resource": row.get("Resource") or "",
        "amount": int(amount) if amount.isdigit() else 0,
        "character": row.get("Character") or "",
    }


def milestoneReward(milestoneID: int):
    return _rewardFrom("exp_milestones.csv", milestoneID - MILESTONE_BASE)


def trophyMilestoneReward(milestoneID: int):
    return _rewardFrom("trophy_milestones.csv", milestoneID - TROPHY_MILESTONE_BASE)


def namedRows(csvName: str) -> list:
    """[(Index, Zeile)] nur für Zeilen mit Namen. Zeilen ohne Namen sind Fortsetzungen
    der Zeile davor und zählen nicht mit (außer RewardConfig.COUNT_BLANK_ROWS = True)."""
    from Classes.Utilities import RewardConfig as R
    result, count = [], 0
    for raw, row in enumerate(_rows(csvName)):
        if row.get("Name"):
            result.append((raw if R.COUNT_BLANK_ROWS else count, row))
            count += 1
    return result


def dealRows() -> list:
    """[(Nummer, Zeile)] für deals.csv. Die App zählt hier die leeren Fortsetzungszeilen mit
    (Vermutung aus dem Shop-Test: Nummer 10 zeigte auf das kostenlose Elixir). Umschaltbar mit
    RewardConfig.DEALS_RAW_INDEX = False."""
    from Classes.Utilities import RewardConfig as R
    if getattr(R, "DEALS_RAW_INDEX", True):
        return [(raw, row) for raw, row in enumerate(_rows("deals.csv")) if row.get("Name")]
    return namedRows("deals.csv")


def dealIndex(dealName: str) -> int:
    for idx, row in dealRows():
        if row.get("Name") == dealName:
            return idx
    return 0


def dealRow(dealName: str) -> dict:
    for idx, row in dealRows():
        if row.get("Name") == dealName:
            return row
    return {}


# ---- XP-Stufen (exp_levels.csv: Name = Stufe, ExpToNextLevel) ----
def expToNextLevel(level: int) -> int:
    for row in _rows("exp_levels.csv"):
        if row.get("Name") == str(level):
            try:
                return int(row.get("ExpToNextLevel") or 0)
            except ValueError:
                return 500
    return 500


def maxExpLevel() -> int:
    levels = [int(r["Name"]) for r in _rows("exp_levels.csv") if (r.get("Name") or "").isdigit()]
    return max(levels) if levels else 100


# ---- Skinpreis ----
def skinPrice(skinIdx: int) -> int:
    for idx, row in namedRows("skins.csv"):
        if idx == skinIdx:
            if row.get("CosmeticPrice"):
                try:
                    return int(row["CosmeticPrice"])
                except ValueError:
                    pass
            return {"1": 1500, "2": 2000}.get(row.get("Rarity"), 1000)
    return 1000


def dealValues(dealName: str) -> list:
    """Alle Werte aus ValueForExpLeague eines Deals (Hauptzeile + leere Fortsetzungszeilen), eine Zahl pro Liga."""
    rows = _rows("deals.csv")
    values = []
    for i, row in enumerate(rows):
        if row.get("Name") == dealName:
            j = i
            while True:
                v = (rows[j].get("ValueForExpLeague") or "").strip()
                if v.isdigit():
                    values.append(int(v))
                j += 1
                if j >= len(rows) or rows[j].get("Name"):
                    break
            break
    return values


# ---- Allgemeiner Zugriff auf beliebige CSV-Dateien in GameData/ ----
def rows(csvName: str) -> list:
    """Alle Datenzeilen einer beliebigen CSV in GameData/ (Kopf- und Typzeile übersprungen).
    Fehlt die Datei, steht eine Zeile im Log und die Liste ist leer."""
    return _rows(csvName)


# ---- Quests (quests.csv, Quest-Nr. = benannte Zeile, globale ID = 6300000 + Nr.) ----
QUEST_BASE = 6300000


def questNumber(value: int) -> int:
    """Akzeptiert die Zeilennummer (94) oder die globale ID (6300094)."""
    return value - QUEST_BASE if value >= QUEST_BASE else value


def questRow(number: int):
    number = questNumber(number)
    for idx, row in namedRows("quests.csv"):
        if idx == number:
            return row
    return None


def questReward(number: int):
    """{"type": RewardType, "amount": int, "target": CompletionCount} oder None."""
    row = questRow(number)
    if not row:
        return None
    try:
        amount = int(row.get("RewardAmount") or 0)
    except ValueError:
        amount = 0
    try:
        target = int(row.get("CompletionCount") or 0)
    except ValueError:
        target = 0
    return {"name": row.get("Name") or "", "type": row.get("RewardType") or "", "amount": amount, "target": target}


def questCandidates(ownedCharacterNames: set, excludeNumbers: set, excludeGroups: set) -> list:
    """[(Nummer, Gewicht, Gruppe)] der Quests, die neu vergeben werden dürfen:
    keine Special_/Tutorial_-Quests, kein SpecialEvent, kein Charakter-/Klassenzwang
    für Charaktere, die der Spieler nicht hat, keine Quest einer schon aktiven Gruppe."""
    result = []
    for idx, row in namedRows("quests.csv"):
        name = row.get("Name") or ""
        if name.startswith(("Special_", "Tutorial_")):
            continue
        if (row.get("SpecialEvent") or "").strip().lower() in ("true", "1"):
            continue
        if idx in excludeNumbers:
            continue
        group = (row.get("ExclusiveGroup") or "").strip()
        if group and group in excludeGroups:
            continue
        for field in ("RequiredCharacter", "TargetCharacter"):
            need = (row.get(field) or "").strip()
            if need and need not in ownedCharacterNames:
                break
        else:
            if (row.get("RequiredClass") or "").strip():
                continue  # Klassen-Zugehörigkeit prüfen wir (noch) nicht
            try:
                weight = max(1, int(row.get("Weight") or 1))
            except ValueError:
                weight = 1
            result.append((idx, weight, group))
    return result

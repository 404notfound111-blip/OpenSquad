# Baut den Shop pro Spieler: Skins (meistgespielte + zufällige), Münzen, Elixir, Pins.
# Speicherort: Classes/Utilities/ShopGenerator.py
import random, time, traceback
from collections import defaultdict
from Classes.Utilities import GameData
from Classes.Utilities import RewardConfig as R

FREE_GOLD_DEALS = ["GoldSmallFree", "GoldMidFree", "GoldBigFree", "GoldHugeFree", "GoldEpicFree"]
# Welcher Typ in welchen Shop-Bereich kommt. Aus den Screenshots:
#   "s" = Cosmetics-Bereich (blau, Skins) - bestätigt.
#   Der Elixir-Bereich (4 Felder, lila) bekommt offenbar einen der Bereiche special / i / e (siehe PROBE-Test).
#   Der Resources-Bereich (grün) besteht nur aus festen Paketen der App (resource_packs.csv), dort gibt es keine Felder für den Server.
DEFAULT_CATEGORY_MAP = {"skin": "s", "pin": "s", "coins": "special", "elixir": "i"}
ELIXIR_DEALS = ["PowerPointsSmall", "PowerPointsMid", "PowerPointsBig", "PowerPointsHuge", "PowerPointsEpic"]
# Modus 'native': Deals, die die App selbst für Charakter-Elixir benutzt (10 Elixir für 5 Diamanten, Vermutung aus deals.csv + Screenshot)
NATIVE_ELIXIR_DEALS = ["PlayablePowerPoints2", "PlayablePowerPoints3"]


def _rng(player) -> random.Random:
    """Gleicher Spieler + gleicher Zeitraum = gleiche Auswahl. Danach wechselt sie."""
    period = int(time.time() // (R.SHOP_REFRESH_HOURS * 3600))
    return random.Random(f"{player.accountID}:{period}")


def _ownedCharacterNames(player) -> set:
    names = set()
    for member in player.members:
        name = GameData.characterNameById(member.get("id", -1))
        if name:
            names.add(name)
    return names


def _topCharacterNames(player, rng) -> list:
    """Nach Spielhäufigkeit/Level (used, lvl, pts). Der Server sieht nicht, welche Charaktere
    im Kampf gespielt werden; das Level aus den Upgrades ist der beste Hinweis, den er hat."""
    scored = []
    for member in player.members:
        name = GameData.characterNameById(member.get("id", -1))
        if name:
            score = (member.get("used", 0), member.get("lvl", 0), member.get("pts", 0))
            scored.append((score, rng.random(), name))
    scored.sort(reverse=True)
    return [name for _, _, name in scored]


def _skinOffer(index: int, skinIdx: int) -> dict:
    price = GameData.skinPrice(skinIdx)
    dealName = {1000: "SkinCommon", 1500: "SkinRare", 2000: "SkinEpic"}.get(price, "SkinCommon")
    return {
        "type": "skin", "index": index, "cost": price, "amount": 1,
        "offerID": GameData.dealIndex(dealName),
        "itemID": R.SKIN_CLASS_BASE + skinIdx,
        "resourceID": R.COSMETIC_RESOURCE_ID,
    }


def _pickSkins(player, rng, exclude=()) -> list:
    ownedChars = _ownedCharacterNames(player)
    ownedSkins = set(player.skins) | {s - R.SKIN_CLASS_BASE for s in player.skins}
    candidates = [
        (idx, row) for idx, row in GameData.namedRows("skins.csv")
        if (row.get("CosmeticPrice") or row.get("Rarity") in ("1", "2"))   # Standard-Skins haben keinen Preis
        and (row.get("Disabled") or "").upper() != "TRUE"
        and row.get("Character") in ownedChars
        and idx not in ownedSkins
        and idx not in exclude
    ]
    byChar = defaultdict(list)
    for idx, row in candidates:
        byChar[row["Character"]].append((idx, row))

    chosen = []
    for name in _topCharacterNames(player, rng):          # meistgespielte zuerst, je 1 Skin
        if len(chosen) >= R.SHOP_SKINS_TOP:
            break
        if byChar.get(name):
            chosen.append(rng.choice(byChar[name]))

    rest = [c for c in candidates if c not in chosen]       # der Rest zufällig
    rng.shuffle(rest)
    chosen += rest[: max(0, R.SHOP_SKINS_TOTAL - len(chosen))]
    return chosen


def _pickPins(player, rng, exclude=()) -> list:
    if R.EMOTE_CLASS_BASE is None:
        return []
    ownedChars = _ownedCharacterNames(player)
    ownedPins = set(player.pins) | {p - R.EMOTE_CLASS_BASE for p in player.pins}
    candidates = [
        (idx, row) for idx, row in GameData.namedRows("emotes.csv")
        if row.get("Character") in ownedChars
        and (row.get("Disabled") or "").upper() != "TRUE"
        and idx not in ownedPins
        and idx not in exclude
    ]
    rng.shuffle(candidates)
    return candidates[: R.SHOP_PIN_SLOTS]


def freebieDay() -> int:
    """Tageszähler. Wechselt jeden Tag um FREEBIE_RESET_UTC_HOUR (Standard 08:00 UTC = 9 Uhr Winter / 10 Uhr Sommer in Wien)."""
    return int((time.time() - getattr(R, "FREEBIE_RESET_UTC_HOUR", 8) * 3600) // 86400)


def _freebie(player, day: int):
    """Das tägliche Gratis-Geschenk (erstes Feld im Cosmetics-Bereich). None, wenn heute schon abgeholt oder aus."""
    repeat = getattr(R, "FREEBIE_TEST_REPEAT", False)                 # Test: Geschenk beliebig oft abholbar
    if not getattr(R, "FREEBIE_ENABLED", True) or (getattr(player, "freebieDay", -1) == day and not repeat):
        return None
    frng = random.Random(f"{player.accountID}:freebie:{day}")      # jeden Tag neu gewürfelt, ohne Serie/Steigerung
    lucky = frng.random() < float(getattr(R, "FREEBIE_SKIN_CHANCE", 0.10))
    smallTypes = list(getattr(R, "FREEBIE_SMALL_TYPES", ["gems", "gold", "pin"]))
    kind = getattr(R, "FREEBIE_FORCE", None) or ("skin" if lucky else frng.choice(smallTypes))
    dealIdx = dict((row.get("Name"), idx) for idx, row in GameData.dealRows())
    base = {"type": "freebie", "kind": kind, "day": day, "cost": 0, "free": True, "resourceID": 0}

    if kind == "skin":
        ownedChars = _ownedCharacterNames(player)
        owned = set(player.skins) | {s - R.SKIN_CLASS_BASE for s in player.skins}
        cands = [idx for idx, row in GameData.namedRows("skins.csv")
                 if (row.get("CosmeticPrice") or row.get("Rarity") in ("1", "2"))
                 and (row.get("Disabled") or "").upper() != "TRUE"
                 and row.get("Character") in ownedChars and idx not in owned]
        if cands:
            idx = frng.choice(sorted(cands))
            base.update({"amount": 1, "offerID": dealIdx.get("SkinCommon", 0), "itemID": R.SKIN_CLASS_BASE + idx, "skinIdx": idx})
            return base
        kind = base["kind"] = "gems"                                  # kein Skin mehr frei: Ersatz
    if kind == "pin" and R.EMOTE_CLASS_BASE is not None:
        ownedChars = _ownedCharacterNames(player)
        owned = set(player.pins) | {p - R.EMOTE_CLASS_BASE for p in player.pins}
        cands = [idx for idx, row in GameData.namedRows("emotes.csv")
                 if row.get("Character") in ownedChars and (row.get("Disabled") or "").upper() != "TRUE" and idx not in owned]
        if cands:
            idx = frng.choice(sorted(cands))
            base.update({"amount": 1, "offerID": dealIdx.get("EmoteCommon", 0), "itemID": R.EMOTE_CLASS_BASE + idx, "pinIdx": idx})
            return base
        kind = base["kind"] = "gems"
    if kind == "gold":
        amount = int(getattr(R, "FREEBIE_GOLD", 25))
        base.update({"amount": amount, "offerID": dealIdx.get("GoldSmallFree", 0), "itemID": 300000 + R.COINS_RESOURCE_ID})
        return base
    amount = int(getattr(R, "FREEBIE_GEMS", 5))                       # gems (auch Ersatz)
    base.update({"kind": "gems", "amount": amount, "offerID": dealIdx.get("DiamondsSmallFree", 0), "itemID": 300000})
    return base


def _pickCoins(rng) -> list:
    deals = dict((row.get("Name"), (idx, row)) for idx, row in GameData.dealRows())
    names = [n for n in FREE_GOLD_DEALS if n in deals]
    rng.shuffle(names)
    return [deals[n] for n in names[: R.SHOP_COIN_SLOTS]]


def _pickElixir(rng, native=False) -> list:
    deals = dict((row.get("Name"), (idx, row)) for idx, row in GameData.dealRows())
    if native:
        slots = R.SHOP_ELIXIR_SLOTS
        names = [NATIVE_ELIXIR_DEALS[i % len(NATIVE_ELIXIR_DEALS)] for i in range(slots)]
        return [deals[n] for n in names if n in deals]
    names = [n for n in ELIXIR_DEALS if n in deals]
    rng.shuffle(names)
    return [deals[n] for n in names[: R.SHOP_ELIXIR_SLOTS]]


def _probe(player, rng) -> dict:
    """Test: jeder Bereich bekommt 2 verschiedene Skins, damit man sieht, welcher Bereich wo erscheint."""
    ownedChars = _ownedCharacterNames(player)
    ownedSkins = set(player.skins) | {s - R.SKIN_CLASS_BASE for s in player.skins}
    usable = [(idx, row) for idx, row in GameData.namedRows("skins.csv")
              if (row.get("CosmeticPrice") or row.get("Rarity") in ("1", "2"))
              and (row.get("Disabled") or "").upper() != "TRUE" and idx not in ownedSkins]
    mine = [c for c in usable if c[1].get("Character") in ownedChars]
    others = [c for c in usable if c not in mine]
    rng.shuffle(mine); rng.shuffle(others)
    picks = (mine + others)[:8]
    shop, counter, report = {"special": [], "i": [], "e": [], "s": []}, 0, {}
    for n, (idx, row) in enumerate(picks):
        category = ["special", "i", "e", "s"][n // 2]
        offer = _skinOffer(counter, idx)
        shop[category].append(offer)
        report.setdefault(category, []).append(row.get("Name"))
        counter += 1
    print("[ShopGenerator::] PROBE - Skins pro Bereich:", report)
    player.lastShop = shop
    return shop


def buildOffers(player, fallback: dict) -> dict:
    """Gibt die Angebote für dieses Home-Paket zurück. Bei Fehlern der alte Shop (fallback)."""
    if not R.SHOP_ENABLED:
        return fallback
    try:
        rng = _rng(player)
        if getattr(R, "SHOP_PROBE", False):
            return _probe(player, rng)
        shop = {"special": [], "i": [], "e": [], "s": []}
        categoryMap = dict(DEFAULT_CATEGORY_MAP)
        categoryMap.update(getattr(R, "SHOP_CATEGORY_MAP", {}))
        counter = 0
        offers = []   # (Kategorie, Angebot) in der Reihenfolge, in der LogicShopEntry sie schreibt

        day = freebieDay()
        freebie = _freebie(player, day)
        if freebie:
            offers.append((categoryMap["skin"], freebie))           # zuerst: wird das erste Feld im Cosmetics-Bereich
            print(f"[ShopGenerator::] Gratis-Geschenk heute: {freebie['kind']} (Tag {day})")
        exclPins = {freebie["pinIdx"]} if freebie and "pinIdx" in freebie else set()
        exclSkins = {freebie["skinIdx"]} if freebie and "skinIdx" in freebie else set()

        for idx, row in _pickPins(player, rng, exclPins):
            rare = row.get("Rarity") == "1"
            offers.append((categoryMap["pin"], {"type": "pin", "cost": 40 if rare else 20, "amount": 1,
                                         "offerID": GameData.dealIndex("EmoteRare" if rare else "EmoteCommon"),
                                         "itemID": R.EMOTE_CLASS_BASE + idx, "resourceID": R.COSMETIC_RESOURCE_ID}))

        for idx, row in _pickCoins(rng):
            amount = int(row.get("ValueForExpLeague") or 100)
            offers.append((categoryMap["coins"], {"type": "coins", "cost": 0, "amount": amount,
                                 "rewardResource": R.COINS_RESOURCE_ID, "rewardAmount": amount,
                                 "offerID": idx, "itemID": 300000 + R.COINS_RESOURCE_ID, "resourceID": 1}))

        elixirCategories = list(getattr(R, "SHOP_ELIXIR_CATEGORIES", [categoryMap["elixir"]]))
        elixirRes = GameData.resourceIdByName("PowerTokens")
        league = max(1, int(getattr(R, "SHOP_ELIXIR_LEAGUE", 5)))      # Menge und Stärke hängen von der Liga ab
        mode = getattr(R, "SHOP_ELIXIR_ITEM", "none")                 # none | character | resource | pts | native
        ownedIds = [m.get("id") for m in player.members if m.get("id") is not None]
        eRng = random.Random(f"{player.accountID}:elixir:{getattr(player, 'elixirCycle', 0)}")   # neue Auswahl pro Durchgang
        eRng.shuffle(ownedIds)
        now = time.time()
        lockUntil = getattr(player, "elixirLockUntil", 0)
        locked = now < lockUntil
        bought = set(getattr(player, "elixirBought", []))
        picks = [] if locked else _pickElixir(eRng, native=(mode == "native"))
        for n, (idx, row) in enumerate(picks):
            if n in bought:
                continue                                              # schon gekauft (bleibt auch nach Neustart weg)
            values = GameData.dealValues(row.get("Name")) or [10]
            amount = values[min(league, len(values)) - 1]
            offer = {"type": "elixir", "cost": int(row.get("CostAmount") or 0), "amount": amount,
                     "rewardResource": elixirRes, "rewardAmount": amount,
                     "offerID": idx, "itemID": 0, "resourceID": 0}      # bezahlt mit Diamanten
            offer["slot"] = n
            offer["slotCount"] = len(picks)
            if mode == "resource":
                offer["itemID"] = 300000 + (elixirRes or 0)
            elif mode == "pts" and ownedIds:
                # Anzeige wie 'resource' (die App zeigt die Karte), gebucht wird aber auf pts eines besessenen Charakters
                wanted = [c for c in getattr(R, "SHOP_ELIXIR_TARGET_IDS", []) if c in ownedIds]
                targets = wanted or ownedIds
                offer["itemID"] = 300000 + (elixirRes or 0)
                offer["character"] = targets[n % len(targets)]
            elif mode == "native" and ownedIds:
                # Karte wie die der App selbst: Charakter im Feld d, Deal PlayablePowerPoints (10 Elixir / 5 Diamanten)
                wanted = [c for c in getattr(R, "SHOP_ELIXIR_TARGET_IDS", []) if c in ownedIds]
                targets = wanted or ownedIds
                cid = targets[n % len(targets)]
                offer["itemID"] = 800000 + cid
                offer["character"] = cid
            elif mode == "character" and ownedIds:
                cid = ownedIds[n % len(ownedIds)]                      # Elixir für einen bestimmten Charakter
                offer["itemID"] = 800000 + cid
                offer["character"] = cid
            offers.append((elixirCategories[n % len(elixirCategories)], offer))

        pickedSkins = _pickSkins(player, rng, exclSkins)
        for idx, row in pickedSkins:
            offers.append((categoryMap["skin"], _skinOffer(0, idx)))
        print("[ShopGenerator::] Skins im Shop (Nr., Zeitraum %d): %s" % (
            int(time.time() // (R.SHOP_REFRESH_HOURS * 3600)), [idx for idx, _ in pickedSkins]))

        tps = float(getattr(R, "SHOP_TICKS_PER_SECOND", 20))          # Einheit des Timers (wird getestet)
        if locked:
            ticks = int(max(0, lockUntil - now) * tps)
        else:
            ticks = int(getattr(R, "SHOP_TIMER_TICKS", 1000))
        player.shopTimerTicks = ticks
        print(f"[ShopGenerator::] Elixir-Sperre: gesperrt={locked}, Timer={ticks} Ticks, schon gekauft={sorted(bought)}")
        order = {"special": 0, "i": 1, "e": 2, "s": 3}
        for category, offer in sorted(offers, key=lambda t: order.get(t[0], 9)):
            offer["bLimit"] = bool(getattr(R, "SHOP_BLIMIT", False))   # Test: True = Angebot nur einmal kaufbar
            offer["index"] = counter
            counter += 1
            shop[category].append(offer)
        print("[ShopGenerator::] Shop gesendet:", {c: [(o["type"], o["index"], o["cost"]) for o in v] for c, v in shop.items()})
        print("[ShopGenerator::] Elixir-Debug: mode=%s league=%s -> %s" % (mode, league,
              [(o["index"], "offerID", o["offerID"], "amount", o["amount"], "d", o["itemID"], "cost", o["cost"], "char", GameData.characterNameById(o["character"]) if "character" in o else None) for o in shop["i"]]))
        player.lastShop = shop   # damit ein Kauf (Command 519, Angebots-Nr.) dem richtigen Angebot zugeordnet werden kann
        return shop
    except Exception:
        traceback.print_exc()
        print("[ShopGenerator::] Fehler, es wird der alte Shop benutzt")
        return fallback

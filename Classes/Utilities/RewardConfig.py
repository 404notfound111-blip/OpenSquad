# Einstellungen fuer Belohnungen und Shop.
# Speicherort: Classes/Utilities/RewardConfig.py
# Hinweis: Jede Einstellung steht genau einmal in dieser Datei.

# ---------------- Belohnung nach jedem Kampf ----------------
EXP_PER_BATTLE = 300          # XP fuer den Weltenpfad (Stufen: exp_levels.csv)
TROPHIES_PER_BATTLE = 20      # Trophaeen fuer die Trophy League
GEMS_PER_BATTLE = 10          # Diamanten (resources[0]). Nie ueber ein paar Tausend gehen: die App kann nur ca. 2 Milliarden anzeigen
COINS_RESOURCE_ID = 1         # Gold (resources.csv), Obergrenze 500000
COINS_PER_BATTLE = 500
ORBS_RESOURCE_ID = 4          # "UnlockTokens" = Orbs, Obergrenze 150
ORBS_PER_BATTLE = 0
COSMETIC_RESOURCE_ID = 12     # Tickets: Skins und Pins kosten Cosmetic
COSMETIC_PER_BATTLE = 150     # 0 = aus

# Notfall-Obergrenzen, falls resources.csv nicht gefunden wird
RESOURCE_CAPS = {1: 500000, 4: 150}

# ---------------- Start-Inhalt ----------------
# Zusaetzliche Charaktere fuer jedes Konto (Zeilennummer in characters.csv, nur benannte Zeilen).
# Leer = nur die Start-Charaktere aus PlayerInstance.py.
BONUS_MEMBER_IDS = []
# Skins, die immer freigeschaltet sind (5500000 + Nummer; Goblin_Ninja = 5500002)
BONUS_SKIN_IDS = [5500002]

# ---------------- Quests ----------------
QUEST_COUNT = 3               # so viele Quests gleichzeitig (0 = keine neuen nach Abschluss)

# ---------------- Pins ----------------
SEND_SELECTED_PINS = True     # gespeicherte Kampf-Pins an die App zurueckschicken

# ---------------- Shop ----------------
SHOP_ENABLED = True           # False = der alte Shop aus offers.json
SHOP_REFRESH_HOURS = 24       # Angebote wechseln alle X Stunden
SHOP_SKINS_TOTAL = 6          # Skin-Plaetze insgesamt
SHOP_SKINS_TOP = 2            # davon fuer die meistgespielten Charaktere (Rest zufaellig)
SHOP_COIN_SLOTS = 3           # Muenz-Angebote
SHOP_PIN_SLOTS = 4            # Pins
SHOP_PIN_CATEGORY = "special"
SHOP_BLIMIT = True            # gekaufte Karten in der Sitzung sperren
SHOP_PROBE = False
DEALS_RAW_INDEX = False
COUNT_BLANK_ROWS = False      # bestaetigt: Zeilen ohne Namen zaehlen nicht
SKIN_CLASS_BASE = 5500000     # bestaetigt durch Command 535
EMOTE_CLASS_BASE = 4200000    # bestaetigt durch Command 536 (Pins)
SHOP_TIMER_TICKS = 1          # Anzeige "New Deals in" (Einheit noch nicht kalibriert)
SHOP_TICKS_PER_SECOND = 20

# ---------------- Elixir-Angebote des Servers ----------------
SHOP_ELIXIR_SLOTS = 0         # 0 = aus (die App zeigt dann nur ihre eigenen Karten)
SHOP_ELIXIR_CATEGORIES = ['i']
SHOP_ELIXIR_LEAGUE = 5
SHOP_ELIXIR_ITEM = 'pts'
SHOP_ELIXIR_TARGET_IDS = [6, 19, 52, 3]
SHOP_REFRESH_AFTER_ELIXIR = False
ELIXIR_COOLDOWN_HOURS = 12

# ---------------- Gratis-Geschenk ----------------
FREEBIE_ENABLED = True
FREEBIE_SKIN_CHANCE = 0.0333  # ca. ein Skin pro 30 Tage
FREEBIE_FORCE = None          # nur zum Testen
FREEBIE_TEST_REPEAT = False   # nur zum Testen

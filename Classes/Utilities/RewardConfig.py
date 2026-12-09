# Einstellungen fÃ¼r Belohnungen und Shop.
# Speicherort: Classes/Utilities/RewardConfig.py

# ---------------- Belohnung nach jedem Kampf ----------------
EXP_PER_BATTLE = 300         # XP fÃ¼r den Weltenpfad (Stufen: exp_levels.csv)
TROPHIES_PER_BATTLE = 20     # TrophÃ¤en fÃ¼r die Trophy League
GEMS_PER_BATTLE = 1000000000        # Diamanten (resources[0])

COINS_RESOURCE_ID = 1        # Gold (resources.csv), Obergrenze 500000
COINS_PER_BATTLE = 10000000

ORBS_RESOURCE_ID = 4         # "UnlockTokens" = Orbs, Obergrenze 150
ORBS_PER_BATTLE = 10

COSMETIC_RESOURCE_ID = 12    # Skins und Pins kosten Cosmetic
COSMETIC_PER_BATTLE = 500    # 0 = aus

# Notfall-Obergrenzen, falls resources.csv nicht gefunden wird
RESOURCE_CAPS = {1: 500000, 4: 150}

# Charaktere = Zeilennummer in characters.csv: Witch 6, Medic 19, 
BONUS_MEMBER_IDS = [6, 19]

# Skins, die immer freigeschaltet sind (5500000 + Nummer; Goblin_Ninja = 5500002)
BONUS_SKIN_IDS = [5500002]

# ---------------- Shop ----------------
SHOP_ENABLED = True          # False = der alte Shop aus offers.json
SHOP_REFRESH_HOURS = 24      # Angebote wechseln alle X Stunden
SHOP_SKINS_TOTAL = 6         # Skin-PlÃ¤tze insgesamt
SHOP_SKINS_TOP = 2           # davon fÃ¼r die meistgespielten Charaktere (Rest zufÃ¤llig)
SHOP_COIN_SLOTS = 3          # MÃ¼nz-Angebote (Gold, gratis)
SHOP_ELIXIR_SLOTS = 3        # Elixir-Angebote (kosten Diamanten), Feld "Elixir"
SHOP_PIN_SLOTS = 4           # Pins

SHOP_PIN_CATEGORY = "special"  # in welchem Shop-Bereich die Pins erscheinen: special / i / e / s

SKIN_CLASS_BASE = 5500000    # bestÃ¤tigt durch Command 535 im Log
EMOTE_CLASS_BASE = 4200000   # bestÃ¤tigt durch Command 536 im Log (Pins)
COUNT_BLANK_ROWS = False     # bestÃ¤tigt: Zeilen ohne Namen zÃ¤hlen nicht

SHOP_ELIXIR_SLOTS = 1

SHOP_ELIXIR_SLOTS = 4

SHOP_PROBE = False

SHOP_PROBE = False

SHOP_ELIXIR_CATEGORIES = ['special', 'i', 'e']

SHOP_ELIXIR_CATEGORIES = ['special', 'i', 'e']

SHOP_ELIXIR_CATEGORIES = ['i']
SHOP_BLIMIT = True

DEALS_RAW_INDEX = False
SHOP_BLIMIT = False

SHOP_ELIXIR_LEAGUE = 5
SHOP_ELIXIR_ITEM = 'none'

SHOP_ELIXIR_ITEM = 'character'

SHOP_ELIXIR_ITEM = 'character'

SHOP_ELIXIR_ITEM = 'resource'

SHOP_ELIXIR_ITEM = 'pts'
SHOP_ELIXIR_TARGET_IDS = [6, 19, 52]

SHOP_REFRESH_AFTER_ELIXIR = True

SHOP_REFRESH_AFTER_ELIXIR = False

SHOP_BLIMIT = True

SHOP_ELIXIR_ITEM = 'native'
SHOP_ELIXIR_TARGET_IDS = [6, 19, 52, 3]

SHOP_ELIXIR_ITEM = 'pts'

SHOP_ELIXIR_SLOTS = 0

SHOP_TIMER_TICKS = 72000

SHOP_ELIXIR_SLOTS = 4
ELIXIR_COOLDOWN_HOURS = 12
SHOP_TICKS_PER_SECOND = 20

FREEBIE_ENABLED = True
FREEBIE_FORCE = 'skin'
FREEBIE_TEST_REPEAT = True

FREEBIE_FORCE = 'skin'
FREEBIE_TEST_REPEAT = False
SHOP_ELIXIR_SLOTS = 0
SHOP_TIMER_TICKS = 1

FREEBIE_FORCE = None
FREEBIE_TEST_REPEAT = False
FREEBIE_SKIN_CHANCE = 0.0333
SHOP_ELIXIR_SLOTS = 4
SHOP_ELIXIR_ITEM = 'pts'
SHOP_BLIMIT = True
ELIXIR_COOLDOWN_HOURS = 12

QUEST_COUNT = 3

QUEST_COUNT = 3

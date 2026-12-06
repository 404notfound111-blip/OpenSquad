import copy, time


class PlayerInstance:
    """Spielerdaten. Alles liegt pro Instanz (vorher: Klassenattribute,
    dadurch teilten sich alle Spieler dieselben Listen)."""

    def __init__(self):
        # Main Player Stats
        self.accountID: list[int] = []
        self.accountToken: str | None = None
        self.sessionKey: str | None = None

        # Wird nicht gespeichert: True, sobald im aktuellen Kampf Eingaben ankamen
        self.inBattle: bool = False
        # Wird nicht gespeichert: der Shop, den die App zuletzt bekommen hat
        self.lastShop: dict = {}

        # Main Player Items
        self.name: str | None = None
        self.registrationState: int = -1
        self.expTokens: int = 0   # XP auf dem aktuellen Level (z.B. 3 von 500)
        self.expLevel: int = 2    # aktuelle Stufe im Weltenpfad
        self.trophies: int = 0
        self.resources: list[dict[str, int]] = [
            {"val": 10},
            {"id": 1, "val": 10000},
        ]
        self.members: list[dict[str, int]] = [
            {"id": 0},
            {"id": 2},
            {"id": 4},
        ]
        self.skins: list = []     # gekaufte Skins als globale IDs (5500000 + Index)
        self.pins: list = []      # freigeschaltete Pins als globale IDs (4200000 + Index)
        self.emotes: list[dict[str, int]] = [
            {"id": 0, "idx": 0},
            {"id": 1, "idx": 1},
            {"id": 2, "idx": 2},
            {"id": 2, "idx": 2},
        ]
        self.quests: list[dict[str, int]] = [{"id": 94, "progress": 4}]
        self.doneQuests: list[int] = []
        self.milestones: list[int] = []  # abgeholte Meilensteine im Weltenpfad
        self.trophyMilestones: list[int] = []  # abgeholte Belohnungen der Trophy League
        # Elixir-Karten im Shop: Sperre nach dem Kauf aller Karten
        self.elixirCycle: int = 0          # zählt hoch, wenn alle Karten gekauft wurden (neue Auswahl)
        self.elixirBought: list = []       # gekaufte Karten (Platz-Nr.) im aktuellen Durchgang
        self.elixirLockUntil: float = 0    # bis wann (Unix-Zeit) keine Elixir-Karten angeboten werden
        self.shopTimerTicks = None         # wird nicht gespeichert: Wert für "New Deals in"
        self.freebieDay: int = -1          # Tag (ab 08:00 UTC), an dem das Gratis-Geschenk zuletzt abgeholt wurde
        self.selectedPins: list = [None, None, None, None]   # Pins in den 4 Kampf-Plätzen (globale IDs)

    def toDict(self) -> dict:
        """Kompletter Spielstand, so wie er in die DB geschrieben wird."""
        return {
            "id": self.accountID,
            "token": self.accountToken,
            "name": self.name,
            "regState": self.registrationState,
            "expTokens": self.expTokens,
            "expLevel": self.expLevel,
            "trophies": self.trophies,
            "resources": self.resources,
            "members": self.members,
            "skins": self.skins,
            "pins": self.pins,
            "emotes": self.emotes,
            "quests": self.quests,
            "doneQuests": self.doneQuests,
            "milestones": self.milestones,
            "trophyMilestones": self.trophyMilestones,
            "elixirCycle": self.elixirCycle,
            "elixirBought": self.elixirBought,
            "elixirLockUntil": self.elixirLockUntil,
            "freebieDay": self.freebieDay,
            "selPins": self.selectedPins,
        }

    # Alter Name bleibt erhalten, damit bestehender Code weiter funktioniert
    def createDataEntry(self) -> dict:
        return self.toDict()

    def loadInstance(self, data: dict):
        self.accountID = data["id"]
        self.name = data.get("name", None)
        self.registrationState = data.get("regState", -1)
        self.expTokens = data.get("expTokens", 0)
        self.expLevel = data.get("expLevel", 2)
        self.trophies = data.get("trophies", 0)
        self.resources = copy.deepcopy(data.get("resources", self.resources))
        self.members = copy.deepcopy(data.get("members", self.members))
        self.skins = copy.deepcopy(data.get("skins", self.skins))
        self.pins = copy.deepcopy(data.get("pins", self.pins))
        self.emotes = copy.deepcopy(data.get("emotes", self.emotes))
        self.quests = copy.deepcopy(data.get("quests", self.quests))
        self.doneQuests = list(data.get("doneQuests", []))
        self.milestones = list(data.get("milestones", []))
        self.trophyMilestones = list(data.get("trophyMilestones", []))
        self.elixirCycle = int(data.get("elixirCycle", 0))
        self.elixirBought = list(data.get("elixirBought", []))
        self.elixirLockUntil = float(data.get("elixirLockUntil", 0))
        self.freebieDay = int(data.get("freebieDay", -1))
        sel = list(data.get("selPins", []))[:4]
        self.selectedPins = sel + [None] * (4 - len(sel))
        self.ensureBonusMembers()
        self.addExp(0)  # korrigiert zu große XP-Werte aus älteren Spielständen

    # ---- Ressourcen ----
    def addResource(self, resourceID: int, amount: int):
        """ID 0 = Diamanten (resources[0]), sonst die Resource mit dieser ID.
        Obergrenze: MaxCapacity aus resources.csv, sonst RewardConfig.RESOURCE_CAPS."""
        from Classes.Utilities import RewardConfig as R
        from Classes.Utilities import GameData
        if resourceID == 0:
            self.resources[0]["val"] = self.resources[0].get("val", 0) + amount
            return
        cap = GameData.resourceCap(resourceID)
        if cap is None:
            cap = R.RESOURCE_CAPS.get(resourceID)
        for res in self.resources[1:]:
            if res.get("id") == resourceID:
                value = res.get("val", 0) + amount
                res["val"] = min(value, cap) if cap is not None else value
                return
        value = amount if cap is None else min(amount, cap)
        self.resources.append({"id": resourceID, "val": value})

    def spendResource(self, resourceID: int, amount: int):
        """Zieht ab, geht nie unter 0."""
        if resourceID == 0:
            self.resources[0]["val"] = max(0, self.resources[0].get("val", 0) - amount)
            return
        for res in self.resources[1:]:
            if res.get("id") == resourceID:
                res["val"] = max(0, res.get("val", 0) - amount)
                return

    # ---- Weltenpfad ----
    def claimMilestone(self, milestoneID: int) -> bool:
        """Command 517: Weltenpfad (4700000 + Zeile) oder Trophy League (1600000 + Zeile) abholen.
        Merkt sich die ID und schreibt die Belohnung gut. False = schon abgeholt oder unbekannt."""
        from Classes.Utilities import GameData
        if 4700000 <= milestoneID < 4800000:
            claimed, reward = self.milestones, GameData.milestoneReward(milestoneID)
        elif 1600000 <= milestoneID < 1700000:
            claimed, reward = self.trophyMilestones, GameData.trophyMilestoneReward(milestoneID)
        else:
            print(f"[PlayerInstance::] Abholen von {milestoneID}: unbekannte Klasse, ignoriert")
            return False
        if milestoneID in claimed:
            return False
        if reward:
            if reward["resource"] and reward["amount"] > 0:
                rid = GameData.resourceIdByName(reward["resource"])
                if rid is not None:
                    self.addResource(rid, reward["amount"])
            if reward["character"]:
                cid = GameData.characterIdByName(reward["character"])
                if cid is not None and cid not in {m.get("id") for m in self.members}:
                    self.members.append({"id": cid})
        else:
            print(f"[PlayerInstance::] Keine Belohnung in den Spieldaten für {milestoneID}")
        claimed.append(milestoneID)
        return True

    def addExp(self, amount: int):
        """XP dazugeben; Stufen und XP pro Stufe stehen in exp_levels.csv."""
        from Classes.Utilities import GameData
        maxLevel = GameData.maxExpLevel()
        self.expTokens += amount
        while self.expLevel < maxLevel:
            need = GameData.expToNextLevel(self.expLevel)
            if need <= 0 or self.expTokens < need:
                break
            self.expTokens -= need
            self.expLevel += 1
        if self.expLevel >= maxLevel:
            self.expTokens = 0

    # ---- Commands aus der App ----
    def upgradeCharacter(self, characterID: int) -> bool:
        """Command 505: Charakter-Upgrade. Kosten werden NICHT abgezogen."""
        for member in self.members:
            if member.get("id") == characterID:
                member["lvl"] = member.get("lvl", 0) + 1
                return True
        return False

    def buySkin(self, skinGlobalID: int) -> bool:
        """Command 535: Skin gekauft. Der Preis (Cosmetic) wird abgezogen."""
        from Classes.Utilities import RewardConfig as R
        from Classes.Utilities import GameData
        if skinGlobalID in self.skins:
            return False
        price = GameData.skinPrice(skinGlobalID - R.SKIN_CLASS_BASE)
        self.spendResource(R.COSMETIC_RESOURCE_ID, price)
        self.skins.append(skinGlobalID)
        return True

    def buyOffer(self, offerIndex: int) -> bool:
        """Command 519: Angebot aus dem Shop gekauft (Nummer = "index" des Angebots im zuletzt gesendeten Shop)."""
        from Classes.Utilities import RewardConfig as R
        offer = None
        for offers in self.lastShop.values():
            for candidate in offers:
                if candidate.get("index") == offerIndex:
                    offer = candidate
        if offer is None:
            print(f"[PlayerInstance::] Kauf von Angebot {offerIndex}: nicht im zuletzt gesendeten Shop")
            return False
        kind, cost, costRes = offer.get("type"), offer.get("cost", 0), offer.get("resourceID", 0)
        if kind == "skin":
            skinID = offer["itemID"]
            if skinID in self.skins:
                return False
            self.spendResource(costRes, cost)
            self.skins.append(skinID)
        elif kind == "pin":
            if offer["itemID"] in self.pins:
                return False
            self.spendResource(costRes, cost)
            self.pins.append(offer["itemID"])
        elif kind == "freebie":
            day = offer.get("day")
            if day is None or (self.freebieDay == day and not getattr(R, "FREEBIE_TEST_REPEAT", False)):
                print(f"[PlayerInstance::] Gratis-Geschenk {offerIndex} heute schon abgeholt, ignoriert")
                return False
            what = offer.get("kind")
            if what == "gems":
                self.addResource(0, offer.get("amount", 0))
            elif what == "gold":
                self.addResource(R.COINS_RESOURCE_ID, offer.get("amount", 0))
            elif what == "pin":
                if offer["itemID"] not in self.pins:
                    self.pins.append(offer["itemID"])
            elif what == "skin":
                if offer["itemID"] not in self.skins:
                    self.skins.append(offer["itemID"])
            else:
                print(f"[PlayerInstance::] Gratis-Geschenk {offerIndex}: unbekannte Art {what}")
                return False
            self.freebieDay = day
            print(f"[PlayerInstance::] Gratis-Geschenk abgeholt: {what}")
        elif kind in ("coins", "elixir"):
            slot = offer.get("slot")
            if kind == "elixir" and slot is not None:
                if time.time() < self.elixirLockUntil or slot in self.elixirBought:
                    print(f"[PlayerInstance::] Elixir-Angebot {offerIndex} gesperrt oder schon gekauft, ignoriert")
                    return False
            if cost > 0:
                self.spendResource(costRes, cost)
            target = offer.get("character")
            if kind == "elixir" and target is not None:
                for member in self.members:                      # Elixir geht auf den Charakter des Angebots
                    if member.get("id") == target:
                        member["pts"] = member.get("pts", 0) + offer.get("rewardAmount", 0)
                        break
            elif offer.get("rewardResource") is not None:
                self.addResource(offer["rewardResource"], offer.get("rewardAmount", 0))
        else:
            print(f"[PlayerInstance::] Angebot {offerIndex} hat keinen bekannten Typ")
            return False
        if kind == "elixir" and offer.get("slot") is not None:
            self._elixirSlotBought(offer["slot"], offer.get("slotCount", 0))
        print(f"[PlayerInstance::] Angebot {offerIndex} gekauft ({kind})")
        return True

    def _elixirSlotBought(self, slot: int, slotCount: int):
        """Merkt sich die gekaufte Elixir-Karte. Sind alle gekauft, beginnt die Sperre (ELIXIR_COOLDOWN_HOURS)."""
        from Classes.Utilities import RewardConfig as R
        if slot not in self.elixirBought:
            self.elixirBought.append(slot)
        if slotCount > 0 and len(set(self.elixirBought)) >= slotCount:
            hours = getattr(R, "ELIXIR_COOLDOWN_HOURS", 12)
            self.elixirLockUntil = time.time() + hours * 3600
            self.elixirBought = []
            self.elixirCycle += 1
            print(f"[PlayerInstance::] Alle Elixir-Karten gekauft, Sperre {hours} h")

    def selectPin(self, pinGlobalID: int, slot: int) -> bool:
        """Command 507: Pin in einen der 4 Kampf-Plätze legen."""
        if not 0 <= slot < 4:
            print(f"[PlayerInstance::] Pin {pinGlobalID}: unbekannter Platz {slot}, ignoriert")
            return False
        if self.selectedPins[slot] == pinGlobalID:
            return False
        self.selectedPins[slot] = pinGlobalID
        return True

    def equipSkin(self, skinGlobalID: int) -> bool:
        """Command 521: Skin für den zugehörigen Charakter ausrüsten."""
        from Classes.Utilities import RewardConfig as R
        from Classes.Utilities import GameData
        skinIdx = skinGlobalID - R.SKIN_CLASS_BASE
        for idx, row in GameData.namedRows("skins.csv"):
            if idx == skinIdx:
                cid = GameData.characterIdByName(row.get("Character"))
                for member in self.members:
                    if member.get("id") == cid:
                        member["skin"] = skinIdx
                        return True
        return False

    def claimPin(self, pinGlobalID: int) -> bool:
        """Command 536: Pin freigeschaltet."""
        if pinGlobalID in self.pins:
            return False
        self.pins.append(pinGlobalID)
        return True

    def finishQuest(self, questID: int) -> bool:
        """Command 540: Quest abgeschlossen. Bucht die Belohnung aus quests.csv und
        lässt neue Quests nachrücken (RewardConfig.QUEST_COUNT, 0 = keine neuen)."""
        from Classes.Utilities import GameData
        number = GameData.questNumber(questID)   # Zeilennummer, egal ob 94 oder 6300094 ankommt
        if number in self.doneQuests:
            return False
        self.quests = [q for q in self.quests if q.get("id") != number]
        self.doneQuests.append(number)
        self._questReward(number)
        self._refillQuests()
        return True

    def _questReward(self, number: int):
        from Classes.Utilities import GameData
        try:
            reward = GameData.questReward(number)
            if not reward or reward["amount"] <= 0:
                print(f"[PlayerInstance::] Quest {number}: keine Belohnung in quests.csv")
                return
            kind, amount = reward["type"], reward["amount"]
            if kind == "AvatarExp":
                self.addExp(amount)
            elif kind in ("Gems", "Gem", "Diamonds"):
                self.addResource(0, amount)
            else:
                rid = GameData.resourceIdByName(kind)
                if rid is None:
                    print(f"[PlayerInstance::] Quest {number} ({reward['name']}): unbekannter Belohnungstyp '{kind}', nichts gebucht")
                    return
                self.addResource(rid, amount)
            print(f"[PlayerInstance::] Quest {number} ({reward['name']}): {amount} {kind} gebucht")
        except Exception as e:  # eine kaputte Quest darf den Server nicht stoppen
            print(f"[PlayerInstance::] Quest {number}: Belohnung fehlgeschlagen: {e}")

    def _refillQuests(self):
        """Füllt self.quests bis QUEST_COUNT mit neuen Quests (nach Gewicht, keine doppelte ExclusiveGroup)."""
        from Classes.Utilities import GameData, RewardConfig as R
        import random
        try:
            want = int(getattr(R, "QUEST_COUNT", 3))
            owned = {GameData.characterNameById(m.get("id")) for m in self.members}
            owned.discard(None)
            while len(self.quests) < want:
                active = {q.get("id") for q in self.quests}
                groups = set()
                for q in self.quests:
                    row = GameData.questRow(q.get("id"))
                    g = (row.get("ExclusiveGroup") or "").strip() if row else ""
                    if g:
                        groups.add(g)
                candidates = GameData.questCandidates(owned, active | set(self.doneQuests), groups)
                if not candidates:
                    print("[PlayerInstance::] Keine passende neue Quest gefunden")
                    break
                number = random.choices([c[0] for c in candidates], weights=[c[1] for c in candidates])[0]
                self.quests.append({"id": number, "progress": 0})
                print(f"[PlayerInstance::] Neue Quest {number}")
        except Exception as e:
            print(f"[PlayerInstance::] Neue Quests fehlgeschlagen: {e}")

    # ---- Belohnungen ----
    def ensureBonusMembers(self):
        from Classes.Utilities import RewardConfig as R
        have = {m.get("id") for m in self.members}
        for cid in R.BONUS_MEMBER_IDS:
            if cid not in have:
                self.members.append({"id": cid})
        # Skins, die immer freigeschaltet sein sollen (globale ID = 5500000 + Skin-Nr.)
        for skinID in getattr(R, "BONUS_SKIN_IDS", []):
            if skinID not in self.skins:
                self.skins.append(skinID)

    def applyBattleReward(self):
        from Classes.Utilities import RewardConfig as R
        self.addExp(getattr(R, "EXP_PER_BATTLE", 0))
        self.trophies += getattr(R, "TROPHIES_PER_BATTLE", 0)
        self.addResource(0, R.GEMS_PER_BATTLE)
        self.addResource(R.COINS_RESOURCE_ID, R.COINS_PER_BATTLE)
        if R.ORBS_RESOURCE_ID is not None:
            self.addResource(R.ORBS_RESOURCE_ID, R.ORBS_PER_BATTLE)
        if getattr(R, "COSMETIC_PER_BATTLE", 0) > 0:
            self.addResource(R.COSMETIC_RESOURCE_ID, R.COSMETIC_PER_BATTLE)

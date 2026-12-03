from Classes.Protocol.Commands.LogicCommand import LogicCommand


def _readVInt(data: bytes, i: int):
    first = data[i]; i += 1
    value = first & 0x3f
    sign = first & 0x40
    shift = 6
    more = first & 0x80
    while more:
        b = data[i]; i += 1
        value |= (b & 0x7f) << shift
        shift += 7
        more = b & 0x80
    return (~value if sign else value), i


def lastOfferIndex(payload: bytes) -> int:
    """Command 519 endet auf  02 67 01 <Angebots-Nr.>  (in allen bisherigen Mitschnitten so)."""
    pos = payload.rfind(b"\x02\x67\x01")
    if pos < 0 or pos + 3 >= len(payload):
        return -1
    return _readVInt(payload, pos + 3)[0]


def _encodeVInt(value: int) -> bytes:
    """Gleiche Kodierung wie _readVInt (für positive Zahlen)."""
    out = bytearray()
    first = value & 0x3f
    value >>= 6
    out.append(first | (0x80 if value else 0))
    while value:
        b = value & 0x7f
        value >>= 7
        out.append(b | (0x80 if value else 0))
    return bytes(out)


def pinSlot(payload: bytes, pinID: int) -> int:
    """Command 507 (Pin in Kampf-Platz legen) endet auf  02 <Pin-ID> 00  (Platz 0)  oder  02 <Pin-ID> 01 <Platz>  (Platz 1-3)."""
    enc = _encodeVInt(pinID)
    pos = payload.rfind(enc)
    if pos < 0:
        return -1
    tail = payload[pos + len(enc):]
    if tail in (b"", b"\x00"):
        return 0
    if len(tail) >= 2 and tail[0] == 1:
        return tail[1]
    return -1


class LogicSimpleCommand(LogicCommand):
    """Commands mit genau einem Zahlenwert:
       505 = Charakter-Upgrade (Charakter-Nr.)      517 = Weltenpfad/Trophy abholen (4700000/1600000 + Zeile)
       519 = Shop-Kauf (Angebots-Nr.)               521 = Skin ausrüsten (5500000 + Index)
       535 = Skin gekauft (5500000 + Index)         536 = Pin freigeschaltet (4200000 + Index)
       540 = Quest abgeschlossen (Quest-Nr.)
       507 = Pin in einen der 4 Kampf-Plätze gelegt (Pin-ID + Platz 0-3)"""

    def __init__(self, payload, commandID: int = 0):
        super().__init__(payload)
        self.commandID: int = commandID
        self.value: int = 0
        self.slot: int = -1

    def decode(self, byteStream):
        raw = super().decode(byteStream)
        if self.commandID == 519:
            self.value = lastOfferIndex(bytes(byteStream.payload))
            print(f"[Command 519] offer: {self.value}")
            return
        self.value = raw.reflectReflectablePointerBase("data", 0)
        raw.destruct()
        if self.commandID == 507:
            self.slot = pinSlot(bytes(byteStream.payload), self.value)
            print(f"[Command 507] pin: {self.value}, slot: {self.slot}")
            return
        print(f"[Command {self.commandID}] value: {self.value}")

    def execute(self, receiver):
        player = receiver["Player"]
        changed = False
        if self.commandID == 505:
            changed = player.upgradeCharacter(self.value)
        elif self.commandID == 517:
            changed = player.claimMilestone(self.value)
        elif self.commandID == 519:
            changed = player.buyOffer(self.value)
        elif self.commandID == 507:
            changed = player.selectPin(self.value, self.slot)
        elif self.commandID == 521:
            changed = player.equipSkin(self.value)
        elif self.commandID == 535:
            changed = player.buySkin(self.value)
        elif self.commandID == 536:
            changed = player.claimPin(self.value)
        elif self.commandID == 540:
            changed = player.finishQuest(self.value)
        if changed:
            receiver["ClientConnection"].db.savePlayer(player)

    def getCommandType(self):
        return self.commandID

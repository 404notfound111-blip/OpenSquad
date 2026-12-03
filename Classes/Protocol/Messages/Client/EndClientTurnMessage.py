from Classes.Logic.LogicCompressedString import LogicCompressedString
from Classes.Protocol.Commands.LogicCommand import LogicCommand
from Classes.Protocol.LogicCommandManager import LogicCommandManager
from Classes.Protocol.PiranhaMessage import PiranhaMessage
from Classes.Utilities.Debugger import Debugger

class EndClientTurnMessage(PiranhaMessage):
    def __init__(self, payload):
        super().__init__(payload)
        self.compressed: bytes = b""
        self.accountID: list = [0, 0]
        self.checksum: int = 0
        self.commandsCount: int = 0
        self.commands: list = []

    def decode(self, receiver):
        self.readCompressedString()
        self.accountID = self.readLongLong()
        self.checksum = self.readInt()

        self.commandsCount = self.readVInt()
        if self.commandsCount > 0: print(f'[EndClientTurnMessage::] RAW {bytes(self.payload).hex()}')
        if self.commandsCount > 512:
            Debugger.error("EndClientTurn::decode() command count is too high! (%d)".format(self.commandsCount))
            return

        for command in range(self.commandsCount):
            commandID = self.readVInt()
            if LogicCommandManager.isServerToClient(commandID): continue

            self.commands.append({"id": commandID})

            if commandID in (505, 507, 517, 519, 521, 535, 536, 540):
                from Classes.Protocol.Commands.Client.LogicSimpleCommands import LogicSimpleCommand
                commandInstance = LogicSimpleCommand(self.payload, commandID)
                print(f'[EndClientTurnMessage::] Created command with type: {commandID}, LogicSimpleCommand')
                commandInstance.decode(self)
                self.commands[-1]['instance'] = commandInstance
                continue

            if LogicCommandManager.commandExists(commandID):
                commandInstance = LogicCommandManager.createCommand(commandID)
                if commandInstance is not None:
                    print(f"[EndClientTurnMessage::] Created command with type: {commandID}, {LogicCommandManager.getCommandName(commandID)}")
                    commandInstance.decode(self)
                    self.commands[command]["instance"] = commandInstance
                else:
                    print(
                        f"[EndClientTurnMessage::] Skipped unimplemented command with type: {commandID}, {LogicCommandManager.getCommandName(commandID)}")
            else:
                LogicCommand(self.payload).decode(self)
                commandsLeft = self.commandsCount - (command + 1)
                print(
                    f"[EndClientTurnMessage::] Skipped unimplemented command with type: {commandID} {''.join(f'(next {commandsLeft} command(s) might have trouble being decoded)' if commandsLeft != 0 else '')}")

    def execute(self, receiver):
        refreshHome = False
        for command in self.commands:
            if "instance" not in command: continue

            if self._isElixirPurchase(receiver["Player"], command["instance"]):
                refreshHome = True
            command["instance"].execute(receiver)
        receiver["ClientConnection"].db.savePlayer(receiver["Player"])

        # Test: nach einem Elixir-Kauf das Home-Paket erneut senden, damit die App die neuen pts sofort zeigt.
        # Schalter: SHOP_REFRESH_AFTER_ELIXIR in RewardConfig.py (Standard: aus).
        if refreshHome:
            from Classes.Utilities import RewardConfig as R
            if getattr(R, "SHOP_REFRESH_AFTER_ELIXIR", False):
                try:
                    from Classes.Protocol.Messages.Server.OwnHomeDataMessage import OwnHomeDataMessage
                    receiver["ClientConnection"].messaging.send(receiver, OwnHomeDataMessage())
                    print("[EndClientTurnMessage::] Home-Paket nach Elixir-Kauf erneut gesendet")
                except Exception:
                    import traceback
                    traceback.print_exc()

    @staticmethod
    def _isElixirPurchase(player, instance) -> bool:
        """True, wenn der Command ein Kauf (519) eines Elixir-Angebots aus dem zuletzt gesendeten Shop ist."""
        if getattr(instance, "commandID", None) != 519:
            return False
        for offers in getattr(player, "lastShop", {}).values():
            for offer in offers:
                if offer.get("index") == getattr(instance, "value", None):
                    return offer.get("type") == "elixir"
        return False


    def getMessageType(self):
        return 16543
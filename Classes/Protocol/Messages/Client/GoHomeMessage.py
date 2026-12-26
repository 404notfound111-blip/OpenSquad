from Classes.Protocol.PiranhaMessage import PiranhaMessage
from Classes.Protocol.Messages.Server.OwnHomeDataMessage import OwnHomeDataMessage

class GoHomeMessage(PiranhaMessage):
    def __init__(self, payload):
        super().__init__(payload)

    def decode(self, receiver: dict):
        print(f"value1: {self.readInt()}")
        print(f"value2: {self.readInt()}")
        print(f"bool: {self.readBoolean()}")

    def execute(self, receiver):
        player = receiver["Player"]
        if player.inBattle:
            player.inBattle = False
            player.applyBattleReward()
            receiver["ClientConnection"].db.savePlayer(player)
            print("[GoHomeMessage::] Battle reward granted and saved")

        # GoHome kommt nach jedem Match, auch wenn player.inBattle nicht gesetzt war.
        # Deshalb hier immer vormerken: die App darf einmal neu geladen werden (siehe LogicTutorialStepsPassedCommand).
        receiver["ClientConnection"].reloadAfterTutorial = True
        print("[GoHomeMessage::] Neuladen vorgemerkt")

        keep = OwnHomeDataMessage()
        receiver["ClientConnection"].messaging.send(receiver, keep)

    def getMessageType(self):
        return 13493

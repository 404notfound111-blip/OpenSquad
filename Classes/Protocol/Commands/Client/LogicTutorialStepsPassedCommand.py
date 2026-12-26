from Classes.Protocol.Commands.LogicCommand import LogicCommand

class LogicTutorialStepsPassedCommand(LogicCommand):
    def __init__(self, payload):
        super().__init__(payload)
        self.tutorialStep: int = 0

    def decode(self, byteStream):
        raw = super().decode(byteStream)
        self.tutorialStep = raw.reflectReflectablePointerBase("data", 0)
        print(f"passed tutorial step: {self.tutorialStep}")
        raw.destruct()

    def execute(self, receiver):
        # Matchmaking-Umgehung: Hat die App Tutorial-Schritt 5000013 im Speicher, sucht sie beim
        # naechsten "Spielen" mit Nachricht 13490, die der Server nicht beantworten kann.
        # Ein erneutes Senden der Home-Daten laedt die App neu (wie ein Neustart).
        # Abschalten: RELOAD_AFTER_MATCH = False in RewardConfig.py
        from Classes.Utilities import RewardConfig as R
        if self.tutorialStep != 5000013 or not getattr(R, "RELOAD_AFTER_MATCH", True):
            return
        connection = receiver["ClientConnection"]
        if not getattr(connection, "reloadAfterTutorial", False):
            return  # nur einmal pro Match, damit keine Endlosschleife entsteht
        connection.reloadAfterTutorial = False
        from Classes.Protocol.Messages.Server.OwnHomeDataMessage import OwnHomeDataMessage
        print("[TutorialSteps::] Schritt 5000013: lade die App neu")
        connection.messaging.send(receiver, OwnHomeDataMessage())

    def getCommandType(self):
        return 520
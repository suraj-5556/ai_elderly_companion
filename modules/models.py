from datetime import datetime


class Caregiver:
    def __init__(self, caregiver_id: str, name: str):
        self.caregiverId = caregiver_id
        self.name = name
        self.alerts: list[dict] = []

    def receiveAlert(self, alert: dict) -> None:
        self.alerts.append(alert)


class EmergencyManager:
    KEYWORDS = ("fall", "fell", "help", "emergency", "pain", "dizzy", "गिर", "मदद", "दर्द")

    def __init__(self):
        self.alertLog: list[dict] = []

    def detectEmergency(self, text: str) -> bool:
        low = text.lower()
        return any(word in low for word in self.KEYWORDS)

    def generateAlert(self, alert_type: str, message: str = "") -> dict:
        alert = {
            "id": len(self.alertLog) + 1,
            "type": alert_type,
            "message": message,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }
        self.alertLog.append(alert)
        return alert

    def notifyCaregiver(self, caregiver: Caregiver, alert: dict) -> None:
        caregiver.receiveAlert(alert)

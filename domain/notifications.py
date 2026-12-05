class NotificationService:
    def __init__(self, gateway):
        self.gateway = gateway

    def send(self, state, recipient, message, path):
        self.gateway.send(state, recipient, message, path)

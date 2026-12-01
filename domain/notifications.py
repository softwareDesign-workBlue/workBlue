"""Part C · Notification service boundary."""


class NotificationService:
    def __init__(self, gateway):
        self.gateway = gateway

    def send(self, state, recipient, message, path):
        """TODO C · Send a project event through the notification gateway."""
        raise NotImplementedError

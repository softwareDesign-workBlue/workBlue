"""Part C · In-app notification gateway boundary."""


class MockNotificationGateway:
    def send(self, state, recipient, message, path):
        """TODO C · Record a notification for this recipient."""
        raise NotImplementedError

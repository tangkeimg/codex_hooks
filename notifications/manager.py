from notifications.base import Notification, NotificationProvider


class NotificationManager:
    def __init__(self, providers: list[NotificationProvider]) -> None:
        self.providers = providers

    def send(self, notification: Notification) -> None:
        for provider in self.enabled_providers:
            provider.send(notification)

    @property
    def enabled_providers(self) -> list[NotificationProvider]:
        return [provider for provider in self.providers if provider.is_enabled()]

from config import Settings
from notifications.dingtalk import DingTalkProvider
from notifications.manager import NotificationManager


def build_notification_manager(settings: Settings) -> NotificationManager:
    return NotificationManager(
        providers=[
            DingTalkProvider(
                webhook=settings.dingtalk_webhook,
                secret=settings.dingtalk_secret,
            )
        ]
    )

from typing import Any

from config import Settings
from handlers.base import HookHandler, HookResult
from handlers.task_completion import TaskCompletionNotificationHook
from notifications.registry import build_notification_manager
from state import TaskTimerStore


class HookDispatcher:
    def __init__(self, handlers: list[HookHandler]) -> None:
        self.handlers = handlers

    def dispatch(self, data: dict[str, Any]) -> HookResult:
        event_name = data.get("hook_event_name", "")
        for handler in self.handlers:
            if handler.can_handle(event_name):
                return handler.handle(data)

        return HookResult()


def build_hook_dispatcher(settings: Settings) -> HookDispatcher:
    notifier = build_notification_manager(settings)
    timer_store = TaskTimerStore(path=settings.state_file)
    return HookDispatcher(
        handlers=[
            TaskCompletionNotificationHook(
                min_notify_seconds=settings.min_notify_seconds,
                notifier=notifier,
                timer_store=timer_store,
            )
        ]
    )

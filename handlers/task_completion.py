import sys
from typing import Any

from handlers.base import HookResult
from notifications.base import Notification
from notifications.manager import NotificationManager
from state import TaskTimerStore


class TaskCompletionNotificationHook:
    START_EVENT = "UserPromptSubmit"
    COMPLETE_EVENTS = {"Stop"}

    def __init__(
        self,
        min_notify_seconds: float,
        notifier: NotificationManager,
        timer_store: TaskTimerStore,
    ) -> None:
        self.min_notify_seconds = min_notify_seconds
        self.notifier = notifier
        self.timer_store = timer_store

    def can_handle(self, event_name: str) -> bool:
        return event_name == self.START_EVENT or event_name in self.COMPLETE_EVENTS

    def handle(self, data: dict[str, Any]) -> HookResult:
        event_name = data.get("hook_event_name", "")

        if event_name == self.START_EVENT:
            self.timer_store.record_start(data)
            return HookResult()

        elapsed_seconds = self.timer_store.pop_elapsed_seconds(data)
        if elapsed_seconds is None or elapsed_seconds <= self.min_notify_seconds:
            return HookResult()

        try:
            self.notifier.send(build_completion_notification(data, elapsed_seconds))
        except Exception as exc:
            # Hook notifications must never block the Codex workflow.
            print(f"send notification failed: {exc}", file=sys.stderr)

        return HookResult()


def build_completion_notification(
    data: dict[str, Any],
    elapsed_seconds: float,
) -> Notification:
    last_msg = (data.get("last_assistant_message") or "").strip()
    if len(last_msg) > 1000:
        last_msg = last_msg[:1000] + "..."

    event_name = data.get("hook_event_name", "")
    cwd = data.get("cwd", "")
    model = data.get("model", "")
    session_id = data.get("session_id", "")
    turn_id = data.get("turn_id", "")

    text = (
        "Codex 任务已完成\n"
        f"事件: {event_name}\n"
        f"耗时: {elapsed_seconds:.1f} 秒\n"
        f"模型: {model}\n"
        f"目录: {cwd}\n"
        f"session_id: {session_id}\n"
        f"turn_id: {turn_id}\n"
        f"最后回复: {last_msg or '(空)'}"
    )
    return Notification(title="Codex 任务已完成", text=text)

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Notification:
    title: str
    text: str


class NotificationProvider(Protocol):
    name: str

    def is_enabled(self) -> bool:
        ...

    def send(self, notification: Notification) -> None:
        ...

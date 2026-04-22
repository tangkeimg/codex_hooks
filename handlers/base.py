from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class HookResult:
    exit_code: int = 0
    continue_: bool = True

    def to_stdout(self) -> dict[str, bool]:
        return {"continue": self.continue_}


class HookHandler(Protocol):
    def can_handle(self, event_name: str) -> bool:
        ...

    def handle(self, data: dict[str, Any]) -> HookResult:
        ...

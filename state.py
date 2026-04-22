import json
import time
from pathlib import Path
from typing import Any


class TaskTimerStore:
    def __init__(self, path: Path, ttl_seconds: float = 24 * 60 * 60) -> None:
        self.path = path
        self.ttl_seconds = ttl_seconds

    def record_start(self, data: dict[str, Any]) -> None:
        state = self._load()
        started_at = time.time()
        for task_key in build_task_keys(data):
            state[task_key] = started_at

        cutoff = time.time() - self.ttl_seconds
        state = {
            task_key: started_at
            for task_key, started_at in state.items()
            if isinstance(started_at, (int, float)) and started_at >= cutoff
        }
        self._save(state)

    def pop_elapsed_seconds(self, data: dict[str, Any]) -> float | None:
        state = self._load()
        task_keys = build_task_keys(data)
        started_at = None
        for task_key in task_keys:
            if task_key in state:
                started_at = state[task_key]
                break

        for task_key in task_keys:
            state.pop(task_key, None)
        self._save(state)

        if not isinstance(started_at, (int, float)):
            return None

        return time.time() - started_at

    def _load(self) -> dict[str, Any]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save(self, state: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(state), encoding="utf-8")


def build_task_keys(data: dict[str, Any]) -> list[str]:
    session_id = data.get("session_id") or ""
    turn_id = data.get("turn_id") or ""
    cwd = data.get("cwd") or ""

    keys = [
        f"{session_id}:turn:{turn_id}" if session_id and turn_id else "",
        f"{session_id}:cwd:{cwd}" if session_id and cwd else "",
        f"session:{session_id}" if session_id else "",
        f"cwd:{cwd}" if cwd else "",
    ]
    return [key for index, key in enumerate(keys) if key and key not in keys[:index]]

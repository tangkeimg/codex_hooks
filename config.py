import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
ENV_FILE = ROOT_DIR / ".env"
DEFAULT_RUNTIME_DIR = ROOT_DIR / ".runtime"
DEFAULT_STATE_FILE = DEFAULT_RUNTIME_DIR / "notify_state.json"
DEFAULT_MIN_NOTIFY_SECONDS = 15.0


def load_env_file(path: Path = ENV_FILE) -> None:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value


def env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default

    try:
        return float(raw)
    except ValueError:
        return default


def env_path(name: str, default: Path) -> Path:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default

    return Path(raw)


@dataclass(frozen=True)
class Settings:
    state_file: Path
    min_notify_seconds: float
    dingtalk_webhook: str
    dingtalk_secret: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            state_file=env_path("CODEX_HOOK_STATE_FILE", DEFAULT_STATE_FILE),
            min_notify_seconds=env_float(
                "CODEX_HOOK_MIN_NOTIFY_SECONDS",
                DEFAULT_MIN_NOTIFY_SECONDS,
            ),
            dingtalk_webhook=os.getenv("DINGTALK_WEBHOOK", ""),
            dingtalk_secret=os.getenv("DINGTALK_SECRET", ""),
        )

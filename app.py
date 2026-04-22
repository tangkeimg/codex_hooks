import json
import sys

from config import Settings, load_env_file
from handlers.registry import build_hook_dispatcher


def run() -> int:
    load_env_file()
    settings = Settings.from_env()
    dispatcher = build_hook_dispatcher(settings)

    raw = sys.stdin.read().strip()
    data = json.loads(raw) if raw else {}
    result = dispatcher.dispatch(data)

    sys.stdout.write(json.dumps(result.to_stdout(), ensure_ascii=False))
    return result.exit_code

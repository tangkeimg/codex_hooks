#!/usr/bin/env python3
import base64
import hashlib
import hmac
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ENV_FILE = ROOT_DIR / ".env"
STATE_FILE = ROOT_DIR / "notify_state.json"


MIN_NOTIFY_SECONDS = 15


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


load_env_file()

# 必填：钉钉机器人 webhook
DINGTALK_WEBHOOK = os.getenv("DINGTALK_WEBHOOK", "")

# 选填：如果你的机器人开启了“加签”，就填这个 secret；没开就留空
DINGTALK_SECRET = os.getenv("DINGTALK_SECRET", "")


def build_task_keys(data: dict) -> list[str]:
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


def load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state), encoding="utf-8")


def record_task_start(data: dict) -> None:
    state = load_state()
    started_at = time.time()
    for task_key in build_task_keys(data):
        state[task_key] = started_at

    cutoff = time.time() - 24 * 60 * 60
    state = {
        task_key: started_at
        for task_key, started_at in state.items()
        if isinstance(started_at, (int, float)) and started_at >= cutoff
    }
    save_state(state)


def pop_elapsed_seconds(data: dict) -> float | None:
    state = load_state()
    task_keys = build_task_keys(data)
    started_at = None
    for task_key in task_keys:
        if task_key in state:
            started_at = state[task_key]
            break

    for task_key in task_keys:
        state.pop(task_key, None)
    save_state(state)

    if not isinstance(started_at, (int, float)):
        return None

    return time.time() - started_at


def build_signed_url(webhook: str, secret: str) -> str:
    if not secret:
        return webhook

    timestamp = str(round(time.time() * 1000))
    string_to_sign = f"{timestamp}\n{secret}"
    hmac_code = hmac.new(
        secret.encode("utf-8"),
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()
    sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
    sep = "&" if "?" in webhook else "?"
    return f"{webhook}{sep}timestamp={timestamp}&sign={sign}"


def send_dingtalk(text: str) -> None:
    if not DINGTALK_WEBHOOK:
        print("DINGTALK_WEBHOOK is empty", file=sys.stderr)
        return

    url = build_signed_url(DINGTALK_WEBHOOK, DINGTALK_SECRET)

    payload = {
        "msgtype": "text",
        "text": {
            "content": text
        }
    }

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=10) as resp:
        _ = resp.read()


def main() -> int:
    raw = sys.stdin.read().strip()
    data = json.loads(raw) if raw else {}

    hook_event_name = data.get("hook_event_name", "")

    if hook_event_name == "UserPromptSubmit":
        record_task_start(data)
        sys.stdout.write(json.dumps({"continue": True}))
        return 0

    elapsed_seconds = pop_elapsed_seconds(data)
    if elapsed_seconds is None or elapsed_seconds <= MIN_NOTIFY_SECONDS:
        sys.stdout.write(json.dumps({"continue": True}))
        return 0

    cwd = data.get("cwd", "")
    model = data.get("model", "")
    session_id = data.get("session_id", "")
    turn_id = data.get("turn_id", "")
    last_msg = (data.get("last_assistant_message") or "").strip()

    # 防止太长
    if len(last_msg) > 1000:
        last_msg = last_msg[:1000] + "..."

    text = (
        "Codex 任务已完成\n"
        f"事件: {hook_event_name}\n"
        f"耗时: {elapsed_seconds:.1f} 秒\n"
        f"模型: {model}\n"
        f"目录: {cwd}\n"
        f"session_id: {session_id}\n"
        f"turn_id: {turn_id}\n"
        f"最后回复: {last_msg or '(空)'}"
    )

    try:
        send_dingtalk(text)
    except Exception as e:
        # 不影响 Codex 主流程
        print(f"send dingtalk failed: {e}", file=sys.stderr)

    # Stop hook 成功退出时 stdout 必须是 JSON
    sys.stdout.write(json.dumps({"continue": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Codex Hooks

A small, extensible hook runner for Codex.

The current hook records when a user prompt starts and sends a notification when the
Codex task finishes, as long as the task ran longer than the configured threshold.
DingTalk is supported today, and the notification layer is designed so other
providers, such as email or Slack, can be added later.

## Codex Configuration

Enable Codex hooks in your Codex config:

```toml
[features]
codex_hooks = true
```

Then register this hook command for `UserPromptSubmit` and `Stop`.

Example Codex hooks config:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "uv run ~/.codex/hooks/main.py"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "uv run ~/.codex/hooks/main.py"
          }
        ]
      }
    ]
  }
}
```

Adjust the command path if you place this project somewhere other than
`~/.codex/hooks`.

## Environment

Copy `.env.example` to `.env` and fill in the values you need.

```env
DINGTALK_WEBHOOK=
DINGTALK_SECRET=
CODEX_HOOK_MIN_NOTIFY_SECONDS=15
CODEX_HOOK_STATE_FILE=
```

- `DINGTALK_WEBHOOK`: DingTalk robot webhook URL.
- `DINGTALK_SECRET`: optional DingTalk signing secret.
- `CODEX_HOOK_MIN_NOTIFY_SECONDS`: skip notifications for shorter tasks.
- `CODEX_HOOK_STATE_FILE`: optional custom state file path.

Runtime state defaults to `.runtime/notify_state.json`, which is ignored by git.

## Project Structure

```text
main.py                 # Thin command entrypoint for Codex stdin/stdout
app.py                  # Application wiring
config.py               # Environment and default settings
state.py                # Task timing state store
handlers/               # Hook dispatching and event handlers
notifications/          # Notification abstractions and providers
```

## Extending

To add another hook, implement a new handler in `handlers/` and register it in
`handlers/registry.py`.

To add another notification channel, implement `NotificationProvider` in
`notifications/` and register it in `notifications/registry.py`.

import base64
import hashlib
import hmac
import json
import time
import urllib.parse
import urllib.request

from notifications.base import Notification


class DingTalkProvider:
    name = "dingtalk"

    def __init__(self, webhook: str, secret: str = "") -> None:
        self.webhook = webhook
        self.secret = secret

    def is_enabled(self) -> bool:
        return bool(self.webhook)

    def send(self, notification: Notification) -> None:
        url = build_signed_url(self.webhook, self.secret)
        payload = {
            "msgtype": "text",
            "text": {
                "content": notification.text,
            },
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

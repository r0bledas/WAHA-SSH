"""WAHA-SSH: Standalone zero-AI Tunnel SSH over WhatsApp (via WAHA).

Owner-only remote shell bridge over WhatsApp self-chat. Supports local execution,
SSH hops (LAN / Tailscale / custom user@host), stateful cwd, /host switching,
/grab file downloads, mobile keyboard sanitization, and TUI hang protection.
"""
import os
import json
import urllib.request
from flask import Flask, request, jsonify
import ssh_backend

app = Flask(__name__)

WAHA_URL = os.environ.get("WAHA_URL", "http://localhost:3001").rstrip("/")
WAHA_API_KEY = os.environ.get("WAHA_API_KEY", "")
WAHA_SESSION = os.environ.get("WAHA_SESSION", "default")
OWNER_CHAT_ID = os.environ.get("OWNER_CHAT_ID", "")
PORT = int(os.environ.get("WAHA_SSH_PORT", "5060"))


def _load_dotenv(path=".env"):
    if not os.path.isfile(path):
        return
    for line in open(path, "r", encoding="utf-8"):
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def send_whatsapp_message(chat_id, text):
    payload = json.dumps({
        "session": WAHA_SESSION,
        "chatId": chat_id,
        "text": text,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{WAHA_URL}/api/sendText",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Api-Key": WAHA_API_KEY,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status
    except Exception as exc:
        print(f"[WAHA-SSH] sendText error: {exc}", flush=True)
        return 0


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "running", "service": "WAHA-SSH", "port": PORT})


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    payload = data.get("payload") or {}
    chat_id = payload.get("from") or ""
    body = (payload.get("body") or "").strip()
    if not body or not chat_id:
        return jsonify({"ok": True})
    if OWNER_CHAT_ID and chat_id != OWNER_CHAT_ID:
        return jsonify({"ok": True, "ignored": "unauthorized"})
    if body.startswith("💻 ") or body.startswith("⚠️ ") or body.startswith("🖥️ "):
        return jsonify({"ok": True, "ignored": "self_echo"})

    low = body.lower()
    if low in ("/help", "/start"):
        send_whatsapp_message(
            chat_id,
            "WAHA-SSH Commands:\n"
            "- Send any shell command directly to run on the active host\n"
            "- /host <target> : switch host (e.g. local, user@ip)\n"
            "- /status : show active host and working directory\n"
            "- /stop : stop any running command",
        )
        return jsonify({"ok": True})

    if low == "/status":
        st = ssh_backend.get_status(chat_id) if hasattr(ssh_backend, "get_status") else "Active"
        send_whatsapp_message(chat_id, f"🖥️ WAHA-SSH Status:\n{st}")
        return jsonify({"ok": True})

    if low.startswith("/host"):
        arg = body[5:].strip()
        if hasattr(ssh_backend, "set_host"):
            msg = ssh_backend.set_host(chat_id, arg)
            send_whatsapp_message(chat_id, f"🖥️ {msg}")
        return jsonify({"ok": True})

    cmd = body[4:].strip() if low.startswith("/ssh ") else body
    if hasattr(ssh_backend, "run_ssh_command"):
        res = ssh_backend.run_ssh_command(chat_id, cmd)
        out = res.get("output") if isinstance(res, dict) else str(res)
        send_whatsapp_message(chat_id, f"💻 {out or '(no output)'}")
    return jsonify({"ok": True})


if __name__ == "__main__":
    _load_dotenv()
    WAHA_URL = os.environ.get("WAHA_URL", WAHA_URL).rstrip("/")
    WAHA_API_KEY = os.environ.get("WAHA_API_KEY", WAHA_API_KEY)
    OWNER_CHAT_ID = os.environ.get("OWNER_CHAT_ID", OWNER_CHAT_ID)
    print(f"[WAHA-SSH] Listening on port {PORT} (WAHA={WAHA_URL})", flush=True)
    app.run(host="0.0.0.0", port=PORT, threaded=True)

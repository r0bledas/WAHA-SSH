# WAHA-SSH

Lightweight, zero-AI **Tunnel SSH over WhatsApp** (powered by WAHA). Run remote shell commands on your home PC or SSH hops over LAN/Tailscale straight from your WhatsApp self-chat—even on zero-rated mobile data.

> Note: Full Tunnel SSH also remains built directly into [WAHA-AGY-Bridge](https://github.com/r0bledas/WAHA-AGY-Bridge) and [WaHarness](https://github.com/r0bledas/WaHarness). This repo offers the stripped-down standalone SSH bridge for users who only want remote shell access without any AI agent stack.

---

## Features
- **Owner-only lock**: Only accepts commands from your configured `OWNER_CHAT_ID`.
- **Stateful working directory**: `cd` persists across commands.
- **Multi-host switching**: Switch between local host and remote SSH targets (`/host <target>`).
- **Mobile keyboard sanitizer & TUI hang blocker**: Cleans smart quotes/dashes and prevents interactive TUI commands from hanging your session.

## Quick Start
1. Copy `.env.example` to `.env` and fill in `WAHA_URL`, `WAHA_API_KEY`, and `OWNER_CHAT_ID`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the bridge:
   ```bash
   python waha_ssh_bridge.py
   ```
4. Point your WAHA webhook to `http://<host>:5060/webhook`.

---

## Ecosystem & You May Also Be Interested In

- **[AGY-Portable](https://github.com/r0bledas/AGY-Portable)** — Portable multi-OS AGY CLI runtime & multi-account vault manager (`RUNME.exe` / `RUNME.command` / `RUNME.sh`).
- **[WAHA-AGY-Bridge](https://github.com/r0bledas/WAHA-AGY-Bridge)** — Built on top of AGY-Portable; 24/7 WhatsApp AI bridge with warm worker pool, live 2-bucket quota auto-rotation, Tunnel SSH, and zero-rate Web Engine.
- **[WaHarness](https://github.com/r0bledas/WaHarness)** — Built on top of WAHA-AGY-Bridge; native macOS SwiftUI app + OpenCode-style terminal TUI client over zero-rated WhatsApp.
- **[WAHA-SSH](https://github.com/r0bledas/WAHA-SSH)** *(this repo)* — Standalone, zero-AI Tunnel SSH over WhatsApp.

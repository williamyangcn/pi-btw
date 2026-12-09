# pi-btw (GUI + TUI Edition)

> 💡 **Ask quick side questions in Pi Agent without interrupting your main workflow — now with full Desktop GUI modal window support & Terminal TUI overlay.**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Pi Extension](https://img.shields.io/badge/pi-extension-brightgreen.svg)](https://github.com/earendil-works/pi)

English | [简体中文](README_zh.md)

---

## Standalone side-question skill

[SKILL.md](SKILL.md) also works as an instruction-only skill. It answers a quick, read-only question using the context available in that chat. In a local Pi checkout, run `pi --skill ./SKILL.md`, then invoke `/skill:pi-btw-side-questions`.

The standalone skill does not install the extension, open an overlay, or copy context from a different session. On Agensi, use it in a normal chat without any Pi setup. For the native `/btw` overlay or compatible desktop dialog, [install the Pi extension separately](#-installation). See [Pi usage and keyboard shortcuts](references/native-pi/README.md) for the two native modes.

The marketplace ZIP is separate from the native Pi package. To build it from a committed revision, run `python3 tools/package_agensi.py /path/to/pi-btw-agensi.zip`. It includes `SKILL.md` at the root plus attribution and non-executable native source for reference only.

---

## 📌 Attribution & Origin

This project is an open-source enhancement and fork adapted from the original [pi-btw by Lance (`@lanlance/pi-btw`)](https://github.com/L2ncE/pi-btw). 

- **Original Project**: [https://github.com/L2ncE/pi-btw](https://github.com/L2ncE/pi-btw)
- **Author of Original `pi-btw`**: [Lance (L2ncE)](https://github.com/L2ncE)
- **GUI Adaptation & Enhancement**: [William Yang (`williamyangcn`)](https://github.com/williamyangcn)

All credit for the core concept, initial TUI overlay component design, and sub-session isolation architecture belongs to Lance. This repository extends the extension with first-class desktop GUI / Web UI support.

---

## 🌟 What is `/btw`?

Inspired by Claude Code's `/btw` command, `pi-btw` allows you to ask a side question while your main agent continues working:

- **Isolated Sub-session**: Runs an independent, in-memory read-only agent (equipped with `read`, `grep`, `find`, `ls`).
- **No Context Pollution**: Nothing is written into the main conversation history.
- **Shared Background**: Uses the main conversation as background context so it understands what you are currently building.
- **Dual Mode**: Seamlessly works inside both the **Terminal TUI** and the **Desktop GUI App (Pi Agent / pi-web)**.

---

## 🔍 Why Was the Original TUI-Only?

In the upstream `pi-btw (v0.1.1)` implementation:
1. **Hardcoded Mode Check**: The command handler contained an explicit check `if (ctx.mode !== "tui")` that aborted with `/btw requires interactive TUI mode`.
2. **Terminal-Bound Rendering**: The overlay used `ctx.ui.custom()` implementing `@earendil-works/pi-tui` components (direct ANSI character grid painting, raw keyboard event loops, and manual box-drawing borders), which only function inside an active terminal emulator.
3. **GUI App Incompatibility**: When running inside the desktop app (Pi Agent / `@agegr/pi-web`), Pi executes in RPC mode (`ctx.mode === 'rpc'`), where terminal TUI custom overlays are unavailable.

---

## 🛠️ The Transformation Process (How We Made It Support GUI)

### 1. Understanding Pi's Multi-Mode Architecture
Pi extensions execute across different modes:
| Mode | `ctx.mode` | `ctx.hasUI` | UI Capabilities |
|---|---|---|---|
| **Interactive TUI** | `"tui"` | `true` | Full ANSI custom component grid (`ctx.ui.custom()`) |
| **Desktop App / Web (RPC)** | `"rpc"` | `true` | Dialog requests (`select`, `confirm`, `input`, `editor`), Notifications (`notify`), Status bar |
| **Headless / Print** | `"print"` / `"json"` | `false` | Non-interactive event streams |

### 2. Investigating Pi Agent's Desktop GUI Subsystem
By inspecting the desktop server (`@agegr/pi-web`) and React client bundle, we verified that the desktop web frontend natively supports the `editor` dialog request:
- When the backend emits an `editor` UI request, the web frontend opens an overlay modal dialog with a title header and a scrollable `textarea`.
- It handles native keyboard shortcuts: `Escape` to cancel / close, and `Cmd+Enter` / `Ctrl+Enter` to submit.

### 3. Dual-Runtime Architecture Design
We refactored `extensions/btw.ts` into a clean dual-path engine:

```
                  /btw <question>
                         │
        ┌────────────────┴────────────────┐
        ▼                                 ▼
   [TUI Mode]                        [GUI / RPC Mode]
`ctx.mode === 'tui'`              `ctx.mode !== 'tui' && ctx.hasUI`
        │                                 │
  ensureOverlay()                   askGui()
        │                                 │
  BtwOverlayComponent               session.prompt(question)
  (ANSI Terminal Grid)                    │
                                    showGuiAnswer()
                                          │
                                    ctx.ui.editor(...)
                                    (Native GUI Modal Window)
```

### 4. Key Code Implementation Details
1. **Removed the TUI-Only Gatekeeper**: Replaced the error check with runtime environment branching.
2. **Implemented `askGui(ctx, question)`**:
   - Reuses `ensureBtwSession(ctx)` to spawn the read-only in-memory sub-session.
   - Dispatches a quick non-blocking notification (`ctx.ui.notify("btw: asking…", "info")`) so the user immediately knows the side-agent is thinking.
   - Awaits the sub-session response asynchronously.
3. **Implemented `showGuiAnswer(ctx, selection)`**:
   - Formats the question, answer, and error diagnostics into clean Markdown.
   - Calls `await ctx.ui.editor("btw · side question", content)` to trigger the desktop modal dialog.
   - Falls back gracefully to `ctx.ui.notify` if dialog interaction fails.

---

## 📦 Installation

Install directly into Pi via Git:

```bash
pi install git:github.com/williamyangcn/pi-btw
```

Or add it to your `~/.pi/agent/settings.json`:

```json
{
  "packages": [
    "https://github.com/williamyangcn/pi-btw"
  ]
}
```

> ⚠️ **Important**: After installing or updating, completely **Quit and restart Pi Agent App** (or your Pi TUI terminal) for the new extension to load.

---

## 🚀 Usage

### In Desktop GUI (Pi Agent)
Type in the chat input box:
```
/btw What was the stock price of Apple yesterday?
```
1. You will see a brief notification: `btw: asking…`
2. Once the sub-session finishes, a **modal dialog window** pops up displaying the formatted response.
3. Press `Escape` or click outside to dismiss, or copy the markdown text directly.

### In Terminal TUI
```
/btw How does the auth flow work in this repo?
```
- A floating top-center overlay opens.
- Supports keyboard navigation:
  - `Enter`: Ask another follow-up question
  - `c` / `C`: Copy answer to clipboard
  - `←` / `→`: Browse question history
  - `↑` / `↓`: Scroll answer content
  - `Alt+/`: Toggle focus between overlay and main editor
  - `Esc`: Close overlay (or abort active question)

---

## 📄 License

Apache-2.0 © 2026 William Yang & Lance.
See [LICENSE](LICENSE) for details.

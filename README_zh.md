# pi-btw（GUI 弹窗 + TUI 浮层 双模增强版）

> 💡 **在不打断主任务对话的前提下向 Pi 快速发起侧边提问 —— 现已完美支持桌面 GUI 模态弹窗 与 终端 TUI 浮层。**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Pi Extension](https://img.shields.io/badge/pi-extension-brightgreen.svg)](https://github.com/earendil-works/pi)

[English](README.md) | 简体中文

---

## 独立侧问 Skill

[SKILL.md](SKILL.md) 也能作为独立的指令 Skill 使用。它根据当前对话可用的上下文回答简短问题，只读，不改代码。在本地 Pi 中可运行 `pi --skill ./SKILL.md`，再输入 `/skill:pi-btw-side-questions`。

独立 Skill 不安装扩展、不打开浮窗，也不会自动读取另一个会话。在 Agensi 可直接在普通对话中侧问，无需安装 Pi。如需原生 `/btw` 终端浮层或兼容客户端的桌面弹窗，请按下文单独安装 Pi 扩展；[原生用法](references/native-pi/README.md)列有终端快捷键。

市场版 ZIP 与原生 Pi 扩展分开。从已提交版本打包可运行 `python3 tools/package_agensi.py /path/to/pi-btw-agensi.zip`。ZIP 根目录是 `SKILL.md`，同时附许可证、署名和只供审阅的原生代码文本，不会加载原生扩展。

---

## 📌 项目出处与致谢

本项目是基于 [Lance (`@lanlance/pi-btw`)](https://github.com/L2ncE/pi-btw) 的开源项目 `pi-btw` 进行的二次改造与增强版本。

- **原项目仓库**：[https://github.com/L2ncE/pi-btw](https://github.com/L2ncE/pi-btw)
- **原作者**：[Lance (L2ncE)](https://github.com/L2ncE)
- **GUI 弹窗适配与改造**：[William Yang (`williamyangcn`)](https://github.com/williamyangcn)

核心概念设计、TUI 浮层组件实现、子会话上下文隔离等基础架构均归功于原作者 Lance。本仓库在此基础上完成了对桌面 GUI（Pi Agent App / Web 端）的原生弹窗支持与多运行模式适配。

---

## 🌟 什么是 `/btw`？

灵感源自 Claude Code 的 `/btw` 命令。当你正在让主 Agent 执行一项复杂任务时，如果你突然想问一个临时问题，你可以使用 `/btw`：

- **完全隔离的只读子代理**：在内存中派生独立的子会话，仅授予只读工具（`read`, `grep`, `find`, `ls`），绝不篡改你的代码。
- **不污染主上下文**：问答完全在侧边进行，不向主对话历史追加任何内容，不浪费主会话的 Token。
- **共享上下文背景**：自动携带当前会话的上下文，知道你正在做什么项目。
- **双模自动适配**：同时支持 **终端 TUI（浮动遮罩层）** 与 **桌面 GUI 窗口（模态对话弹窗）**。

---

## 🔍 原版为什么在 GUI 下无法使用？

在官方原版 `pi-btw (v0.1.1)` 中：
1. **硬编码模式拦截**：命令入口处直接判断 `if (ctx.mode !== "tui")`，非 TUI 模式直接报错 `/btw requires interactive TUI mode` 并退出。
2. **纯终端渲染依赖**：浮层完全依赖 `@earendil-works/pi-tui` 的 `ctx.ui.custom()` API 进行 ANSI 字符网格绘制和键盘事件捕获。
3. **桌面端环境差异**：Pi Agent 桌面 App（`@agegr/pi-web`）以后台 RPC 模式（`ctx.mode === 'rpc'`）运行会话，终端专属的自定义字符画浮层在 Web/GUI 环境下无法直接渲染。

---

## 🛠️ 改造过程全揭秘（如何让它支持 GUI 弹框）

### 1. 深入分析 Pi 的运行模式规范
查阅 Pi 内核的扩展机制：
| 模式 | `ctx.mode` | `ctx.hasUI` | 可用 UI 能力 |
|---|---|---|---|
| **终端交互 (TUI)** | `"tui"` | `true` | ANSI 自定义组件网格（`ctx.ui.custom()`） |
| **桌面版/Web (RPC)** | `"rpc"` | `true` | 对话框交互（`select`, `confirm`, `input`, `editor`）、状态栏、Toast 通知（`notify`） |
| **批处理/打印** | `"print"` / `"json"` | `false` | 无交互事件流 |

### 2. 探查桌面端前端源码的弹窗机制
通过逆向分析 Pi Agent 桌面版（`@agegr/pi-web`）的前端 React 打包产物，发现前端完整实现了 `editor` 请求协议：
- 当后端发出 `editor` UI 请求时，前端会呼出一个绝对定位的**模态弹窗对话框**（含标题栏与多行文本框）。
- 支持 `Escape` 快捷键关闭 / 取消，支持 `Cmd+Enter` / `Ctrl+Enter` 确认。

### 3. 双轨运行时架构设计
我们将 `extensions/btw.ts` 重构成支持自动降级与双轨调度的架构：

```
                  /btw <你的问题>
                         │
        ┌────────────────┴────────────────┐
        ▼                                 ▼
   [终端 TUI 模式]                   [桌面 GUI / RPC 模式]
`ctx.mode === 'tui'`              `ctx.mode !== 'tui' && ctx.hasUI`
        │                                 │
  ensureOverlay()                   askGui()
        │                                 │
  BtwOverlayComponent               session.prompt(question)
  (ANSI 终端字符浮层)                      │
                                    showGuiAnswer()
                                          │
                                    ctx.ui.editor(...)
                                    (桌面原生模态弹窗)
```

### 4. 关键改造代码
1. **移除模式拦截门禁**：解除 `if (ctx.mode !== "tui")` 限制，转为环境自适应分支。
2. **编写 `askGui(ctx, question)`**：
   - 复用 `ensureBtwSession(ctx)` 派生轻量级只读子会话。
   - 触发即时 Toast 提示 `btw: asking…`，给予用户即时反馈。
   - 异步等待大语言模型生成回答并完成思考。
3. **编写 `showGuiAnswer(ctx, selection)`**：
   - 将问题、回答以及可能的错误信息整理为规范的 Markdown 格式。
   - 调用 `await ctx.ui.editor("btw · side question", content)` 触发桌面端原生模态弹窗。
   - 若弹窗因环境异常无法调起，自动降级为 Toast 通知展示。

---

## 📦 安装方法

直接通过 Git 安装到你的 Pi 环境：

```bash
pi install git:github.com/williamyangcn/pi-btw
```

或者在你的 `~/.pi/agent/settings.json` 中配置：

```json
{
  "packages": [
    "https://github.com/williamyangcn/pi-btw"
  ]
}
```

> ⚠️ **重要提示**：安装或更新扩展后，必须**完全退出并重启 Pi Agent App**（或终端中的 Pi 会话），新扩展代码才会加载生效。

---

## 🚀 使用指南

### 在桌面 GUI（Pi Agent App）中使用
在对话输入框中直接输入：
```
/btw 刚才那个函数的返回值类型是什么？
```
1. 右上角会弹出提示：`btw: asking…`，主 Agent 的工作完全不受影响。
2. 子 Agent 回答完成后，**会自动弹出居中的模态对话窗口**，完整展示 Markdown 格式的详细解答。
3. 按 `Escape` 键或点击外部即可关闭弹窗，随时可以选中文本进行复制。

### 在终端 TUI 中使用
```
/btw 解释一下这个项目的认证流程
```
- 在终端顶部居中弹出浮动 Overlay 遮罩层。
- 支持丰富的快捷键交互：
  - `Enter`：继续输入下一个追问
  - `c` / `C`：一键复制回答到系统剪贴板
  - `←` / `→`：翻阅历史侧边问答
  - `↑` / `↓`：滚动长文本回答
  - `Alt+/`：在浮层与主编辑器之间快速切换焦点
  - `Esc`：关闭浮层（或中止正在生成的回答）

---

## 📄 开源许可

Apache-2.0 © 2026 William Yang & Lance.
详见 [LICENSE](LICENSE) 文件。

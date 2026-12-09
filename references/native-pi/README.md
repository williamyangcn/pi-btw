# Optional native Pi extension

[William Yang's pi-btw project on GitHub](https://github.com/williamyangcn/pi-btw) is the source of the separately installed Pi extension. The standalone Skill in this ZIP works without it. Agensi does not distribute the native extension.

If you want the native experience, follow the [repository's installation instructions](https://github.com/williamyangcn/pi-btw#-installation), install into Pi yourself, and restart your Pi client. The Skill does not perform installation.

- **Interactive Pi terminal:** Enter `/btw <question>` to open the overlay and ask; `/btw` by itself opens the overlay without asking. While the overlay is open, `Alt+/` or `Ctrl+Alt+W` toggles focus between it and the main editor if the terminal passes the shortcut through. `Esc` cancels the active side question or closes the idle overlay. With an empty overlay input, `C` copies the answer and the arrows navigate side history or scroll. A model must be configured to obtain an answer.
- **Compatible Pi desktop clients:** Enter `/btw <question>` in a client that supports Pi's RPC editor dialog, such as the compatible pi-web setup described in the repository. The answer appears in that dialog. Ordinary chat apps and headless Pi are not native popup hosts.
- **Native side session:** The extension uses the main conversation as background and keeps its side exchange in memory rather than appending it to the main conversation. Available project tools are read, grep, find, and ls. It uses the configured model to answer, so the separate extension is not an offline or local-only privacy guarantee.

For marketplace review, the ZIP includes an unchanged copy of the primary extension source as plain text, `btw.ts.txt`, alongside this note. It is not a package entry point, is not needed by the Skill, and is not intended to be installed from the ZIP. In GitHub, the original source is [extensions/btw.ts](https://github.com/williamyangcn/pi-btw/blob/main/extensions/btw.ts).

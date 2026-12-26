# Third-Party Open-Source Notices

Amazon Seller Agent builds upon and bundles the following open-source projects
and runtimes. We gratefully acknowledge their authors and maintainers.

| Component | License | Role in Amazon Seller Agent |
|---|---|---|
| **Python 3.13** (`python.org` embeddable / `python-build-standalone`) | PSF License 2.0 | Embedded local backend runtime (`warehouse`, analytics, SP-API/Ads sync, MCP server) |
| **SQLite** | Public Domain | Local 4-database WAL warehouse (`warehouse.sqlite3`, `analytics.sqlite3`, `internal_accounting.sqlite3`, `agent_state.sqlite3`) |
| **Tauri v2** (`tauri`, `tauri-plugin-updater`, `tauri-plugin-autostart`, `tauri-plugin-single-instance`) | MIT / Apache-2.0 | Native Windows & macOS desktop shell, system tray, and Ed25519 updater |
| **React 19** & **React DOM** | MIT | Desktop user interface |
| **Vite** | MIT | Frontend bundler |
| **Rust Ecosystem Crates** (`serde`, `serde_json`, `url`, `getrandom`, `windows`) | MIT / Apache-2.0 | Native OS integration (Windows Job Objects, WinRT Windows Hello, IPC) |
| **Microsoft Edge WebView2** (Windows) / **WebKit WKWebView** (macOS) | OS-Provided Runtime | Native system webview rendering |

All cryptographic verification for the signed Amazon Seller FYI feed uses pure
Python RFC 8032 Ed25519 with zero external Python runtime dependencies.

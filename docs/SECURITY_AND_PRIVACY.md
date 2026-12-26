# Security, Privacy & Release Integrity

Amazon Seller Agent is built from the ground up as a **100% local-first desktop application** for commercial Amazon sellers.

---

## 1. Local-First Privacy & Complete Outbound Network Map

Your sales, fees, inventory, advertising metrics, supplier lead times, COGS, and compliance documents stay strictly on your own disk. **Zero analytics, zero telemetry, and zero third-party SaaS cloud servers** ever receive your store data.

Every outbound HTTPS request the desktop application can make is listed below:

| Destination | Purpose | When Triggered |
|---|---|---|
| `https://api.amazon.com/auth/o2/token` (and regional LWA EU/FE hosts) | Exchange your encrypted LWA refresh token for short-lived Amazon access tokens | Only during active sync, store verification, or user-approved Ads execution |
| `https://sellingpartnerapi-na.amazon.com`, `-eu.amazon.com`, `-fe.amazon.com` (and Amazon report S3 pre-signed URLs) | Download Seller Central SP-API reports, Data Kiosk queries, Inventory, Finances, and Brand Analytics | Only when syncing your connected store |
| `https://advertising-api.amazon.com`, `-eu.amazon.com`, `-fe.amazon.com` | Download Amazon Ads reports & apply/revert explicitly human-approved PPC proposals | Only when Ads are connected and syncing or you click **Approve & Apply Live** / **Revert** |
| Your configured BYOK LLM API (`api.openai.com`, `generativelanguage.googleapis.com`, `api.anthropic.com`, or local `127.0.0.1` Ollama/LM Studio) | Run AI Analyst chat turns & discover models | Only when you actively send a chat message or refresh models |
| `https://github.com/tre1d/amazon-seller-agent/releases/latest/download/*` & `https://raw.githubusercontent.com/tre1d/amazon-seller-agent/main/feeds/seller_fyi.json` | Check for Ed25519-signed app updates & Ed25519-signed Amazon Seller FYI policy feed | Background update check & FYI feed refresh (unmetered static CDN; zero store data sent) |

### Strict Zero Buyer PII Policy
Amazon Restricted Data Token (RDT) and buyer-PII endpoints (customer names, street addresses, phone numbers, buyer emails) are explicitly excluded from automated harvesting and verified by automated CI tests.

---

## 2. OS-Backed Credential Vault & Biometric Session Lock

- **Windows Credential Encryption:** All Amazon LWA credentials, AI provider API keys, and Local MCP Bearer tokens are encrypted via **Windows DPAPI (`CryptProtectData`)** scoped to your current Windows user profile — never stored in plaintext or inside `warehouse.sqlite3`.
- **macOS Credential Encryption:** Uses a 256-bit master key stored in your **macOS Login Keychain** (`/usr/bin/security`) paired with authenticated **HMAC-SHA256-CTR Encrypt-then-MAC** encryption per secret record.
- **Native Windows Hello & macOS Touch ID / Password Session Lock (`HTTP 423 Locked`):**
  - When locked manually (**Settings → Storage → Lock Session Now**) or automatically via the configurable inactivity timer, the Python backend actively blocks data and mutation API routes with **`HTTP 423 Locked`**.
  - Unlocking requires native OS verification (**WinRT `UserConsentVerifier` / Windows Hello** on Windows; **`LocalAuthentication` Touch ID / OS Password** on macOS) inside the Rust desktop shell, which holds a private per-boot **`X-Amz-Lock-Token`** never exposed to WebView JavaScript.
- **1-Click Disconnect & Local Purge:** Cleanly revokes/erases local credentials, vault files, SQLite databases (`-wal`/`-shm`/`-journal`), and compliance uploads on request.

---

## 3. Guarded Live Amazon Ads Execution

Amazon Seller Agent **never** modifies live Amazon Advertising campaigns autonomously:
1. **6-Gate Deterministic Guardrail Kernel:** Validates every bid edit, budget change, pause, keyword graduation, and negative exact term against your confirmed **Target ACoS %**, **Max CPC Ceiling**, **Max Daily Budget Ceiling**, **Single-Step Bid Cap (`+15% / -35%`)**, **Statistical Binomial Click Floor**, **Word-Boundary Protected Brand Terms**, **FBA+AWD Stock Cover (`>= 14d`)**, and **Marketplace-Local Promo Window Blackouts**.
2. **Atomic Execution Lock & Timeout Safety (`EXECUTION_UNCERTAIN`):** Clicking **Approve & Apply Live** acquires an atomic SQLite `EXECUTING` lock so double-clicks cannot double-fire. If a network timeout occurs mid-request after bytes leave the socket, the proposal transitions to **`EXECUTION_UNCERTAIN`** (blocking blind retries until you confirm live state in Seller Central) rather than silently re-sending.
3. **72-Hour Expiry, Ads v3 207 Partial-Error Rejection & Read-Back Verification:** Proposals older than 72 hours cannot execute; HTTP `207` partial errors are rejected cleanly; live state is read back after every `PUT` and `Revert`.
4. **Full Decision-Lineage Audit Log:** Records every pre-change snapshot, live API response, revert, Calculated Metrics rebuild, guardrail/COGS/OpEx edit, and MCP tool invocation.

---

## 4. Loopback, Sandbox & Process-Lifecycle Hardening

- **Loopback-Only HTTP Server (`127.0.0.1`):** Enforces strict `Host` header allowlist against DNS rebinding, strict `Content-Security-Policy` (`default-src 'self'`), and per-boot 256-bit `X-Amz-Csrf-Token` + same-origin checks on all `POST` mutations.
- **SQLite C-Authorizer Read-Only Sandbox:** AI Analyst and MCP SQL tools run inside a native C-level SQLite authorizer blocking writes, `ATTACH`, `PRAGMA`, and extensions.
- **CSV Formula Neutralization:** Exported CSVs sanitize leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters to prevent Excel formula injection.
- **Zero Orphan Processes:** On Windows, the Rust shell binds the embedded Python backend to a Win32 **Kill-on-Close Job Object** and performs a graceful WAL-checkpoint shutdown on exit.
- **Hardened Feed & XML Parsing:** `seller_fyi.json` enforces RFC 8032 Ed25519 with small-order torsion rejection, canonical base64 checks, strict official HTTPS host/path allowlists (blocking backslashes, userinfo `@`, non-443 ports, and dot-segment traversal), and XML `<!DOCTYPE`/`<!ENTITY` rejection.

---

## 5. Cryptographic Verification & Honest SmartScreen / Gatekeeper Note

### Two Isolated Ed25519 Keypairs
1. **Tauri v2 Desktop Updater Key (minisign Ed25519 — Key ID `A664F0F430167A29`):**
   ```text
   dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEE2NjRGMEY0MzAxNjdBMjkKUldRcGVoWXc5UEJrcHVZWGpITjlWS0pkYlllRlBSdVpEZ09Nek9qY3pHOE11Q05MaHJkblJpKzAK
   ```
   The built-in Tauri updater verifies this signature before installing any update and refuses tampered or unsigned payloads. Automated CI in this repository also downloads `latest.json` and verifies the live binary signature on every release.
2. **Signed Amazon Seller FYI Feed Key (`feeds/seller_fyi.json`, raw 32-byte RFC 8032 Ed25519):**
   ```text
   PjpFIQmXKcx7CAkjHXhed5CV7YsJ3n20z2IFZ10vBBY=
   ```
   Kept strictly isolated from the binary updater key so daily feed automation can never sign application installers.

### Note on Windows SmartScreen & macOS Gatekeeper
Tauri Ed25519 signing guarantees authentic, untampered updates from this repository, while **Windows SmartScreen** and **macOS Gatekeeper** check paid commercial OS certificates (Authenticode EV / Apple Developer ID). Because Amazon Seller Agent is currently distributed as free independent software without a paid Authenticode/Apple Developer ID certificate:
- **Windows:** Click **More info → Run anyway** only after verifying the installer came directly from `https://github.com/tre1d/amazon-seller-agent/releases` and checking its SHA-256 hash against the Public CI release audit run.
- **macOS:** Control-click the app → **Open** (or allow in **System Settings → Privacy & Security**) after verifying the download came directly from official GitHub Releases.

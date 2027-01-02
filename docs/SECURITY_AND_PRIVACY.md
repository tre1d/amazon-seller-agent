# Security, Privacy & Release Integrity

Amazon Seller Agent is built from the ground up as a **100% local-first desktop application** for commercial Amazon sellers.

---

## 1. Local-First Privacy & Complete Outbound Network Map

Your sales, fees, inventory, advertising metrics, supplier lead times, COGS, emails, and compliance documents stay strictly on your own disk. **Zero analytics, zero telemetry, and zero third-party SaaS cloud servers** ever receive your store data.

Every outbound HTTPS/TLS connection the desktop application can make is listed below:

| Destination | Purpose | When Triggered |
|---|---|---|
| `https://api.amazon.com/auth/o2/token` (and regional LWA EU/FE hosts) | Exchange your encrypted LWA refresh token for short-lived Amazon access tokens | Only during active sync, store verification, or user-approved Ads execution |
| `https://sellingpartnerapi-na.amazon.com`, `-eu.amazon.com`, `-fe.amazon.com` (and Amazon report S3 pre-signed URLs) | Download Seller Central SP-API reports, Data Kiosk queries, Inventory, Finances, and Brand Analytics | Only when syncing your connected store |
| `https://advertising-api.amazon.com`, `-eu.amazon.com`, `-fe.amazon.com` | Download Amazon Ads reports, run Zero-AWS AMC templates, and apply/revert explicitly human-approved PPC proposals | Only when Ads are connected and syncing or you click **Approve & Apply Live** / **Revert** |
| Your configured BYOK LLM API (`api.openai.com`, `generativelanguage.googleapis.com`, `api.anthropic.com`, or local `127.0.0.1` Ollama/LM Studio) | Run AI Assistant chat turns & discover models | Only when you actively send a chat message or refresh models |
| Your configured read-only Inbox mail server (IMAPS TLS `:993` or Microsoft Graph / Gmail OAuth2 PKCE) | Fetch Amazon-sender notices read-only (`BODY.PEEK[]` / `Mail.Read`) | Only if you explicitly connect an Inbox and click Sync (or scheduled refresh) |
| `https://github.com/tre1d/amazon-seller-agent/releases/latest/download/*` & `https://raw.githubusercontent.com/tre1d/amazon-seller-agent/main/feeds/{seller_fyi,seller_central_flows}.json` | Check for Ed25519-signed app updates, **Amazon News** policy feed, & zero-reinstall **Seller Central UI Flows** overlay | Background update check & feed refresh (unmetered static CDN; zero store data sent) |

### Strict Zero Buyer PII & August 2026 DPP Compliance
- Amazon Restricted Data Token (RDT) and buyer-PII endpoints (customer names, street addresses, phone numbers, buyer emails) are explicitly excluded from automated harvesting and verified by automated CI tests.
- **Settings → Security & Privacy** surfaces your OS full-disk encryption posture (**Windows BitLocker** / **macOS FileVault**), supports choosing **Keep All History Locally** or automated **18-Month SP-API DPP** pruning (auto-swept daily & at boot when enabled, auto-enabled for multi-seller Appstore OAuth), and retains structured **Activity Log** records for 12–60 months (inspectable and exportable as CSV in **Activity Log**).

---

## 2. OS-Backed Credential Vault & Fail-Closed Session Lock

- **Windows Credential Encryption:** All Amazon LWA credentials, AI provider API keys, Inbox tokens, and Local MCP Bearer tokens are encrypted via **Windows DPAPI (`CryptProtectData`)** scoped to your current Windows user profile — never stored in plaintext or inside `warehouse.sqlite3`.
- **macOS Credential Encryption:** Uses a 256-bit master key stored in your **macOS Login Keychain** (`/usr/bin/security`) paired with authenticated **HMAC-SHA256-CTR Encrypt-then-MAC** encryption per secret record.
- **Fail-Closed OS Biometric + Local Passphrase Session Lock (`HTTP 423 Locked`):**
  - Configure in **Settings → Security & Privacy** (inactivity auto-lock or **Lock Session Now**).
  - While locked, the local HTTP backend refuses store data and mutation routes with **`HTTP 423 Locked`**, and **both HTTP and Stdio Local MCP** fail closed via `.session.lock` enforcement.
  - Unlocking requires native OS verification (**WinRT `UserConsentVerifier` / Windows Hello** on Windows; **`LocalAuthentication` Touch ID / OS Password** on macOS) inside the Rust desktop shell (which holds a private per-boot **`X-Amz-Lock-Token`** never exposed to WebView JavaScript) **or** your optional **Local Unlock Passphrase / PIN** (salted `scrypt` digest in OS vault with a 10-attempt, 30-minute lockout).
  - Self-lockout guard prevents locking inside the desktop shell when neither OS biometrics nor a local passphrase is configured.
- **1-Click Disconnect & Local Purge:** Cleanly erases local credentials, vault files, all 5 SQLite databases (`-wal`/`-shm`/`-journal`), and compliance uploads on request.
- **OS-Vault-Encrypted Rolling Daily & Pre-Upgrade Local Backups:** Daily crash-safe SQLite backups (`backups/backup-YYYY-MM-DD.enc`, retaining 7) and automatic **Pre-Upgrade** backups (`backups/pre-upgrade-v<from>-to-v<to>-*.enc`, retaining 3 independently) are encrypted with vectorized authenticated HMAC-SHA256-CTR Encrypt-then-MAC (`AMZKC1`) using a dedicated 256-bit key stored inside your OS vault (Windows DPAPI / macOS Keychain), fail closed with zero plaintext fallback, and are verified via MAC + SHA-256 + `PRAGMA quick_check` before restore or startup auto-recovery.

---

## 3. Isolated Seller Inbox Quarantine & Prompt-Injection Defense

- All synced or dropped Amazon emails live in an isolated database (`email_quarantine.sqlite3`) that is **never attachable or queryable** by the built-in AI Assistant SQL sandbox or external MCP SQL tools (and `compliance_notices` is likewise blocked from AI SQL).
- Every incoming email is authenticated deterministically via **SPF, DKIM, and DMARC** checks; unauthenticated or spoofed messages are quarantined (`SPOOF_RISK` / `UNAUTHENTICATED`), their links are disabled, and only `VERIFIED_AMAZON` emails surface allowlisted official Seller Central links (which open in your logged-in desktop browser and are **never** auto-fetched with session cookies).
- Raw email bodies automatically purge after 365 days while keeping structured reconciled facts and locally archived compliance PDFs intact.

---

## 4. Guarded Live Amazon Ads Execution

Amazon Seller Agent **never** modifies live Amazon Advertising campaigns autonomously:
1. **Deterministic Safety Limits Kernel (`Settings → Safety Limits`):** Validates every bid edit, budget change, pause, keyword graduation, and negative exact/ASIN exclusion against your confirmed **Target ACoS %**, **Max CPC Bid**, **Max Daily Budget**, **Single-Step Bid Cap (`+15% / -35%`)**, **Minimum Zero-Order Click Floor**, **Protected Exact Terms**, **Own-Catalog ASIN Shield**, **Destination Campaign Delivery Gate**, optional **AUTO Bid Lock**, **FBA+AWD Stock Cover (`>= 14d`)**, and **Marketplace-Local Promo Calendar Blackouts**.
2. **Atomic Execution Lock & Timeout Recovery (`EXECUTION_UNCERTAIN`):** Clicking **Approve & Apply Live** acquires an atomic SQLite `EXECUTING` lock so double-clicks cannot double-fire. If a network timeout occurs mid-request after bytes leave the socket, the proposal transitions to **`EXECUTION_UNCERTAIN`** (blocking blind retries until you check Seller Central and reconcile via **Applied Live / Not Applied / Dismiss** inside **Actions**).
3. **72-Hour Expiry, Ads v3 207 Partial-Error Rejection & Numeric Read-Back Verification:** Proposals older than 72 hours (or with malformed timestamps) fail closed; HTTP `207` partial errors are rejected cleanly; live state and exact target bids/budgets are read back after every `PUT` and `Revert`.
4. **Full Decision-Lineage Activity Log (`Activity Log`):** Records every pre-change snapshot, live API response, revert, reconciliation, Derived Metrics rebuild, Safety Limits/COGS/OpEx/Golden Copy edit, and MCP tool invocation.

---

## 5. Loopback, Sandbox & Process-Lifecycle Hardening

- **Loopback-Only HTTP Server (`127.0.0.1`):** Enforces strict `Host` header allowlist against DNS rebinding, strict `Content-Security-Policy` (`default-src 'self'`), and per-boot 256-bit `X-Amz-Csrf-Token` + same-origin checks on all `POST` mutations.
- **SQLite C-Authorizer Read-Only Sandbox:** AI Assistant and MCP SQL tools run inside a native C-level SQLite authorizer blocking writes, `ATTACH`, `PRAGMA`, extensions, and blocked table metadata leaks in `sqlite_master` / `PRAGMA table_list`.
- **CSV Formula Neutralization:** Exported CSVs sanitize leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters to prevent Excel formula injection.
- **Zero Orphan Processes:** On Windows, the Rust shell binds the embedded Python backend to a Win32 **Kill-on-Close Job Object** and performs a graceful WAL-checkpoint shutdown across all 5 SQLite databases on exit.
- **Presigned Redirect SSRF & Bounded Decompression:** Every Amazon report and AMC presigned download validates HTTPS hosts against strict official Amazon S3 / `amc-downloads.amazon.com` allowlists on both initial requests and HTTP `30x` redirects (blocking redirects to private/loopback/metadata IPs), enforces bounded streaming gzip decompression against decompression bombs, and hard-bans payment-initiation endpoints.
- **Hardened Feed & XML Parsing:** `seller_fyi.json` enforces RFC 8032 Ed25519 with small-order torsion rejection, canonical base64 checks, strict official HTTPS host/path allowlists (blocking backslashes, userinfo `@`, non-443 ports, and dot-segment traversal), and XML `<!DOCTYPE`/`<!ENTITY` rejection.

---

## 6. Cryptographic Verification & Honest SmartScreen / Gatekeeper Note

### Two Isolated Ed25519 Keypairs
1. **Tauri v2 Desktop Updater Key (minisign Ed25519 — Key ID `A664F0F430167A29`):**
   ```text
   dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEE2NjRGMEY0MzAxNjdBMjkKUldRcGVoWXc5UEJrcHVZWGpITjlWS0pkYlllRlBSdVpEZ09Nek9qY3pHOE11Q05MaHJkblJpKzAK
   ```
   Both the built-in Tauri updater and manual **Download & Verify (Ed25519)** button verify this signature before installing any update and refuse tampered or unsigned payloads. Automated CI in this repository also downloads `latest.json` and verifies the live binary signature on every release.
2. **Signed Feed Key (`feeds/seller_fyi.json` & `feeds/seller_central_flows.json`, raw 32-byte RFC 8032 Ed25519):**
   ```text
   PjpFIQmXKcx7CAkjHXhed5CV7YsJ3n20z2IFZ10vBBY=
   ```
   Kept strictly isolated from the binary updater key so daily feed automation can never sign application installers.

### Note on Windows SmartScreen & macOS Gatekeeper
Tauri Ed25519 signing guarantees authentic, untampered updates from this repository, while **Windows SmartScreen** and **macOS Gatekeeper** check paid commercial OS certificates (Authenticode EV / Apple Developer ID). Because Amazon Seller Agent is currently distributed as free independent software without a paid Authenticode/Apple Developer ID certificate:
- **Windows:** Click **More info → Run anyway** only after verifying the installer came directly from `https://github.com/tre1d/amazon-seller-agent/releases` and checking its SHA-256 hash against the Public CI release audit run.
- **macOS:** Control-click the app → **Open** (or allow in **System Settings → Privacy & Security**) after verifying the download came directly from official GitHub Releases.

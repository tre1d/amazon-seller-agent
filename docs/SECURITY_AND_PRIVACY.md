# Security, Privacy & Release Integrity

Amazon Seller Agent is designed from the ground up as a **100% local-first desktop application** for commercial Amazon sellers.

---

## 1. Local-First Privacy Architecture

- **Zero Telemetry & Zero Cloud Middleman:** Your sales, fees, inventory, advertising metrics, and COGS stay strictly on your local disk (`%LOCALAPPDATA%\Amazon Seller Agent\data\`).
- **Direct-to-Amazon & Direct-to-LLM Traffic Only:** Network requests go exclusively to official Amazon SP-API / Ads API regional endpoints, your chosen BYOK LLM provider (only when you actively send a prompt), and GitHub Releases for signed update checks.
- **OS-Backed Credential Encryption:** All Amazon LWA credentials, AI provider API keys, and Local MCP Bearer tokens are encrypted at rest with **Windows DPAPI** (`CryptProtectData`) scoped to the current OS user — never stored in plaintext config files or inside `warehouse.sqlite3`.
- **Strict Zero Buyer PII Policy:** Amazon Restricted Data Token (RDT) / buyer-PII endpoints (customer names, shipping addresses, phone numbers, buyer emails) are explicitly excluded from automated harvesting.

---

## 2. Guarded Live Ads Execution & Auditability

Amazon Seller Agent never modifies Amazon Ads campaigns autonomously:
1. **6-Gate Deterministic Guardrail Kernel:** Validates every bid change, budget adjustment, pause, positive keyword graduation, and negative keyword against your confirmed **Target ACoS %**, **Max CPC Ceiling**, **Single-Step Bid Cap (`+15% / -35%`)**, **Statistical Binomial Click Floor**, **Protected Brand Terms**, **FBA+AWD Stock Cover (`>= 14d`)**, and **Promo Window Blackouts**.
2. **Explicit Human Approval + Atomic Lock:** You inspect every staged proposal in **Action Queue** and click **Approve & Apply Live**. An atomic SQLite `EXECUTING` lock prevents accidental double-submission.
3. **72-Hour Expiration & Live Drift Check:** Proposals older than 72 hours are automatically blocked from live execution, and live keyword/campaign state is re-verified immediately before writing.
4. **1-Click Revert & Immutable Audit Log:** Every pre-change snapshot, live API outcome, Gold recalculation, guardrail edit, and MCP query is recorded in the local Audit Log with 1-click revert for applied Ads changes.

---

## 3. Loopback & Desktop Hardening

- **Loopback-Only HTTP Server (`127.0.0.1`):** Rejects non-loopback `Host` headers against DNS rebinding and enforces a per-boot 256-bit `X-Amz-Csrf-Token` + same-origin verification on every `POST` endpoint.
- **SQLite C-Authorizer Read-Only Sandbox:** AI Analyst and MCP SQL tools execute inside a C-level SQLite authorizer blocking writes, `ATTACH`, `PRAGMA`, and extensions.
- **CSV Formula Neutralization:** Exported CSVs sanitize leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters to prevent spreadsheet formula injection.
- **Optional DPP Inactivity Lock & Disconnect Purge:** Supports configurable inactivity session locking and clean local credential/token purge upon disconnect.

---

## 4. Verifying Signed Desktop Releases

Every Windows installer (`*-setup.exe`) is cryptographically signed using **Tauri v2 Ed25519 (minisign)** before publication:

- **Public Key ID:** `A664F0F430167A29`
- **Public Key (base64):**
  ```text
  dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEE2NjRGMEY0MzAxNjdBMjkKUldRcGVoWXc5UEJrcHVZWGpITjlWS0pkYlllRlBSdVpEZ09Nek9qY3pHOE11Q05MaHJkblJpKzAK
  ```

The built-in Tauri updater automatically verifies this Ed25519 signature before installing any update and refuses tampered or unsigned binaries. Additionally, this repository runs automated CI on every release to verify the published `latest.json` manifest, asset availability, and Ed25519 cryptographic signature.

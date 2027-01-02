# Getting Started with Amazon Seller Agent

This guide walks you from a fresh Windows or macOS installation to a fully synced, guardrail-protected local Amazon Seller workspace.

---

## 1. Install the Desktop App

### Windows 10 / 11 (x64)
1. Download the latest Windows installer (`Amazon.Seller.Agent_<version>_x64-setup.exe`) from the [Releases page](https://github.com/tre1d/amazon-seller-agent/releases/latest).
2. Run the per-user installer — no administrator privileges are required. It installs into `%LOCALAPPDATA%\Amazon Seller Agent\` with a bundled isolated Python `3.13` runtime and installs Microsoft Edge WebView2 automatically if needed.
3. Your 5 local SQLite databases, OS credential vault, and encrypted backups are stored in `%LOCALAPPDATA%\AmazonSellerAgentData\data\` (completely separate from the installer folder and configurable in **Settings → Storage & Backups**) so both in-place updates and full uninstall/reinstalls leave your data untouched. Upgrading in place from pre-`v3.0.0` installs automatically migrates existing data on first launch and creates a pre-upgrade encrypted backup.

### macOS (Apple Silicon `arm64` & Intel `x64`)
1. Download the latest macOS release from the [Releases page](https://github.com/tre1d/amazon-seller-agent/releases/latest) and drag **Amazon Seller Agent** into `/Applications`.
2. Python `3.13` is bundled directly inside the `.app` package (SHA-256 verified during release builds) — no Homebrew or system Python setup is required.
3. Your 5 local SQLite databases are stored in `~/Library/Application Support/Amazon Seller Agent/data/`.

> **First-Run OS Prompt Note:** Because initial installers are not yet signed with a paid Windows Authenticode EV or Apple Developer ID certificate, Windows SmartScreen or macOS Gatekeeper may ask for confirmation on first run. All in-app updates (and manual downloads via **Settings → Updates → Download & Verify (Ed25519)**) are verified cryptographically with Tauri v2 Ed25519 before installation.

### Automatic Updates, Native Notifications & System Tray
- Amazon Seller Agent checks for signed updates on startup and every 30 minutes using unmetered GitHub Releases CDN manifests (zero GitHub account or API rate-limit errors).
- Native OS desktop toast notifications alert you to new `CRITICAL` / `HIGH` store alerts (including projected **Negative Payout / Credit-Card Charge Risks** from Payout Visor) and signed updates even when minimized to the System Tray (configurable in **Settings → General**).
- Click the System Tray icon to jump directly to **Overview**, **Monitor**, **Fees & Claims**, **Actions**, **Assistant**, **Inbox**, **Accounting**, **Data & Sync**, **Settings**, **Activity Log**, or **Amazon News**, or press **`Ctrl+K`** (Windows) / **`Cmd+K`** (macOS) anywhere in the app.

---

## 2. Connect Your Amazon Store

Credentials are encrypted locally using **Windows DPAPI** (on Windows) or **macOS Login Keychain + HMAC-SHA256-CTR Encrypt-then-MAC** (on macOS) and never leave your computer except to authenticate directly with Amazon's official APIs.

### Sign in with Amazon (1-Click OAuth) — Coming Soon
> A reserved card is visible (currently disabled) in **Settings → Amazon → Accounts & API** while Amazon Selling Partner Appstore approval is pending. Once approved, sellers will be able to authorize Seller Central and Amazon Ads in one click with zero developer keys.

### Available Today: Direct Seller Central API Keys (SP-API)
One SP-API credential covers an entire Amazon API region:
- **NA (North America):** US, CA, MX, BR
- **EU (Europe & MENA):** UK, DE, FR, IT, ES, NL, SE, PL, BE, IE, TR, AE, SA, EG, IN, ZA
- **FE (Far East):** JP, AU, SG

**How to obtain your private Seller Central SP-API keys:**
1. Open **Seller Central → Partner Network → Develop Apps** (Solution Provider Portal / Developer Central) and create a private **Self-Authorized SP-API** app with read roles for Sales, Inventory, Finance & Accounting, Reports, Brand Analytics, and Product Listing (do **not** enable Buyer PII / RDT roles — Amazon Seller Agent intentionally excludes buyer PII).
2. Copy your **LWA Client ID** (`amzn1.application-oa2-client...`) and **LWA Client Secret** (`amzn1.oa2-cs.v1...`), then click **Authorize** to generate your **Refresh Token** (`Atzr|...`).
3. In Amazon Seller Agent, open **Settings → Amazon → Accounts & API**, click **+ Add Connection**, select **Seller Central (SP-API)** + your region (`NA`, `EU`, or `FE`), paste the three fields, and save.
4. Click **Verify** (or open **Settings → Amazon → Marketplaces → Verify & Discover Stores**) to discover active country storefronts and capabilities (FBA, AWD, NARF, Brand Registry, etc.).

### Amazon Advertising API (Optional)
1. Register or use your existing Login with Amazon (LWA) Advertising API client authorized for `advertising::campaign_management`.
2. Under **Settings → Amazon → Accounts & API**, click **+ Add Connection**, select **Amazon Advertising API (Global)**, paste your Ads LWA Client ID, Client Secret, and Refresh Token, and click **Verify**.
3. One Ads credential automatically discovers advertising profiles across all connected marketplaces and unlocks Zero-AWS `$0` Self-Serve AMC queries (if your account is provisioned for AMC).
4. *Organic-only sellers* who do not run Amazon Ads can skip this step cleanly — Store Readiness recognizes organic-only stores without errors.

---

## 3. Configure Your Sync Plan & Download Store History

1. Open **Data & Sync → Sync & Reports**.
2. Choose your target storefront from the top-bar scope picker (or select a regional/global rollup to view combined analytics).
3. Click **Sync Plan & Schedule** to choose **All Supported Endpoints (`168` Syncable Reports)**, **Core Essentials (`14` Key Tables)**, or a custom selection, plus your lookback horizon and automatic daily refresh cadence (`Schedule & Cadence` tab). Your choice is remembered permanently — no repeated manual clicks required.
4. Click **Sync Now**. Historical downloads always pull **oldest expiring dates first** to secure data before Amazon's rolling cutoff moves.
5. Minimize to the System Tray while syncing. Pause, Resume, Cancel, and Retry Failed work cleanly across restarts and app updates.

### Understanding Rolling Amazon Lookback Windows
- **Downloaded (Still on Amazon):** Dates saved locally that are still within Amazon's active API retention window.
- **Downloaded (Expired on Amazon):** Historical rows preserved permanently in your local `warehouse.sqlite3` that Amazon no longer serves over API.
- **Left to Download:** Already-published Amazon periods still queued or remaining to download.
- **Awaiting Publish:** Current in-progress weeks/months not yet published by Amazon (e.g., Brand Analytics Sun–Sat weeks with ~3-day publish lag).
- **Expired (Unavailable):** Pre-sync dates that aged off Amazon's API before your first download.

---

## 4. Confirm Your Safety Limits & Promo Calendar

Before approving any live Sponsored Products bid, budget, pause, or negative keyword/ASIN change in **Actions**:
1. Open **Settings → Safety Limits** (or click the **Safety Limits** chip directly inside **Actions** or **Monitor → Advertising**).
2. Configure and save your per-marketplace **Spend & Execution Limits**:
   - **Target ACoS %**
   - **Max CPC Bid** (in native marketplace currency)
   - **Max Daily Budget** (in native marketplace currency)
   - **Min Clicks Before Negation** (minimum 5 clicks)
   - **Protected Exact Terms** (normalized exact-match terms blocked from negative targeting or pauses)
   - **Graduation Min Destination Clicks** & **Lock AUTO campaign bid edits** (enabled by default in `v3.0.0`)
   - *(Optional)* **Max Effective CPC Ceiling** (caps stacked Consumer/B2B/Video bid multipliers in addition to base Max CPC)
3. Save your limits so the deterministic guardrail kernel unlocks live execution for human-approved proposals in **Actions** (own-catalog ASINs are always hard-blocked from negative targeting).
4. *(Optional)* Switch to the **Promo Calendar** tab inside **Settings → Safety Limits** to add Promo Windows (Prime Day, BFCM, Tentpole events) evaluated in your marketplace's local timezone so automated bleeder cuts pause during elevated conversion periods.

---

## 5. Optional: Add Private Product Costs, Suppliers & Monthly Expenses

Pure Amazon metrics (`Amazon Data`) work immediately with zero accounting setup. To unlock **True Net Profit (Post-COGS)**, **Break-Even ACoS %**, **13-Week Cash-Flow & ROWC %**, and lead-time-aware reorder alerts (`Amazon + COGS`):
1. Open **Accounting → Product Costs** and click **Export SKU Template (.csv)**.
2. Fill in effective-dated factory/FOB, inbound freight, duty/tariff, 3PL/prep, and optional EXW IDR unit costs (in USD or foreign factory currency like CNY/EUR — automatically FX-converted) and click **Import CSV**.
3. Add **Monthly Expenses** overhead in **Accounting → Monthly Expenses**.
4. Configure per-SKU **Supplier Lead Times, MOQs, Case Packs, Destination (`FBA`/`AWD`), and Payment Terms (`Deposit % / BOL %`)** directly from **Monitor → Inventory** (click any SKU's supplier drawer).

All private accounting data lives strictly inside `internal_accounting.sqlite3`, keeping `warehouse.sqlite3` 100% pure Amazon API truth.

---

## 6. Optional: Connect Your Seller Inbox & Enable Session Lock

- **Read-Only Seller Inbox (`Inbox`):** Connect a receive-only IMAPS TLS (`:993`) mailbox or OAuth2 PKCE (Microsoft Graph / Gmail) — or simply drag and drop saved Amazon `.eml` emails and SAT Decree 810 PDFs inside **Inbox → Verified Mail** or **Inbox → Compliance Archive** — to verify SPF/DKIM/DMARC sender authenticity, track expiring download links (`Xd left`), and reconcile promised reimbursements against your warehouse.
- **Session Lock, Passcode Fallback & Data Retention (`Settings → Security & Privacy`):** Configure an **Inactivity Session Lock** (e.g., 15 or 30 minutes) with a **Backup Unlock Passcode / PIN** (scrypt-hashed in your OS vault with a 10-attempt, 30-minute lockout), verify BitLocker / FileVault disk encryption posture, inspect **Activity Log** retention, and choose between **Keep All History Locally** or automated **18-Month SP-API DPP** pruning. While locked, local API routes and Local MCP fail closed with **HTTP `423 Locked`** until unlocked via **Windows Hello**, **macOS Touch ID / Password**, or your backup passcode.
- **Preferences, Notifications & Dismissal Snooze (`Settings → General`):** Configure shop identity, appearance, number/date formatting, desktop startup, and your **Dismissed Alerts & Actions Snooze** duration (default `72h`).

---

## 7. Store Readiness Stages (`S0–S6`)

To guarantee that neither the built-in AI Assistant nor external MCP agents diagnose an empty or half-synced store, Amazon Seller Agent computes a deterministic **Store Readiness** stage per marketplace:

| Stage | Meaning | Agent Behavior |
|---|---|---|
| **`S0_UNCONNECTED`** | No Seller Central credentials saved for this region | Guides SP-API setup; blocks diagnostics & proposal staging |
| **`S1_UNVERIFIED`** | Credentials saved, store discovery not yet verified | Prompts Store Discovery; blocks diagnostics |
| **`S2_NO_DATA`** | Store verified, 0 rows synced | Prompts initial sync in **Data & Sync**; blocks diagnostics |
| **`S3_SYNCING`** | Initial core background sync actively running | Reports live progress % and asks to wait before full audit |
| **`S4_PARTIAL_OR_IMMATURE`** | Sales synced, but Ads/Inventory/Returns missing, stale, or `< 7` mature Ads days | Diagnoses ONLY `READY` domains; explicitly names missing/immature domains |
| **`S5_READY_PRE_COGS`** | All applicable Amazon domains synced & mature; guardrails unconfirmed or COGS unattached | Full Amazon operational analysis (`Amazon Data` / Pre-COGS clearly labeled) |
| **`S6_READY_OPTIMAL`** | All applicable domains ready, guardrails confirmed, and COGS attached | Full Post-COGS P&L, monitoring, and guarded optimization — readiness banner auto-hides |

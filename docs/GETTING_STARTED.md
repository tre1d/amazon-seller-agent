# Getting Started with Amazon Seller Agent

This guide walks you from a fresh Windows or macOS installation to a fully synced, guardrail-protected local Amazon Seller workspace.

---

## 1. Install the Desktop App

### Windows 10 / 11 (x64)
1. Download the latest Windows installer (`Amazon.Seller.Agent_<version>_x64-setup.exe`) from the [Releases page](https://github.com/tre1d/amazon-seller-agent/releases/latest).
2. Run the per-user installer — no administrator privileges are required. It installs into `%LOCALAPPDATA%\Amazon Seller Agent\` with a bundled isolated Python `3.13` runtime and installs Microsoft Edge WebView2 automatically if needed.
3. Your local SQLite databases are stored in `%LOCALAPPDATA%\Amazon Seller Agent\data\` (configurable in **Settings → Storage**) and survive in-place updates intact.

### macOS (Apple Silicon `arm64` & Intel `x64`)
1. Download the latest macOS release from the [Releases page](https://github.com/tre1d/amazon-seller-agent/releases/latest) and drag **Amazon Seller Agent** into `/Applications`.
2. Python `3.13` is bundled directly inside the `.app` package (SHA-256 verified during release builds) — no Homebrew or system Python setup is required.
3. Your local SQLite databases are stored in `~/Library/Application Support/Amazon Seller Agent/data/`.

> **First-Run OS Prompt Note:** Because initial installers are not yet signed with a paid Windows Authenticode EV or Apple Developer ID certificate, Windows SmartScreen or macOS Gatekeeper may ask for confirmation on first run. All in-app updates are verified cryptographically with Tauri v2 Ed25519 before installation.

### Automatic Updates & System Tray
- Amazon Seller Agent checks for signed updates on startup and every 30 minutes using unmetered GitHub Releases CDN manifests (zero GitHub account or API rate-limit errors).
- Click the version pill in the bottom-left sidebar at any time to open **Settings → Updates**, inspect the per-version **Release Timeline**, and install updates safely (background sync jobs pause cleanly and resume automatically after restart).
- Press **`Ctrl+K`** (Windows) or **`Cmd+K`** (macOS) anywhere in the app to jump directly to any monitoring screen, dataset, or settings card.

---

## 2. Connect Your Amazon Store

Credentials are encrypted locally using **Windows DPAPI** (on Windows) or **macOS Login Keychain + HMAC-SHA256-CTR Encrypt-then-MAC** (on macOS) and never leave your computer except to authenticate directly with Amazon's official APIs.

### Sign in with Amazon (1-Click OAuth) — Coming Soon
> A reserved card is visible (currently greyed-out/disabled) in **Settings → Connections** while Amazon Selling Partner Appstore approval is pending. Once approved, sellers will be able to authorize Seller Central and Amazon Ads in one click with zero developer keys.

### Available Today: Self-Authorized Seller Central (SP-API)
One SP-API credential covers an entire Amazon API region:
- **NA (North America):** US, CA, MX, BR
- **EU (Europe & MENA):** UK, DE, FR, IT, ES, NL, SE, PL, BE, IE, TR, AE, SA, EG, IN, ZA
- **FE (Far East):** JP, AU, SG

**How to obtain your self-authorized SP-API keys in Seller Central:**
1. Open **Seller Central → Partner Network → Develop Apps** (Solution Provider Portal / Developer Central) and create a private **Self-Authorized SP-API** app with read roles for Sales, Inventory, Finance & Accounting, Reports, Brand Analytics, and Product Listing (do **not** enable Buyer PII / RDT roles — Amazon Seller Agent intentionally excludes buyer PII).
2. Copy your **LWA Client ID** (`amzn1.application-oa2-client...`) and **LWA Client Secret** (`amzn1.oa2-cs.v1...`), then click **Authorize** to generate your **Refresh Token** (`Atzr|...`).
3. In Amazon Seller Agent, open **Settings → Connections**, click **+ New**, select **Seller Central (SP-API)** + your region (`NA`, `EU`, or `FE`), paste the three fields, and save.
4. Click **Verify** (or open **Settings → Marketplaces → Verify & Discover Stores**) to discover active country storefronts and capabilities (FBA, AWD, NARF, Brand Registry, etc.).

### Amazon Advertising API (Optional)
1. Register or use your existing Login with Amazon (LWA) Advertising API client authorized for `advertising::campaign_management`.
2. Under **Settings → Connections**, click **+ New**, select **Amazon Advertising API (Global)**, paste your Ads LWA Client ID, Client Secret, and Refresh Token, and click **Verify**.
3. One Ads credential automatically discovers advertising profiles across all connected marketplaces.
4. *Organic-only sellers* who do not run Amazon Ads can skip this step cleanly — Store Readiness recognizes organic-only stores without errors.

---

## 3. Download Your Store History

1. Open **Data & Sync → Datasets & Queue**.
2. Choose your target storefront from the top-bar scope picker (or select a regional/global rollup to view combined analytics).
3. Select **Everything Available on Account (`154` Pullable Endpoints)** for a complete permanent archive, or **Core Priority Fast Sync (`14` Key Tables)** for a rapid initial cockpit, then click **Download Everything Available**.
4. Minimize to the System Tray while syncing. Pause, Resume, Cancel, and Retry Failed work cleanly across restarts and app updates.

### Understanding Rolling Amazon Lookback Windows
- **Available on Amazon:** Dates still inside Amazon's active API retention window (typically 60–90 days for many Ads reports and 18–24 months for SP-API reports).
- **Expired Off Amazon:** Older dates Amazon no longer serves over API. Any data downloaded before Amazon's cutoff stays archived permanently in your local `warehouse.sqlite3`.

---

## 4. Confirm Your PPC Guardrails & Promo Windows

Before approving any live Sponsored Products bid, budget, pause, or negative keyword change:
1. Open **Assistant → Guardrails**.
2. Configure and save your per-marketplace safety limits:
   - **Target ACoS %**
   - **Max CPC Ceiling** (in native marketplace currency)
   - **Max Daily Budget Ceiling** (in native marketplace currency)
   - **Minimum Zero-Order Negation Clicks** (statistical click floor, minimum 5)
   - **Protected Brand Terms** (word-boundary matched so brand terms are never negated)
3. Confirm your ceilings so the 6-gate deterministic guardrail kernel unlocks live execution for human-approved proposals.
4. *(Optional)* Add **Promo Windows** (Prime Day, BFCM, Tentpole events) evaluated in your marketplace's local timezone so automated bleeder cuts pause during elevated conversion periods.

---

## 5. Optional: Add Private Landed COGS, Suppliers & Monthly OpEx

Pure Amazon metrics (`AMZ Only`) work immediately with zero accounting setup. To unlock **True Net Profit (Post-COGS)**, **Break-Even ACoS %**, pro-rata OpEx allocation, and lead-time-aware reorder alerts (`AMZ + BIZ`):
1. Open **Accounting → Landed COGS** and click **Export SKU Template (.csv)**.
2. Fill in effective-dated factory, inbound freight, duty/tariff, and 3PL/prep unit costs (in USD or foreign factory currency like CNY/EUR — automatically FX-converted) and click **Import CSV**.
3. *(Optional)* Add supplier lead times & MOQs in **Accounting → Suppliers** and monthly off-Amazon overhead in **Accounting → Monthly OpEx**.

All private accounting data lives strictly inside `internal_accounting.sqlite3`, keeping `warehouse.sqlite3` 100% pure Amazon API truth.

---

## 6. Enable Windows Hello / Touch ID Session Lock (Optional)

In **Settings → Storage & Privacy**:
- Configure an **Inactivity Auto-Lock** timeout (e.g., 15 or 30 minutes) or click **Lock Session Now** anytime.
- While locked, the local backend actively refuses data/API requests with **HTTP `423 Locked`** until you authenticate via **Windows Hello** (PIN/fingerprint/face) on Windows or **Touch ID / Password** on macOS.

---

## 7. Store Readiness Stages (`S0–S6`)

To guarantee that neither the built-in AI Analyst nor external MCP agents diagnose an empty or half-synced store, Amazon Seller Agent computes a deterministic **Store Readiness** stage per marketplace:

| Stage | Meaning | Agent Behavior |
|---|---|---|
| **`S0_UNCONNECTED`** | No Seller Central credentials saved for this region | Guides SP-API setup; blocks diagnostics & proposal staging |
| **`S1_UNVERIFIED`** | Credentials saved, store discovery not yet verified | Prompts Store Discovery; blocks diagnostics |
| **`S2_NO_DATA`** | Store verified, 0 rows synced | Prompts initial sync in **Data & Sync**; blocks diagnostics |
| **`S3_SYNCING`** | Initial background sync actively running | Reports live progress % and asks to wait before full audit |
| **`S4_PARTIAL_OR_IMMATURE`** | Sales synced, but Ads/Inventory/Returns missing, stale, or `< 7` mature Ads days | Diagnoses ONLY `READY` domains; explicitly names missing/immature domains |
| **`S5_READY_PRE_COGS`** | All applicable Amazon domains synced & mature; guardrails unconfirmed or COGS unattached | Full Amazon operational analysis (Pre-COGS clearly labeled) |
| **`S6_READY_OPTIMAL`** | All applicable domains ready, guardrails confirmed, and COGS attached | Full Post-COGS P&L, monitoring, and guarded optimization — readiness banner auto-hides |

# Getting Started with Amazon Seller Agent

This guide walks you from a fresh installation to a fully synced, guardrail-protected Amazon Seller workspace.

---

## 1. Install the Desktop App

1. Download the latest Windows installer (`Amazon.Seller.Agent_<version>_x64-setup.exe`) from the [Releases page](https://github.com/tre1d/amazon-seller-agent/releases/latest).
2. Run the installer. It installs per-user into `%LOCALAPPDATA%\Amazon Seller Agent\` with **zero admin rights required**.
3. The installer automatically checks for Microsoft Edge WebView2 and installs it if needed. Python `3.13` is bundled directly inside the application folder — no separate Python or Node.js installation is required.

### Staying Up to Date
- Amazon Seller Agent automatically checks for signed updates on startup and every 30 minutes in the background using unmetered GitHub release CDN manifests (zero GitHub account or API rate limits).
- Click the version indicator in the bottom-left sidebar at any time to open **Settings → Updates & Startup**, review the per-version **Release Timeline**, and click **Install & Restart** (active downloads pause safely and automatically resume after restart).

---

## 2. Connect Your Amazon Store

All credentials are encrypted locally using **Windows DPAPI** bound to your OS user account and never leave your machine except to authenticate directly with Amazon's official APIs.

### Sign in with Amazon (1-Click OAuth) — Coming Soon
> **Reserved in-app today (`Settings → Connections & AI`):** Once Amazon Selling Partner Appstore registration is approved, shop owners will be able to authorize Seller Central and Amazon Advertising in a single click using standard OAuth 2.0 (PKCE S256) with zero developer credentials required.

### Available Today: Direct Self-Authorized API Keys (SP-API)
One SP-API credential covers an entire Amazon API region:
- **NA (North America):** US, CA, MX, BR
- **EU (Europe & MENA):** UK, DE, FR, IT, ES, NL, SE, PL, BE, IE, TR, AE, SA, EG, IN, ZA
- **FE (Far East):** JP, AU, SG

To connect:
1. Open **Settings → Connections & AI**.
2. Click **+ New** under **Amazon Credentials** and select **Seller Central (SP-API)** + your region (`NA`, `EU`, or `FE`).
3. Paste your LWA **Client ID** (`amzn1.application-oa2-client...`), **Client Secret** (`amzn1.oa2-cs.v1...`), and **Refresh Token** (`Atzr|...`), then save.
4. Click **Verify** (or open **Settings → Marketplaces** and click **Verify & Discover Stores**) to confirm live access and detect active country storefronts and account capabilities (FBA, AWD, Brand Registry, etc.).

### Amazon Advertising API (Optional)
1. Under **Amazon Credentials**, click **+ New** and select **Amazon Advertising API (Global)**.
2. Paste your Ads LWA credentials and click **Verify**. One Ads credential automatically discovers advertising profiles across all connected marketplaces.
3. *Organic-only sellers* who do not run Amazon Ads can skip this step — the Store Readiness engine recognizes organic-only accounts cleanly without flagging Ads as an error.

---

## 3. Download Your Store History

1. Open **Data & Sync → Datasets & Queue**.
2. Select your active marketplace in the top toolbar dropdown.
3. Choose **Everything Available on Account** (recommended for first run) or **Core Priority Fast Sync (14 Key Tables)**, then click **Download Everything Available**.
4. You can minimize the app to the Windows System Tray while it downloads. If you pause, restart, or install an app update mid-sync, the durable SQLite queue picks up right where it left off.

### Understanding Rolling Retention Windows
Amazon APIs only keep historical data for finite lookback windows (for example, 60–90 days for many Ads reports or 18–24 months for SP-API reports):
- **Available on Amazon:** Dates still within Amazon's active API window that can be downloaded or refreshed.
- **Expired Off Amazon:** Dates older than Amazon's rolling cutoff. Anything you downloaded before it aged off is preserved permanently in your local `warehouse.sqlite3` database.

---

## 4. Confirm Your PPC Safety Limits

Before approving any live Sponsored Products bid or keyword changes:
1. Open **Analyst & Actions → Guardrails & Promos**.
2. Review and save your marketplace **Target ACoS %**, **Max CPC Ceiling**, and **Minimum Zero-Order Negation Clicks**.
3. Check the confirmation checkbox so the deterministic guardrail kernel unlocks live execution for approved proposals.
4. *(Optional)* Add upcoming **Promo Windows** (Prime Day, Black Friday, Cyber Monday, Tentpole events) to pause automated bleeder cuts while conversion rates and attribution windows are elevated.

---

## 5. Optional: Attach Landed COGS & Monthly OpEx (Module 2)

By default, Amazon Seller Agent computes **Amazon Net Proceeds (Pre-COGS)** strictly from pure Amazon API data. To unlock **True Net Profit (Post-COGS)** and **Break-Even ACoS %**:
1. Open **Accounting & COGS → SKU Landed COGS**.
2. Click **Export SKU Template (.csv)** to export a pre-filled template of all SKUs discovered in your warehouse.
3. Fill in effective-dated factory, inbound freight, duty/tariff, and 3PL/prep costs per unit and import the CSV back in.
4. *(Optional)* Add off-Amazon overhead in **Accounting & COGS → Monthly OpEx**.

Your private COGS and OpEx live in an isolated `internal_accounting.sqlite3` database so `warehouse.sqlite3` remains 100% pure Amazon data.

---

## 6. Store Readiness Stages (`S0–S6`)

To guarantee that neither the built-in AI Analyst nor any connected external MCP agent diagnoses an empty or half-synced store, Amazon Seller Agent computes a deterministic **Store Readiness** state per marketplace:

| Stage | Meaning | What Agents Will Do |
|---|---|---|
| **`S0_UNCONNECTED`** | No Seller Central credentials saved for this region | Guide you through connecting SP-API; block diagnostics & proposal staging |
| **`S1_UNVERIFIED`** | Credentials saved, not yet verified/discovered | Guide you to run Store Discovery; block diagnostics & proposal staging |
| **`S2_NO_DATA`** | Store verified, 0 rows synced | Guide you to run initial backfill in **Data & Sync**; block diagnostics |
| **`S3_SYNCING`** | Initial background download actively running | Report live progress % and ask to wait before full diagnosis |
| **`S4_PARTIAL_OR_IMMATURE`** | Core sales synced, but Ads/Inventory/Returns missing, stale, or `< 7` mature Ads days | Diagnose ONLY `READY` domains; explicitly name missing/immature domains |
| **`S5_READY_PRE_COGS`** | All applicable Amazon domains synced & mature; guardrails unconfirmed or COGS unattached | Full Amazon operational analysis (Pre-COGS proceeds clearly labeled) |
| **`S6_READY_OPTIMAL`** | All applicable domains ready, guardrails confirmed, and COGS attached | Full Post-COGS P&L, monitoring, and guarded optimization — readiness banner auto-hides |

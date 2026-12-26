# Amazon Seller Agent

[![Latest Release](https://img.shields.io/github/v/release/tre1d/amazon-seller-agent?display_name=tag&label=Latest%20Release&color=1f6feb)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Public CI, Privacy & Signature Audit](https://img.shields.io/github/actions/workflow/status/tre1d/amazon-seller-agent/public-ci-and-release-audit.yml?label=Privacy%20%26%20Signature%20CI)](https://github.com/tre1d/amazon-seller-agent/actions/workflows/public-ci-and-release-audit.yml)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-0078D6)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Architecture](https://img.shields.io/badge/Storage-100%25%20Local%20SQLite%20WAL-2ea043)](docs/DATABASE_AND_ARCHITECTURE.md)

**Own 100% of your Amazon store data — locally, privately, and forever.**

Amazon Seller Agent is a local-first Windows desktop app that downloads all of your existing **Seller Central (SP-API)** and **Amazon Advertising** history straight to your own computer across **23 global marketplaces**, turns it into clear operational monitoring screens and safe ad recommendations, and lets you plug in your own AI analyst, BI tools, or spreadsheets — with **zero monthly SaaS subscription** and **zero third-party cloud lock-in**.

---

## Download & Install

| Platform | Installer | Runtime Included | Auto-Updates |
|---|---|---|---|
| **Windows 10 / 11 (x64)** | [Download Latest Installer (`*-setup.exe`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled Python 3.13 + auto Edge WebView2 bootstrapper | Cryptographically signed (Ed25519) CDN updates — zero GitHub login required |

> **Zero setup friction:** The `~12.4 MB` per-user Windows installer bundles its own isolated Python runtime and installs Microsoft Edge WebView2 automatically if needed. No admin rights required, and your local databases survive in-place updates intact.

---

## Core Capabilities

### 1. Download & Own All of Your Existing Store Data (Before Amazon Ages It Off)
Most seller tools lock your history behind a monthly subscription — and Amazon's own APIs delete older Ads and Seller Central records after rolling lookback windows (60 days to 24 months). Amazon Seller Agent pulls **everything your account has access to** in one click and keeps it permanently on your own disk:

| What Gets Downloaded | Included Data (`154+` Pullable Endpoints · `218+` Cataloged Surfaces) |
|---|---|
| **Sales, Traffic & Buy Box** | Daily store sales, units, sessions, conversion rate, browser/mobile split, and Featured Offer (Buy Box) win rate |
| **Payouts, Fees & Economics** | Settlements, financial transactions, refunds, retrocharges, referral/FBA/storage fees, and SKU-level net proceeds |
| **Inventory & Warehouse Ledger** | FBA & AWD on-hand snapshots, inbound shipments, monthly summaries, and event-level FBA Ledger adjustments |
| **Returns & Reimbursements** | Customer return lines, damage/defect reasons, paid FBA reimbursements, and reversals |
| **Brand Analytics** | Search Query Performance (SQP), Search Catalog Performance (SCP), Market Basket, and Repeat Purchase reports |
| **Advertising (SP / SB / SD)** | Sponsored Products, Brands & Display campaigns, ad groups, targeting, placements, cross-sell halo, and daily search-term history |
| **Global Storefront Coverage** | All **23 Amazon marketplaces** (`NA`, `EU`, `FE`) in native currency plus Region & Global FX-converted rollups |

- **Preserve History Permanently:** Clearly tracks what dates are still **Available on Amazon** vs. **Expired Off Amazon** — anything downloaded before Amazon's cutoff stays safely archived in your local database forever.
- **Open Local Warehouse — Zero Lock-In:** Your raw Amazon data is saved unmodified in standard local SQLite (`warehouse.sqlite3`), completely separated from derived analytics (`analytics.sqlite3`). Inspect tables inside the app, export CSVs, or open them read-only (`?mode=ro`) in **Excel, Power BI, DuckDB, DBeaver, Python, or your own custom dashboards**.
- **Hands-Off Background Sync:** Runs quietly in the Windows System Tray with smart API pacing, pause/resume/cancel controls, automatic recovery after restarts or updates, and automatic schema expansion when Amazon adds new report columns.

### 2. Dedicated Store Monitoring Hub (5 Clear Operational Views)
- **Sales & Profitability:** Track daily & SKU-level revenue, Amazon fees, Net Proceeds (Pre-COGS), optional True Net Profit (Post-COGS), settlement payouts, Annual/YoY trends, and multi-marketplace rollups.
- **Inventory & Cover:** Combined FBA + AWD stock runway using real observed sales velocity, `<7d` Critical / `<14d` Low-Cover alerts, AWD-to-FBA replenishment prompts, and aged-overstock flags.
- **Advertising & PPC:** Surface wasted search-term spend, scaling winners, `Dynamic Bids – Up & Down` risk flags, placement performance, and cross-sell halo attribution.
- **FBA Reimbursements:** Cross-checks your FBA Ledger Detail, Customer Returns, Retrocharges, and Paid Reimbursements to catch only genuinely missed claims (60-day FC Lost/Damaged cliff, Day 45–120 Refund-Without-Return, and undervalued payouts), with 1-click Seller Central Claim Packet CSV export.
- **Returns & Listing Health:** Per-ASIN return & unsellable defect attribution (never blaming healthy bestsellers for store-wide averages), Buy Box health, and Search Query Performance funnel visibility.

### 3. Safe, Human-Approved Ad & Store Actions
- **Nothing writes to Amazon automatically.** Every bid cut, budget adjustment, pause, negative exact keyword, or Exact graduation is staged for your review in the **Action Queue**.
- **Deterministic Safety Limits:** Every proposal is checked against your confirmed Target ACoS, Max CPC ceiling, statistical zero-order click floor, protected brand terms, FBA+AWD stock cover, Promo Window freezes (Prime Day, BFCM, tentpole events), and 72-hour freshness expiry — with **1-click live apply**, **1-click revert**, and a full **Audit Log**.

### 4. Private Landed COGS & Off-Amazon Overhead (Optional Module)
- Keep your sensitive factory, inbound freight, customs/tariff, 3PL prep, and monthly overhead costs in a **separate local database** (`internal_accounting.sqlite3`) to unlock True Net Profit and Break-Even ACoS — without ever mixing private costs into your raw Amazon warehouse or uploading them anywhere.

### 5. Built-In AI Store Analyst + Connect Your Own AI Agent (Local MCP)
- **Bring Your Own AI Key:** Chat directly with your verified local data using **OpenAI**, **Google Gemini**, **Anthropic Claude**, or any **OpenAI-Compatible / Local** model (LM Studio, Ollama, etc.) with configurable reasoning levels, saved chats, and customizable starter prompts.
- **Connect External AI Agents (Opt-In Local MCP v2):** Plug in Claude Desktop, Cursor, or custom agent harnesses over localhost (`127.0.0.1:3029/mcp`) or Stdio — protected by a local bearer token and an independent COGS privacy gate.
- **No Guesswork on Incomplete Data:** Both the built-in analyst and external MCP agents share a deterministic **Store Readiness Gate (`S0–S6`)** and bundled Amazon domain skills so they never hallucinate advice while your store is still syncing.

---

## Connecting Your Store

| Sign-In Method | Status | Best For |
|---|---|---|
| **Sign in with Amazon (1-Click OAuth via Amazon Appstore)** | **Coming Soon** *(Pending Amazon Appstore registration)* | Every shop owner — authorize Seller Central & Amazon Ads in one click with zero developer keys. The sign-in slot is already reserved in **Settings → Connections & AI** and will activate automatically once approved. |
| **Direct Self-Authorized API Keys (SP-API & Ads API)** | **Available Now** | Existing sellers who want full local data downloads immediately using their own Seller Central / Ads LWA credentials. Keys are encrypted locally via **Windows DPAPI** and talk directly from your PC to Amazon. |

---

## 4-Database Open SQLite Architecture

All databases live locally in SQLite WAL mode so external tools can query your store concurrently via `?mode=ro` without locking the app:

```mermaid
flowchart LR
    AMZ["Amazon SP-API & Ads API\n(23 Marketplaces · NA / EU / FE)"] -->|Immutable Raw Sync| BRONZE["warehouse.sqlite3\n(Bronze · Raw Amazon Truth\n+ v1_* SQL Views)"]
    COGS["Optional Module 2\nEffective-Dated COGS & OpEx"] -->|Read-Only Join| GOLD
    BRONZE -->|Offline Deterministic Rebuild\n0 Amazon API Calls| GOLD["analytics.sqlite3\n(Gold · 6 Governed Semantic Tables)"]
    GOLD --> UI["Desktop UI · Monitoring Hub\n& Built-In BYOK Store Analyst"]
    GOLD --> MCP["Opt-In Local MCP Server v2\n(127.0.0.1 · Bearer Token · COGS Privacy Gate)"]
    UI <--> STATE["agent_state.sqlite3\n(Preferences · Guardrails · Action Queue · Audit Log)"]
    COGS -.->|Isolated DB| ACCT["internal_accounting.sqlite3\n(Private COGS & Monthly OpEx)"]
```

---

## Documentation

| Guide | What It Covers |
|---|---|
| **[Getting Started](docs/GETTING_STARTED.md)** | Installing the desktop app, connecting your store (1-Click Sign in with Amazon roadmap + self-authorized keys today), downloading all store history, and confirming safety limits. |
| **[Database & Medallion Architecture](docs/DATABASE_AND_ARCHITECTURE.md)** | Full schema guide for the 4 SQLite databases, all 6 Gold tables, `v1_*` public SQL views, retention windows, and querying read-only from external BI tools or scripts. |
| **[AI Analyst, Domain Skills & Local MCP](docs/AI_ANALYST_AND_MCP.md)** | Setting up BYOK LLM providers, reasoning levels, editable Store Context & starter prompts, and connecting external MCP clients safely. |
| **[Security, Privacy & Verification](docs/SECURITY_AND_PRIVACY.md)** | Local-first privacy guarantees, DPAPI encryption, Ed25519 signature verification, PPC guardrail safety gates, zero buyer PII policy, and DPP compliance. |
| **[Security Policy](SECURITY.md)** | Responsible disclosure and cryptographic release verification instructions. |

---

## Cryptographic Release Verification & Automated CI

Every public release in this repository is:
1. Audited pre-build and post-build (`--scan-dist`) for secrets, credentials, buyer PII, and local filesystem paths.
2. Signed with Tauri v2 Ed25519 (minisign public key ID: `A664F0F430167A29`).
3. Independently verified on every push, pull request, and published release by this repository's [Public CI, Privacy & Signed Release Verification workflow](.github/workflows/public-ci-and-release-audit.yml).

> Source code is developed in a private repository; this public repository hosts official signed desktop releases, release manifests (`latest.json`), user documentation, issue tracking, and automated public release/privacy verification.

# Amazon Seller Agent

[![Latest Release](https://img.shields.io/github/v/release/tre1d/amazon-seller-agent?display_name=tag&label=Latest%20Release&color=1f6feb)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Public CI, Privacy & Signature Audit](https://img.shields.io/github/actions/workflow/status/tre1d/amazon-seller-agent/public-ci-and-release-audit.yml?label=Privacy%20%26%20Signature%20CI)](https://github.com/tre1d/amazon-seller-agent/actions/workflows/public-ci-and-release-audit.yml)
[![Platforms](https://img.shields.io/badge/Platforms-Windows%20x64%20%7C%20macOS-0078D6)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Architecture](https://img.shields.io/badge/Storage-100%25%20Local%20SQLite%20WAL-2ea043)](docs/DATABASE_AND_ARCHITECTURE.md)
[![License](https://img.shields.io/badge/License-Freeware%20App%20%2B%20MIT%20Docs-6e7681)](LICENSE)

**Free, private Windows & macOS desktop app for Amazon sellers — own 100% of your store data permanently on your own computer.**

Amazon Seller Agent downloads all of your **Seller Central (SP-API)** and **Amazon Advertising** history across **23 global marketplaces** into an open local SQLite warehouse, audits true SKU net profit, FBA reimbursement cliffs, and Cubiscan fee drift, enforces 6-gate safety guardrails on every PPC action, and lets you plug in your own BYOK AI analyst or external MCP agent — with **zero monthly SaaS subscription** and **zero cloud middleman**.

---

## Download & Install

| Platform | Installer | Bundled Runtime | Security & Auto-Updates |
|---|---|---|---|
| **Windows 10 / 11 (x64)** | [Download Latest Windows Installer (`*-setup.exe`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled Python 3.13 + auto Edge WebView2 bootstrapper | Windows DPAPI vault · Windows Hello session lock · Signed Ed25519 CDN updates |
| **macOS (Apple Silicon & Intel)** | [Download Latest macOS Release (`*.dmg` / `*.app.tar.gz`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled Python 3.13 (`python-build-standalone`, SHA-256 verified) + native WKWebView | macOS Login Keychain + EtM vault · Touch ID / Password lock · Signed Ed25519 updates |

> **Honest note on first-run OS warnings (SmartScreen / Gatekeeper):** All in-app updates are cryptographically verified with **Tauri v2 Ed25519** (`A664F0F430167A29`), and every release is audited publicly by GitHub Actions. Because this free desktop app does not yet carry a paid Windows Authenticode EV or Apple Developer ID certificate, Windows SmartScreen or macOS Gatekeeper may display an unrecognized-publisher prompt on first launch. See [Security, Privacy & Verification](docs/SECURITY_AND_PRIVACY.md) for verification instructions and exact SHA-256 checks.

---

## Product Tour (100% Synthetic Demo Store)

### Executive Overview Cockpit & Multi-Metric Performance
Track Ordered Sales, True Net Profit (Post-COGS), Advertising Spend, Physical Stock (FBA + AWD), Returns & Buy Box, and Recoverable FBA Claims across native country stores or FX-converted rollups — with interactive Prior Period comparison and instant `Ctrl+K` Command Search.

![Overview Cockpit — Executive KPI Strip and Interactive Multi-Metric Chart](docs/assets/overview-cockpit.png)

### FBA Reimbursements & Cubiscan Fee-Drift Audits
Cross-check FBA Ledger Detail, Customer Returns, Retrocharges, Paid Reimbursements, and FBA Fee Previews to catch 60-day FC lost/damaged cliffs, Refund-Without-Return claims, undervalued sourcing-cost payouts, and unilateral Cubiscan dimension/fee jumps — with 1-click Seller Central Claim Packet CSV export.

![Monitor Fees & Claims — FBA Reimbursement Cliffs and Cubiscan Fee Drift](docs/assets/fees-and-claims.png)

### Safe, Human-Approved Action Queue (`AMZ Only` vs `AMZ + BIZ`)
Nothing writes to Amazon automatically. Proposals from deterministic audits, the built-in BYOK AI Analyst, or external MCP agents flow into one unified Action Queue validated by a 6-gate guardrail kernel (`Target ACoS`, `Max CPC`, `Max Daily Budget`, binomial zero-order click floor, stock cover, and Promo Window freezes) — with 1-click live apply, read-back verification, and 1-click revert.

![Assistant Actions — Guardrailed PPC & Business Proposal Queue](docs/assets/action-queue.png)

---

## Core Capabilities

### 1. Download & Preserve All Available Store History Permanently
Amazon APIs delete older Ads and Seller Central history after rolling lookback windows (60 days to 24 months). Amazon Seller Agent pulls **`154+` pullable endpoints (`218+` cataloged surfaces across 15 categories)** in one click and stores raw records untouched forever on your disk:

| Domain | Included Amazon Data |
|---|---|
| **Sales, Traffic & Featured Offer** | Daily store sales, units, sessions, conversion rate, browser/mobile split, and page-view-weighted Featured Offer (Buy Box) share |
| **Settlements, Fees & Economics** | Payouts, v2024 financial transactions, refunds, retrocharges, referral/FBA/storage fees, and SKU-level net proceeds |
| **Inventory & Warehouse Ledger** | FBA & AWD snapshots, inbound shipments, monthly ledger summaries, and event-level FBA Ledger adjustments |
| **Returns, Claims & Fee Previews** | Customer return lines, damage/defect dispositions, paid FBA reimbursements, and historical FBA Fee Preview dimensions/weights |
| **Brand Analytics** | Search Query Performance (SQP), Search Catalog Performance (SCP), Market Basket, and Repeat Purchase reports |
| **Advertising (SP / SB / SD)** | Sponsored Products, Brands & Display campaigns, ad groups, targets, placements, cross-sell halo, and daily search terms |
| **Global Marketplaces** | All **23 Amazon marketplaces** (`NA`, `EU`, `FE`) in native currency plus FX-converted regional & global rollups |

- **Clear Retention Visibility:** Shows exactly which dates are still **Available on Amazon** vs. **Expired Off Amazon** — anything downloaded before Amazon's cutoff stays archived locally forever.
- **Open SQLite Warehouse — Zero Lock-In:** Query your immutable raw warehouse (`warehouse.sqlite3`) or deterministic Calculated Metrics (`analytics.sqlite3`) read-only (`?mode=ro`) in **Excel, Power BI, DuckDB, DBeaver, Python, or custom dashboards** while the app is syncing.

### 2. Dedicated 5-Screen Monitoring Hub
- **Profitability:** Daily & SKU P&L separating pure Amazon Economics (`AMZ Only`) from post-COGS + pro-rata monthly OpEx True Net Profit (`AMZ + BIZ`), settlement payouts, and configurable active lookback windows.
- **Inventory:** 9-state Inventory Runway engine combining FBA + US-hub AWD stock against continuous calendar-day sales velocity, local supplier lead times & MOQs, configurable cover thresholds, and clean separation of `Zero-Stock Inactive` / `Idle` SKUs from truly healthy stock.
- **Advertising:** Campaign-level PPC performance, wasted zero-order search terms, scaling winners, `Dynamic Bids – Up & Down` alerts, placements, and cross-sell halo attribution.
- **Fees & Claims:** FBA Reimbursement cliffs (`60d` FC Lost/Damaged, `45–120d` Refund-Without-Return, Mar 2025 Sourcing-Cost under-valuations), unit-normalized Cubiscan FBA Fee Drift, and Special Warehouse Events.
- **Listings & Health:** Per-ASIN return & unsellable defect attribution, Featured Offer / Exclusive Brand Hijacker Watch, SQP funnel metrics, and a local **Compliance Inbox** with drag-and-drop archiving for expiring tax/regulatory notices (e.g., 7-day quarterly tax reports).

### 3. Signed Amazon Policy & API Changelog Feed (`Seller FYI`)
Stay ahead of Amazon SP-API deprecations, Ads API releases, and fee/policy changes via a daily **Ed25519-signed CDN feed** (`feeds/seller_fyi.json`) filtered locally to your connected regions and store capabilities — with zero `api.github.com` rate limits and clean offline caching.

### 4. Built-In BYOK AI Analyst + Opt-In Local MCP Server (`12` Tools)
- **Bring Your Own Key:** Use **OpenAI**, **Google Gemini**, **Anthropic Claude**, or **Local / OpenAI-Compatible** models (Ollama, LM Studio, vLLM) with model-matched reasoning levels, interactive SQL-verified charts, persistent chats, Turn Finder, and editable starter prompts.
- **Connect External AI Agents (Opt-In Local MCP v2):** Connect Claude Desktop, Cursor, or custom agent harnesses over localhost HTTP (`127.0.0.1:3029/mcp`) or Stdio — protected by a 256-bit OS-vaulted Bearer token, a default-OFF private COGS privacy gate (`mcp_expose_cogs`), and zero direct Amazon write tools.
- **Store Readiness Gate (`S0–S6`) & 4 Bundled Domain Skills:** Prevents both built-in and external agents from guessing when your store is unconnected, syncing, or missing domains.

---

## Connecting Your Store

| Method | Status | Details |
|---|---|---|
| **Sign in with Amazon (1-Click OAuth via Amazon Appstore)** | **Coming Soon** *(Pending Amazon Appstore Approval)* | Reserved visually in **Settings → Connections** so shop owners will be able to authorize Seller Central & Ads in one click with zero developer keys once approved. |
| **Direct Self-Authorized API Keys (SP-API & Ads API)** | **Available Now** | Connect immediately using your own Seller Central / Amazon Ads LWA credentials. Encrypted locally via **Windows DPAPI** or **macOS Login Keychain** and sent strictly to Amazon's official API endpoints. |

---

## 4-Database Open SQLite Architecture

```mermaid
flowchart LR
    AMZ["Amazon SP-API & Ads API\n(23 Marketplaces · NA / EU / FE)"] -->|Immutable Raw Sync| BRONZE["warehouse.sqlite3\n(Raw Amazon Truth\n+ 5 v1_* SQL Views)"]
    COGS["Optional Private Finance\nEffective-Dated COGS, Suppliers & OpEx"] -->|Read-Only Join| GOLD
    BRONZE -->|Offline Deterministic Rebuild\n0 Amazon API Calls| GOLD["analytics.sqlite3\n(Calculated Metrics\n9 Tables + 1 Compat View)"]
    GOLD --> UI["Desktop UI · Monitoring Hub\n& Built-In BYOK Store Analyst"]
    GOLD --> MCP["Opt-In Local MCP Server v2\n(127.0.0.1 · Bearer Token · COGS Gate)"]
    UI <--> STATE["agent_state.sqlite3\n(Preferences · Guardrails · Action Queue · Audit Log)"]
    COGS -.->|Isolated DB| ACCT["internal_accounting.sqlite3\n(Private COGS, Suppliers & Monthly OpEx)"]
```

---

## Documentation

| Guide | What It Covers |
|---|---|
| **[Getting Started](docs/GETTING_STARTED.md)** | Installing on Windows or macOS, connecting SP-API & Ads API, downloading all store history, configuring guardrails, and attaching Landed COGS. |
| **[Database & Architecture](docs/DATABASE_AND_ARCHITECTURE.md)** | Complete reference for all 4 SQLite WAL databases, all 10 Calculated Metrics objects, the 5 `v1_*` public SQL views, and Python/DuckDB read-only examples. |
| **[AI Analyst & Local MCP](docs/AI_ANALYST_AND_MCP.md)** | BYOK LLM setup, 4 bundled Amazon domain skills, all 12 MCP tools, resources, prompts, COGS privacy controls, and Windows/macOS client configs. |
| **[Security & Privacy](docs/SECURITY_AND_PRIVACY.md)** | Complete outbound network allowlist, DPAPI / macOS Keychain encryption, Windows Hello / Touch ID `423 Locked` session lock, 6-gate Ads safety, and Ed25519 keys. |
| **[Changelog](CHANGELOG.md)** | Release history and per-version improvements. |
| **[Security Policy](SECURITY.md)** | Private Vulnerability Reporting and cryptographic verification keys. |
| **[License & Notices](LICENSE)** | Freeware desktop EULA, MIT public scripts/docs license, Amazon non-affiliation notice, and [Third-Party Notices](THIRD_PARTY_NOTICES.md). |

---

## Automated Public CI & Independent Verification

Every push, pull request, and published release on this repository is verified automatically by [Public CI, Privacy & Signed Release Verification](.github/workflows/public-ci-and-release-audit.yml):
1. Scans every tracked file and GitHub Release note for leaked credentials, tokens, personal user paths, or forbidden database files.
2. Verifies every Markdown documentation link recursively across the repository.
3. Cryptographically verifies the signed `feeds/seller_fyi.json` feed and all official Amazon URLs.
4. Downloads the live `latest.json` manifest and verifies the published desktop binary's **Tauri v2 Ed25519** signature against public key `A664F0F430167A29`.

*Amazon Seller Agent is an independent desktop application and is not affiliated with or endorsed by Amazon.com, Inc. Source code is developed in a private repository; this public repository hosts signed desktop releases, release manifests, signed policy feeds, documentation, issue tracking, and public verification CI.*

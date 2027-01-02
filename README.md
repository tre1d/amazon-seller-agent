# Amazon Seller Agent

[![Latest Release](https://img.shields.io/github/v/release/tre1d/amazon-seller-agent?display_name=tag&label=Latest%20Release&color=1f6feb)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Public CI, Privacy & Signature Audit](https://img.shields.io/github/actions/workflow/status/tre1d/amazon-seller-agent/public-ci-and-release-audit.yml?label=Privacy%20%26%20Signature%20CI)](https://github.com/tre1d/amazon-seller-agent/actions/workflows/public-ci-and-release-audit.yml)
[![Platforms](https://img.shields.io/badge/Platforms-Windows%20x64%20%7C%20macOS-0078D6)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Architecture](https://img.shields.io/badge/Storage-100%25%20Local%20SQLite%20WAL-2ea043)](docs/DATABASE_AND_ARCHITECTURE.md)
[![License](https://img.shields.io/badge/License-Freeware%20App%20%2B%20MIT%20Docs-6e7681)](LICENSE)

**Free, private Windows & macOS desktop app for Amazon sellers — own 100% of your store data permanently on your own computer.**

Amazon Seller Agent downloads all of your **Seller Central (SP-API)** and **Amazon Advertising** history across **23 global marketplaces** into an open, uninstall-proof 5-database local SQLite warehouse, audits true SKU net profit, probabilistic inventory runway, 13-week working-capital cash flow, FBA reimbursement cliffs, and Cubiscan fee drift, reconciles verified Amazon Inbox notices, enforces deterministic PPC Optimizer v2 safety guardrails on every Ads action, and lets you plug in your own BYOK AI assistant or external stateless MCP agent — with **zero monthly SaaS subscription** and **zero cloud middleman**.

---

## Download & Install

| Platform | Installer | Bundled Runtime | Security & Auto-Updates |
|---|---|---|---|
| **Windows 10 / 11 (x64)** | [Download Latest Windows Installer (`*-setup.exe`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled isolated Python 3.13 + auto Edge WebView2 bootstrapper | Windows DPAPI vault · Windows Hello + scrypt passphrase lock · Native OS tray notifications · Signed Ed25519 updates |
| **macOS (Apple Silicon & Intel)** | [Download Latest macOS Release (`*.dmg` / `*.app.tar.gz`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled Python 3.13 (`python-build-standalone`, SHA-256 verified) + native WKWebView | macOS Login Keychain + EtM vault · Touch ID + scrypt passphrase lock · Native OS notifications · Signed Ed25519 updates |

> **Honest note on first-run OS warnings (SmartScreen / Gatekeeper):** All in-app updates and manual installer downloads are cryptographically verified with **Tauri v2 Ed25519** (`A664F0F430167A29`), and every release is audited publicly by GitHub Actions. Because this free desktop app does not yet carry a paid Windows Authenticode EV or Apple Developer ID certificate, Windows SmartScreen or macOS Gatekeeper may display an unrecognized-publisher prompt on first launch. See [Security, Privacy & Verification](docs/SECURITY_AND_PRIVACY.md) for verification instructions and exact SHA-256 checks.

---

## Product Tour (100% Synthetic Demo Store)

### Executive Overview Cockpit, Morning Pulse & Payout Risk Telemetry
Track Ordered Sales, 60-Second Morning Pulse (with Dual-Mode Ledger Truth, live Settlement Cash & Payout Risk pill, and FX Spread audit), True Net Profit (Post-COGS), Advertising Spend, Physical Stock (FBA + AWD), Returns & Featured Offer, and Recoverable FBA Claims across native country stores or FX-converted rollups — with Prior Period comparison, native OS toast notifications, and instant `Ctrl+K` Command Search.

![Overview Cockpit — Executive KPI Strip and Interactive Multi-Metric Chart](docs/assets/overview-cockpit.png)

### Payout Visor, Cash-vs-Accrual Bridge & Executive P&L
Forecast your upcoming Amazon biweekly settlement transfer (Expected vs. Conservative), track DD+7 deferred-fund release schedules, project 1st-of-month Ads invoice & recurring fee sweeps (`Next Cycle Watch`), receive automatic desktop OS alerts if a negative payout (credit-card charge risk) is approaching, and reconcile Accrued Net Proceeds against Actual Cash Transferred.

![Monitor Profitability — Payout Visor and Settlement Forecast](docs/assets/profitability-payout-visor.png)

### End-of-Month (EOM) Inventory Snapshots & Accountant Valuation
Freeze deduplicated FBA + AWD physical stock counts in your marketplace local timezone, reconcile closed months against Amazon's monthly FBA Ledger, dynamically join effective-dated Landed COGS from `internal_accounting.sqlite3` without ever mixing private costs into raw Amazon truth, and export a 28-column Accountant Valuation CSV.

![Monitor Inventory — End-of-Month Inventory Snapshots and Valuation](docs/assets/inventory-eom-snapshots.png)

### FBA Reimbursements, 2026 Fee Defense & Cubiscan Audits
Cross-check FBA Ledger Detail, Customer Returns, Retrocharges, Paid Reimbursements, and FBA Fee Previews to catch 60-day FC lost/damaged cliffs (EXW sourcing basis), Day 45–120 Refund-Without-Return claims, and unilateral Cubiscan dimension/fee jumps (net of Q4 peak, fuel surcharges, and `< $10` Low-Price FBA promos) — with Before/After dimension proof, inline Seller Central filing steps, 1-click Claim Packet CSV export, and interactive 2026 Fee-Cliff Simulator.

![Monitor Fees & Claims — FBA Reimbursement Cliffs and Cubiscan Fee Drift](docs/assets/fees-and-claims.png)

### Listing Snapshots, Revision History & 5-Pillar Quality Audit
Pin Golden Copy baselines, track field-level catalog change history (`listing_revision_history`), and run a deterministic `0–100` 5-Pillar Listing Quality Audit (Compliance & Attributes, Media & Visuals, Rufus / COSMO Readiness, Search Funnel, and Return & Voice Alignment) with zero LLM token cost and 1-click guided Action Queue staging.

![Monitor Listings & Health — Listing Snapshot Diff and 5-Pillar Quality Audit Drawer](docs/assets/listing-quality-audit.png)

### Safe, Human-Approved Action Queue (`Amazon Data` vs `Amazon + COGS`)
Nothing writes to Amazon automatically. Proposals from deterministic audits, the Listing Quality Audit, the built-in concurrent multi-chat AI Assistant, or external MCP agents flow into one unified **Actions** workspace validated by deterministic **Safety Limits** (`Target ACoS`, `Max CPC`, `Max Daily Budget`, zero-order click floor, Protected Exact Terms, Own-ASIN shield, stock cover, AUTO bid lock, and Promo Calendar freezes) — with 1-click live apply, read-back verification, `EXECUTION_UNCERTAIN` recovery, 7d/14d **Outcomes & ROI** attribution, and 1-click revert.

![Actions — Safety-Gated PPC & Business Action Queue](docs/assets/action-queue.png)

---

## Core Capabilities

### 1. Download & Preserve All Available Store History Permanently
Amazon APIs delete older Ads and Seller Central history after rolling lookback windows (60–95 days to 24 months). Amazon Seller Agent pulls **`168` pullable endpoints (`232` cataloged surfaces across 15 categories, including Unified Ads Reporting v1)** automatically under your saved Sync Plan — pulling oldest expiring windows first — and stores raw records untouched forever in an uninstall-proof local folder (`%LOCALAPPDATA%\AmazonSellerAgentData\data\` on Windows; `~/Library/Application Support/Amazon Seller Agent/data/` on macOS) with automatic **Pre-Upgrade encrypted backups**:

| Domain | Included Amazon Data |
|---|---|
| **Sales, Traffic & Featured Offer** | Daily store sales, units, sessions, conversion rate, browser/mobile split, and page-view-weighted Featured Offer share |
| **Settlements, Fees & Economics** | Payouts, v2024 financial transactions, refunds, retrocharges, referral/FBA/storage fees, recurring account charges, and SKU-level net proceeds |
| **Inventory & Warehouse Ledger** | FBA & AWD snapshots, inbound working/shipped/receiving breakdown, monthly ledger summaries, and event-level FBA Ledger adjustments |
| **Returns, Claims & Fee Previews** | Customer return lines, damage/defect dispositions, paid FBA reimbursements, and historical FBA Fee Preview dimensions, weights, and announced future fees |
| **Brand Analytics** | Search Query Performance (SQP), Search Catalog Performance (SCP), Search Terms, Market Basket, and Repeat Purchase reports |
| **Advertising (SP / SB / SD & AMC)** | Sponsored Products, Brands & Display campaigns, ad groups, targets, placements, hourly dayparting, cross-sell halo, daily search terms, plus Zero-AWS `$0` Self-Serve Amazon Marketing Cloud templates |
| **Global Marketplaces** | All **23 Amazon marketplaces** (`NA`, `EU`, `FE`) in native currency plus FX-converted regional & global rollups |

- **Honest Retention, Format-Drift & Coverage Visibility:** Distinguishes **Downloaded (Still on Amazon)** vs. **Downloaded (Expired on Amazon)** vs. **Left to Download** vs. **Awaiting Publish** vs. **Expired (Unavailable)**, tracks schema evolution & report header/type drift across both dynamic `ext_*` and typed `fact_*` tables (`_schema_changelog` + proactive Store Notifications), and keeps anything downloaded before Amazon's cutoff archived locally forever.
- **Open SQLite Warehouse — Zero Lock-In:** Query your immutable raw warehouse (`warehouse.sqlite3`) or deterministic **Derived Metrics** (`analytics.sqlite3`) read-only (`?mode=ro`) in **Excel, Power BI, DuckDB, DBeaver, Python, or custom dashboards** while the app is syncing.

### 2. Streamlined Monitoring Suite (5 Screens), Top-Level Actions & Verified Seller Inbox
- **Overview & Store Health:** Executive 6-card KPI cockpit with clickable 1-line top-exception badges across all 5 store domains, **Morning Pulse (Latest Complete Day)**, interactive multi-metric sales bar chart, and an on-demand **Store Health Check** drawer.
- **Profitability:** Top-level 5-tab subnav (`SKU P&L`, `Recurring Charges`, `Settlement Payouts`, `Annual / YoY`, `By Marketplace`), **Executive P&L Statement** with embedded **Revenue Mix** & **Daily Trend**, live **Amazon Payments Balance** (`Total / Available / Deferred`), **Next Payout Forecast (Payout Visor)** with DD+7 deferred release mapping, `Next Cycle Watch`, bank trace details & automatic **Negative Payout / Credit-Card Charge Alarms**, SKU P&L with optional **Parent-ASIN rollup**, dedicated `Refunds` & `Margin (%)` columns, and clean separation of pure Amazon Economics (`Amazon Data`) from post-COGS + pro-rata monthly OpEx True Net Profit (`Amazon + COGS`).
- **Inventory:** 9-state Inventory Runway engine with AWD-to-FBA in-transit overlap deduplication, **End-of-Month (EOM) & Manual Inventory Snapshots** with marketplace-local cutoff auditing & 28-column Accountant CSV export, FBA Storage Utilization Ratio (SUR) & Low-Inventory-Level fee exemption badges, FBA `366–455d` / `456+` aged surcharge (`AIS`), Inbound Receiving Tracker, Restock & Removal recommendations, optional **Parent-ASIN rollup**, dual-lane Replenishment Planner (AWD-to-FBA Transfers vs. Factory POs), expandable **13-Week Working-Capital Cash-Flow Curve & Weekly Breakdown Table** driven by per-supplier payment terms (`Deposit % / BOL %`), and Return on Working Capital (ROWC %).
- **Advertising:** Compact 2-row campaign & portfolio controls with clickable **Target ACoS / Max CPC** & **Promo** links straight to **Settings → Safety Limits**, expandable **Ad Groups & SKUs** breakdowns, Search Terms lag badges, wasted zero-order search terms, **Search Funnel (SQP × PPC)**, **N-Gram Bleeder Radar** with blast-radius preview, **Rufus conversational prompt tracker**, hourly Dayparting, `AUTO_FOR_SALES` ("Up & Down") alerts, cross-sell halo attribution, and **Zero-AWS Self-Serve AMC (`$0` Tier)**.
- **Fees & Claims:** FBA Reimbursement cliffs (`60d` FC Lost/Damaged, `45–120d` Refund-Without-Return, Mar 2025 EXW sourcing-cost under-valuations), **Size & Fee Overcharges** 2-step 90-day Cubiscan Dispute Workflow (`20/mo` quota, `2-in-60d` cooldown, Before/After dimension proof, promo/fuel-surcharge filtering, and inline Seller Central filing steps), longitudinal Rate History, Paid & Credits ledger, and interactive **Fee Simulator**.
- **Listings & Health:** Per-ASIN return & unsellable defect attribution, **Brand Analytics SQP** cross-linked with Advertising Search Funnel, **Listing Guard & Search Quality** (**Golden Copy Catalog Diff Watchdog**, **Listing Snapshots, Field Revision History & 5-Pillar Quality Audit `0–100`**, **COSMO 15-Relation scorer**, 7-locale NFC backend keyword byte linter, and local `<canvas>` Main-Image QA), **Variation Review-Split Watchdog**, **Account Health & Hijackers**, **Amazon Web Only** Seller Central deep-link strips, and **China SAT Decree 810 (PN15)** tracking linked directly to **Inbox → Compliance Archive**.
- **Seller Inbox (`Verified Mail` | `Compliance Archive`):** Strictly read-only **IMAPS TLS (`:993`)** or **OAuth2 PKCE** (Microsoft Graph / Gmail with local loopback listener) plus manual `.eml` / PDF drag-and-drop, SPF/DKIM/DMARC sender authentication, isolated `email_quarantine.sqlite3` storage (never exposed to AI SQL), live expiring-link countdown badges (`Xd left` / `CRITICAL`), and deterministic warehouse reconciliation (`Promised · Not Paid`, Case IDs, Order IDs, SAT 810 PDFs).

### 3. Signed Amazon Policy & API Changelog Feed (`Amazon News`)
Stay ahead of Amazon SP-API deprecations, Ads API releases, and fee/policy changes via a daily **Ed25519-signed CDN feed** (`feeds/seller_fyi.json`) filtered locally to your connected regions and store capabilities — with zero `api.github.com` rate limits and clean offline caching.

### 4. Concurrent Multi-Chat BYOK AI Assistant + Opt-In Stateless Local MCP Server (`18` Tools)
- **Bring Your Own Key:** Use **OpenAI**, **Google Gemini**, **Anthropic Claude**, or **Local / OpenAI-Compatible** models (Ollama, LM Studio, vLLM) with a persistent **Chat List sidebar**, **true parallel background chats**, per-chat Stop buttons, SQL-verified interactive SVG charts, Turn Finder, and editable starter prompts.
- **Connect External AI Agents (Opt-In Stateless Local MCP `2025-11-25` / `2026-07-28`):** Connect Claude Desktop, Cursor, Gemini CLI, or custom agent harnesses over localhost HTTP (`127.0.0.1:3029/mcp`) or packaged Stdio — protected by a 256-bit OS-vaulted Bearer token, a default-OFF private COGS privacy gate (`mcp_expose_cogs`), fail-closed Session Lock enforcement, and zero direct Amazon write tools.
- **Store Readiness Gate (`S0–S6`) & 6 Bundled Domain Skills:** Prevents both built-in and external agents from guessing when your store is unconnected, syncing, or missing domains.

---

## Connecting Your Store

| Method | Status | Details |
|---|---|---|
| **Sign in with Amazon (1-Click OAuth via Amazon Appstore)** | **Coming Soon** *(Pending Amazon Appstore Approval)* | Reserved visually in **Settings → Amazon → Accounts & API** so shop owners will be able to authorize Seller Central & Ads in one click with zero developer keys once approved. |
| **Direct Amazon API Keys (SP-API & Ads API)** | **Available Now** | Connect immediately via **Settings → Amazon → Accounts & API → + Add Connection** using your own Seller Central / Amazon Ads LWA credentials. Encrypted locally via **Windows DPAPI** or **macOS Login Keychain** and sent strictly to Amazon's official API endpoints. |

---

## 5-Database Open SQLite Architecture

```mermaid
flowchart LR
    AMZ["Amazon SP-API & Ads API\n(23 Marketplaces · NA / EU / FE)"] -->|Immutable Raw Sync| BRONZE["warehouse.sqlite3\n(Raw Amazon Truth\n+ 5 v1_* SQL Views)"]
    COGS["Optional Private Finance\nEffective-Dated Product Costs, Suppliers & Expenses"] -->|Read-Only Join| GOLD
    BRONZE -->|Offline Deterministic Rebuild\n0 Amazon API Calls| GOLD["analytics.sqlite3\n(18 Derived Metrics\n17 Tables + 1 Compat View)"]
    GOLD --> UI["Desktop UI · Monitor, Actions\n& Concurrent BYOK Assistant"]
    GOLD --> MCP["Opt-In Stateless Local MCP\n(127.0.0.1 · 18 Tools · COGS & Lock Gates)"]
    UI <--> STATE["agent_state.sqlite3\n(Preferences · Safety Limits · Action Queue · Activity Log · Chats)"]
    COGS -.->|Isolated DB| ACCT["internal_accounting.sqlite3\n(Private Product Costs, Suppliers & Monthly Expenses)"]
    MAIL["Read-Only Seller Inbox\n(IMAPS / OAuth2 PKCE / .EML)"] -.->|Quarantined & Blocked from AI SQL| QUAR["email_quarantine.sqlite3\n(SPF/DKIM/DMARC Verified Mail & Reconciliation)"]
```

---

## Documentation

| Guide | What It Covers |
|---|---|
| **[Getting Started](docs/GETTING_STARTED.md)** | Installing on Windows or macOS, connecting SP-API & Ads API, configuring your Sync Plan & Schedule, setting Safety Limits, attaching Product Costs & Monthly Expenses, and enabling Session Lock & Desktop Notifications. |
| **[Database & Architecture](docs/DATABASE_AND_ARCHITECTURE.md)** | Complete reference for all 5 SQLite WAL databases, all 18 Derived Metrics objects (`formula_version 2026.26.0`), the 5 `v1_*` public SQL views, uninstall-proof Windows storage, encrypted daily + pre-upgrade backups, and Python/DuckDB read-only examples. |
| **[AI Assistant & Local MCP](docs/AI_ANALYST_AND_MCP.md)** | Concurrent BYOK multi-chat setup, 6 bundled Amazon domain skills, all 18 MCP tools, saved report resources, 8+ prompts, COGS privacy & lock gates, and exact packaged Windows/macOS Stdio & HTTP configs. |
| **[Security & Privacy](docs/SECURITY_AND_PRIVACY.md)** | Complete outbound network allowlist, DPAPI / macOS Keychain encryption, BitLocker / FileVault posture, fail-closed OS + scrypt passphrase `423 Locked` session lock, 18-month DPP retention, Email quarantine, and Ed25519 keys. |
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

# Amazon Seller Agent

[![Latest Release](https://img.shields.io/github/v/release/tre1d/amazon-seller-agent?display_name=tag&label=Latest%20Release&color=1f6feb)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Public CI, Privacy & Signature Audit](https://github.com/tre1d/amazon-seller-agent/actions/workflows/public-ci-and-release-audit.yml/badge.svg)](https://github.com/tre1d/amazon-seller-agent/actions/workflows/public-ci-and-release-audit.yml)
[![Platform](https://img.shields.io/badge/Platform-Windows%20x64-0078D6)](https://github.com/tre1d/amazon-seller-agent/releases/latest)
[![Architecture](https://img.shields.io/badge/Storage-100%25%20Local%20SQLite%20WAL-2ea043)](docs/DATABASE_AND_ARCHITECTURE.md)

**A local-first desktop Command Center, Open SQLite Data Warehouse, Monitoring Hub, Deterministic PPC Guardrail Engine, and BYOK AI / Local MCP Agent for Amazon Sellers.**

Download all of your Seller Central (SP-API) and Amazon Advertising API data into your own machine across **23 global marketplaces** — with zero cloud subscription, zero third-party data lock-in, full offline SQLite read access for your own BI tools or custom scripts, and safe human-approved ad & operational recommendations.

---

## Download & Install

| Platform | Installer | Runtime Included | Auto-Updates |
|---|---|---|---|
| **Windows 10 / 11 (x64)** | [Download Latest Installer (`*-setup.exe`)](https://github.com/tre1d/amazon-seller-agent/releases/latest) | Bundled Python 3.13 + auto Edge WebView2 bootstrapper | Cryptographically signed (Ed25519) in-app updates — zero GitHub login required |

> **Zero external dependencies:** The Windows NSIS installer bundles an isolated Embedded Python 3.13 runtime (`~12.3 MB` total installer) and automatically installs Microsoft Edge WebView2 if missing. Your databases stay inside your app data directory and survive in-place updates cleanly.

---

## Core Capabilities

- **Complete Local Amazon Data Warehouse (`154+` Pullable Endpoints · `218+` Cataloged Surfaces):**
  Ingests Sales & Traffic, SKU Economics, Settlements & Financial Transactions, FBA & AWD Inventory, FBA Ledger & Reimbursements, Customer Returns, Brand Analytics (SQP / SCP / Market Basket / Repeat Purchase), Sponsored Products / Brands / Display entities & daily reports, and automatic `ext_*` schema evolution for newly released Amazon reports.
- **23 Global Amazon Marketplaces (`NA`, `EU`, `FE`):**
  Single-marketplace native-currency precision plus Region & Global FX-converted rollups. Automatically tracks rolling API retention windows (**Available on Amazon** vs **Expired Off Amazon**) so historical data synced before Amazon's lookback cutoff is preserved permanently on disk.
- **Dedicated Monitoring Hub (5 Operational Screens):**
  - **Sales & Profitability:** Daily/SKU P&L waterfall (Pre-COGS Amazon Net Proceeds & optional Post-COGS True Net Profit), settlement payouts, Annual/YoY trends, and By-Marketplace rollup comparison.
  - **Inventory & Cover:** Deduplicated FBA + AWD stock runway with observed-days velocity, `<7d` Critical / `<14d` Low alerts, AWD-to-FBA replenishment flags, and overstock detection.
  - **Advertising & PPC:** Search-term bleeders, campaign bidding-strategy flags (`Dynamic Bids – Up & Down`), placement breakdowns, cross-sell halo attribution, and deterministic PPC optimizer.
  - **FBA Reimbursements:** 60-day FC Lost/Damaged claim cliff audit, Day 45–120 Refund-Without-Return anti-join, paid reimbursement history, and 1-click Seller Central Claim Packet CSV export.
  - **Returns & Listing Health:** Featured Offer (Buy Box) win rate & browser/mobile traffic, strict per-ASIN return/damage defect attribution, and Brand Analytics Search Query Performance (SQP) funnel.
- **Deterministic PPC Guardrails & Human-in-the-Loop Live Execution:**
  Every suggested bid change, budget update, pause, positive Exact graduation, or negative exact keyword passes a 6-gate deterministic safety kernel (Target ACoS, Max CPC ceiling, statistical binomial zero-order click floor, protected brand terms, FBA+AWD stock cover, Promo Window freeze, and 72-hour expiration). Nothing writes to Amazon automatically — you review, approve, apply live, or 1-click revert from **Action Queue** with a full immutable **Audit Log**.
- **Built-In BYOK AI Analyst + Opt-In Local MCP Server (v2):**
  Bring your own API key (**OpenAI**, **Google Gemini**, **Anthropic Claude**, or any **OpenAI-Compatible / Local** endpoint) — or connect an external MCP agent (Claude Desktop, Cursor, or custom agent harnesses) over local Streamable HTTP (`127.0.0.1:3029/mcp`) or Stdio. Both built-in and external agents share a deterministic **Store Readiness Gate (`S0–S6`)** and versioned **Bundled Amazon Domain Skills** so agents never hallucinate diagnoses on missing or partially synced data.

---

## 4-Database Open SQLite Architecture

All databases live locally in SQLite WAL mode so external tools (Python, DuckDB, DBeaver, Power BI, custom frontends) can read your data concurrently via `?mode=ro` without locking the desktop app:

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
| **[Getting Started](docs/GETTING_STARTED.md)** | Installing the desktop app, connecting Seller Central & Ads API keys, running your first backfill, confirming safety limits, and understanding `StoreReadiness` stages (`S0–S6`). |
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

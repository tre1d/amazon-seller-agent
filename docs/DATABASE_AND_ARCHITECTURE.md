# Open 5-Database Architecture & SQL Reference

Amazon Seller Agent separates raw downloaded Amazon data from **Derived Metrics**, private product costs & monthly expenses, operational state, and quarantined Seller Inbox mail across **five isolated local SQLite WAL databases**.

Default storage folders (decoupled from application install directories for reinstall/uninstall immunity, configurable in **Settings → Storage & Backups**):
- **Windows:** `%LOCALAPPDATA%\AmazonSellerAgentData\data\` *(upgrades from pre-v3.0.0 installs automatically migrate existing databases, vault, backups, and compliance files on first launch)*
- **macOS:** `~/Library/Application Support/Amazon Seller Agent/data/`

| # | Database File | Layer | Ownership & Mutability | Safe for External BI Tools? |
|---|---|---|---|---|
| 1 | `warehouse.sqlite3` | **Raw Amazon Truth (Bronze)** | 100% immutable data downloaded verbatim from Amazon SP-API & Ads API across 168 pullable endpoints (`232` cataloged surfaces), plus local pure-Amazon audit snapshots (`fact_inventory_eom_snapshot`, `listing_revision_history` — zero private COGS stored). Never altered by metric formula changes. | **Yes** — open read-only (`?mode=ro`) |
| 2 | `analytics.sqlite3` | **Derived Metrics (Gold)** | **18 governed semantic objects** (17 tables + 1 compatibility `VIEW`, `formula_version 2026.26.0`), rebuilt deterministically offline in milliseconds (`0` Amazon API calls) via atomic shadow-table swaps. | **Yes** — open read-only (`?mode=ro`) |
| 3 | `internal_accounting.sqlite3` | **Private Finance (Module 2)** | Effective-dated SKU Product Costs / landed COGS (factory, freight, duty, 3PL, optional EXW IDR cost), supplier lead times / MOQs / payment terms (`Deposit % / BOL %`), and Monthly Expenses (off-Amazon OpEx). | **Yes (local owner)** — blocked on MCP by default |
| 4 | `agent_state.sqlite3` | **Operational Control Plane** | Preferences, Sync Plans, queue history, Store Notifications, Action Queue proposals, Safety Limits, Promo Calendar windows, Golden Copy catalog baselines, Cubiscan dispute log, SAT PN15 PDF reconciliations, Activity Log, Amazon News cache, Chats, and Prompts. | Internal app state (read-only inspection supported) |
| 5 | `email_quarantine.sqlite3` | **Isolated Seller Inbox Quarantine** | Read-only synced Amazon emails (SPF/DKIM/DMARC verdicts, extracted Case/Order/Reimbursement facts, allowlisted Seller Central portal links, warehouse reconciliation status). Strictly blocked from AI SQL sandboxes to prevent indirect prompt injection. | Isolated security boundary (local owner only) |

---

## Derived Metrics Layer (`analytics.sqlite3` — 18 Objects)

Query **Derived Metrics** tables first for consistent, reconciled metrics shared across **Overview**, **Monitor**, **Actions**, the built-in **Assistant**, and the Local MCP Server:

| # | Object | Kind | Domain | Grain | Purpose |
|---|---|---|---|---|---|
| 1 | `gold_amz_sku_economics_day` | Table | `Amazon Data` | `marketplace × date × sku` | Pure Amazon ledger per SKU/day (gross sales, `vat_tax_amount`, `net_sales_ex_vat`, refunds, referral/FBA/storage fees, ad spend, Amazon net proceeds) with ZERO private COGS/OpEx |
| 2 | `gold_biz_sku_profitability_day` | Table | `Amazon + COGS` | `marketplace × date × sku` | True business profitability joining Amazon economics with effective-dated landed COGS (damaged-return weighted), VAT-exclusive net revenue on EU/UK/JP/AU, FX conversion, pro-rata OpEx allocation, CM2, and break-even TACoS % |
| 3 | `gold_sku_profitability_day` | `VIEW` | `Amazon + COGS` | `marketplace × date × sku` | Zero-duplication compatibility `VIEW` aliasing `gold_biz_sku_profitability_day` |
| 4 | `gold_asin_return_defects` | Table | `Amazon Data` | `marketplace × country × asin` | Strictly per-ASIN shipped units, 4 non-conflated return/refund VoC columns (`return_events`, `returned_units`, `refunded_units`, `financial_refund_dollars`), damaged/defective share %, return rate %, and top customer return reasons |
| 5 | `gold_inventory_runway` | Table | `Amazon Data` | `marketplace × sku` | Pure-Amazon deduplicated FBA + AWD stock joined against stockout-censored 30d/90d velocity and Track A FBA safety stock (zero private supplier lead times) |
| 6 | `gold_biz_inventory_restock` | Table | `Amazon + COGS` | `marketplace × sku` | Private business replenishment planner combining supplier lead times, MOQs, damped seasonality, and probabilistic Track B Factory PO reorder points (blocked from MCP when COGS exposure is OFF) |
| 7 | `gold_ppc_keyword_efficiency` | Table | `Amazon Data` | `marketplace × search_term × campaign` | Trailing 30d impressions, clicks, spend, orders, ACoS %, CVR %, CPC, zero-order waste, and deterministic action flags |
| 8 | `gold_fba_reimbursement_audit` | Table | `Amazon + COGS` | `marketplace × claim_id` | 60-day FC lost/damaged claims (EXW basis), Day 45–120 Refund-Without-Return claims (Net Proceeds basis), and Mar 2025 sourcing-cost under-valuations |
| 9 | `gold_amz_fee_drift` | Table | `Amazon Data` | `marketplace × sku` | Unilateral FBA fulfillment fee jumps & Cubiscan dimension/size-tier changes on pure single-unit shipments, net of Q4 peak surcharges |
| 10 | `gold_amz_fee_drift_orders` | Table | `Amazon Data` | `marketplace × sku × order_id` | Trailing-90d single-unit Order IDs affected by FBA/Cubiscan overcharges with per-order net-of-peak delta, expiry countdown, and prior-claim deduplication |
| 11 | `gold_amz_fee_structure_history` | Table | `Amazon Data` | `marketplace × sku × period_month` | Monthly longitudinal record of FBA fee, upcoming announced future fee, effective referral %, volume, measured Cubiscan dimensions/weight, size tier, and storage/SUS rates |
| 12 | `gold_amz_fee_change_events` | Table | `Amazon Data` | `event_id` | Chronological change log splitting Amazon general announcements, seasonal peaks, and product-specific Cubiscan/category/storage shifts |
| 13 | `gold_amz_special_events` | Table | `Amazon Data` | `marketplace × event_id` | Non-routine Amazon ledger events: compensations, reimbursement clawbacks, high-return-rate fees, aged storage surcharges, disposals, and chargebacks |
| 14 | `gold_amz_recurring_charges` | Table | `Amazon Data` | `marketplace × charge_id` | Recurring FBA/AWD/Aged storage, AWD transport/handling, Professional Subscription, and account-level program fees with non-double-counting SKU Economics flags |
| 15 | `gold_sqp_funnel` | Table | `Amazon Data` | `marketplace × period × asin × search_query` | Brand Analytics Search Query Performance funnel share metrics (impressions, clicks, cart adds, purchases) |
| 16 | `gold_amz_sqp_ppc_funnel` | Table | `Amazon Data` | `marketplace × period × asin × search_query` | Unified SQP × PPC funnel indices (CTR/CVR/Cart-to-Buy/Price advantage, 1-day delivery share, 2-week organic decay) joined with 30d Ads spend & stock cover |
| 17 | `gold_amz_action_outcomes` | Table | `Amazon Data` | `audit_id × window_days (7, 14)` | Governed 7d & 14d post-action Ads impact audit (Washout Day 0 excluded, attribution maturity, promo/overlap/stockout confounders, 7-state verdict, rollback advisories) |
| 18 | `gold_biz_action_outcomes` | Table | `Amazon + COGS` | `audit_id × window_days (7, 14)` | Joins post-action Ads impact outcomes with effective-dated break-even ACoS and COGS coverage to estimate incremental net contribution profit delta |

> Every Derived Metrics row carries a `formula_version` stamp (`2026.26.0`), and `_analytics_manifest` tracks the exact rebuild timestamp and duration. You can rebuild `analytics.sqlite3` offline at any time in **Data & Sync → Metrics & SQL → Derived Metrics → Recalculate Metrics (Offline)** (`0` Amazon API calls).

---

## Encrypted Rolling Daily & Pre-Upgrade Local Backups (`backups/*.enc`)

Once per UTC day (and on demand via **Settings → Storage & Backups → Backup Now**, plus automatically before every version upgrade as `pre-upgrade-v<from>-to-v<to>-YYYYMMDD-HHMMSS.enc`), Amazon Seller Agent takes a crash-safe SQLite snapshot of `warehouse.sqlite3`, `agent_state.sqlite3`, `internal_accounting.sqlite3`, and `email_quarantine.sqlite3`, compresses them with a SHA-256 manifest, and encrypts the archive using vectorized authenticated HMAC-SHA256-CTR Encrypt-then-MAC (`AMZKC1`) with a key stored in your OS vault (Windows DPAPI or macOS Keychain). The newest 7 daily backups and 3 pre-upgrade backups are retained independently, and every restore or startup `PRAGMA quick_check` auto-recovery verifies MAC authenticity, per-database SHA-256 checksums, and SQLite integrity before replacing active files.

---

## Stable Public SQL Views & Dictionary (`warehouse.sqlite3`)

Raw tables store currency in integer micro-units (`*_micros` where `1.00 = 1_000_000`) and percentages in basis points (`*_bps` where `100% = 10000`) to avoid floating-point rounding drift.

For external BI tools and ad-hoc scripts, `warehouse.sqlite3` provides **5 decimal `v1_*` public SQL views**:
- `v1_daily_store_sales`
- `v1_daily_sku_economics`
- `v1_daily_asin_performance`
- `v1_inventory_snapshots`
- `v1_ads_campaign_daily`

In addition, **6 metadata tables** self-document the entire warehouse, format-drift fingerprints, and automatic schema evolution:
- `_warehouse_tables` — all 232 cataloged surfaces (168 pullable), categories, grains, and retention windows
- `_warehouse_columns` — column dictionary across core and auto-evolved `ext_*` tables
- `_warehouse_freshness` — per-table latest sync timestamps and date bounds
- `_schema_changelog` — audit trail whenever Amazon adds, renames, drops, or changes field types across `ext_*` and typed `fact_*` tables
- `_table_format_fingerprints` — baseline header/key snapshots for fixed typed `fact_*` reports powering `TYPED_HEADER_ADDED` / `TYPED_HEADER_REMOVED` drift detection and `SCHEMA_FORMAT_DRIFT` Store Notifications
- `_upstream_api_catalog` — cached snapshot of upstream Amazon SP-API / Ads schema scans

---

## Querying Read-Only from External Tools

Because all five databases run in SQLite **WAL (Write-Ahead Logging)** mode, external tools can query live while Amazon Seller Agent is open and syncing — always connect with read-only mode (`?mode=ro`) so you never contend for write locks.

### Python Example (Windows & macOS)
```python
import os
import platform
import sqlite3
from pathlib import Path

if platform.system() == "Darwin":
    data_dir = Path.home() / "Library" / "Application Support" / "Amazon Seller Agent" / "data"
else:
    data_dir = Path(os.environ["LOCALAPPDATA"]) / "AmazonSellerAgentData" / "data"

analytics_db = data_dir / "analytics.sqlite3"
conn = sqlite3.connect(analytics_db.resolve().as_uri() + "?mode=ro", uri=True)
conn.row_factory = sqlite3.Row

rows = conn.execute("""
    SELECT sku, fba_fulfillable, awd_distributable,
           ROUND(fba_cover_days, 1) AS fba_days, reorder_urgency
    FROM gold_inventory_runway
    WHERE marketplace_id = 'ATVPDKIKX0DER'
    ORDER BY fba_cover_days ASC
    LIMIT 15
""").fetchall()

for r in rows:
    print(dict(r))
```

### DuckDB Example
```sql
INSTALL sqlite;
LOAD sqlite;
ATTACH 'analytics.sqlite3' AS amz_calc (TYPE SQLITE, READ_ONLY);

SELECT sku,
       ROUND(SUM(gross_sales), 2) AS sales,
       ROUND(SUM(amazon_net_proceeds), 2) AS amz_proceeds,
       ROUND(SUM(net_profit), 2) AS true_net_profit
FROM amz_calc.gold_biz_sku_profitability_day
WHERE marketplace_id = 'ATVPDKIKX0DER'
GROUP BY sku
ORDER BY sales DESC;
```

### Query Best Practices
1. **Always scope by `marketplace_id`** for native-currency analysis — never sum `USD`, `CAD`, `EUR`, and `JPY` rows directly without FX conversion.
2. **Keep pure Amazon vs. business profit clear:** Use `gold_amz_sku_economics_day` for pure Amazon P&L (`Amazon Data`) and `gold_biz_sku_profitability_day` (or compatibility view `gold_sku_profitability_day`) when including Landed COGS and pro-rata monthly OpEx (`Amazon + COGS`).
3. **Never write directly to `warehouse.sqlite3` or `analytics.sqlite3`** — treat `warehouse.sqlite3` as immutable raw truth and rebuild `analytics.sqlite3` via the app.

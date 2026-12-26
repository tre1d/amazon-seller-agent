# Open 4-Database Architecture & SQL Reference

Amazon Seller Agent separates raw downloaded Amazon data from derived Calculated Metrics, private accounting costs, and application state across **four isolated local SQLite WAL databases**.

Default storage folders (configurable in **Settings → Storage**):
- **Windows:** `%LOCALAPPDATA%\Amazon Seller Agent\data\`
- **macOS:** `~/Library/Application Support/Amazon Seller Agent/data/`

| # | Database File | Layer | Ownership & Mutability | Safe for External BI Tools? |
|---|---|---|---|---|
| 1 | `warehouse.sqlite3` | **Raw Amazon Truth (Bronze)** | 100% immutable data downloaded verbatim from Amazon SP-API & Ads API. Never altered by metric formula changes. | **Yes** — open read-only (`?mode=ro`) |
| 2 | `analytics.sqlite3` | **Calculated Metrics (Gold)** | 9 governed semantic tables + 1 compatibility `VIEW`, rebuilt deterministically offline in milliseconds (`0` Amazon API calls) via atomic swap. | **Yes** — open read-only (`?mode=ro`) |
| 3 | `internal_accounting.sqlite3` | **Private Finance (Module 2)** | Effective-dated SKU landed COGS (factory, freight, duty, 3PL), supplier lead times/MOQs, and monthly off-Amazon OpEx. | **Yes (local owner)** — blocked on MCP by default |
| 4 | `agent_state.sqlite3` | **Operational Control Plane** | Preferences, sync queue history, Store Notifications, Action Queue proposals, Guardrails, Promo Windows, Compliance Inbox metadata, Audit Log, Chats, and Prompts. | Internal app state (read-only inspection supported) |

---

## Calculated Metrics Layer (`analytics.sqlite3`)

Query **Calculated Metrics** tables first for consistent, reconciled metrics shared across the Monitoring Hub, Overview Cockpit, built-in AI Analyst, and Local MCP Server:

| Object | Kind | Domain | Grain | Key Columns |
|---|---|---|---|---|
| `gold_amz_sku_economics_day` | Table | `AMZ Only` | `marketplace × date × sku` | `units_ordered`, `units_refunded`, `gross_sales`, `refunds`, `referral_fees`, `fba_fees`, `storage_fees`, `ad_spend`, `other_fees`, `amazon_net_proceeds`, `amazon_yield_pct` |
| `gold_biz_sku_profitability_day` | Table | `AMZ + BIZ` | `marketplace × date × sku` | All Amazon columns + `unit_landed_cogs`, `total_landed_cogs`, `cogs_matched`, `contribution_profit`, `contribution_margin_pct`, `breakeven_acos_pct`, `allocated_opex`, `net_profit` |
| `gold_sku_profitability_day` | `VIEW` | `AMZ + BIZ` | `marketplace × date × sku` | Zero-duplication compatibility `VIEW` over `gold_biz_sku_profitability_day` |
| `gold_inventory_runway` | Table | `AMZ + BIZ` | `marketplace × sku` | `fba_fulfillable`, `fba_reserved`, `fba_unfulfillable`, `awd_onhand`, `awd_distributable`, `total_combined_units`, `daily_velocity`, `fba_cover_days`, `combined_cover_days`, `reorder_urgency` |
| `gold_ppc_keyword_efficiency` | Table | `AMZ Only` | `marketplace × campaign × ad_group × search_term` | `impressions_30d`, `clicks_30d`, `spend_30d`, `orders_30d`, `sales_30d`, `acos_pct`, `cvr_pct`, `cpc`, `zero_order_spend`, `suggested_action` |
| `gold_fba_reimbursement_audit` | Table | `AMZ + BIZ` | `marketplace × claim_id` | `claim_category`, `sku`, `fnsku`, `asin`, `order_or_ref_id`, `days_to_expiry`, `claim_status`, `unreconciled_units`, `estimated_recovery_value`, `valuation_basis` |
| `gold_asin_return_defects` | Table | `AMZ Only` | `marketplace × country × child_asin` | `shipped_units`, `returned_units`, `damaged_units`, `sellable_returns`, `damaged_share_pct`, `return_rate_pct`, `top_return_reasons`, `defect_severity` |
| `gold_amz_fee_drift` | Table | `AMZ Only` | `marketplace × sku` | `prior_unit_fee`, `current_unit_fee`, `fee_delta_unit`, `fee_delta_pct`, `dim_changed`, `weight_changed`, `est_monthly_impact`, `is_peak_season`, `drift_severity` |
| `gold_amz_special_events` | Table | `AMZ Only` | `marketplace × event_id` | `event_date`, `event_type`, `sku`, `asin`, `quantity`, `amount`, `currency_code`, `reference_id`, `summary` |
| `gold_sqp_funnel` | Table | `AMZ Only` | `marketplace × period × asin × search_query` | `search_query_volume`, `impression_share_pct`, `click_share_pct`, `cart_adds_asin`, `purchases_asin`, `purchase_share_pct`, `click_to_purchase_pct` |

> Every Calculated Metrics row carries a `formula_version` stamp (e.g., `2026.20.0`), and `_analytics_manifest` tracks the exact rebuild timestamp and formula version. You can rebuild `analytics.sqlite3` offline at any time in **Data & Sync → Calculated Metrics → Recalculate Metrics** (`0` Amazon API calls).

---

## Stable Public SQL Views & Dictionary (`warehouse.sqlite3`)

Raw tables store currency in integer micro-units (`*_micros` where `1.00 = 1_000_000`) and percentages in basis points (`*_bps` where `100% = 10000`) to avoid floating-point rounding drift.

For external BI tools and ad-hoc scripts, `warehouse.sqlite3` provides **5 decimal `v1_*` public SQL views**:
- `v1_daily_store_sales`
- `v1_daily_sku_economics`
- `v1_daily_asin_performance`
- `v1_inventory_snapshots`
- `v1_ads_campaign_daily`

In addition, **5 metadata tables** self-document the entire warehouse and automatic schema evolution:
- `_warehouse_tables` — all cataloged datasets, categories, grains, and retention windows
- `_warehouse_columns` — column dictionary across core and auto-evolved `ext_*` tables
- `_warehouse_freshness` — per-table latest sync timestamps and date bounds
- `_schema_changelog` — audit trail whenever Amazon adds new report/API fields
- `_upstream_api_catalog` — cached snapshot of upstream Amazon SP-API / Ads schema scans

---

## Querying Read-Only from External Tools

Because all four databases run in SQLite **WAL (Write-Ahead Logging)** mode, external tools can query live while Amazon Seller Agent is open and syncing — always connect with read-only mode (`?mode=ro`) so you never contend for write locks.

### Python Example (Windows & macOS)
```python
import os
import platform
import sqlite3
from pathlib import Path

if platform.system() == "Darwin":
    data_dir = Path.home() / "Library" / "Application Support" / "Amazon Seller Agent" / "data"
else:
    data_dir = Path(os.environ["LOCALAPPDATA"]) / "Amazon Seller Agent" / "data"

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
2. **Keep pure Amazon vs. business profit clear:** Use `gold_amz_sku_economics_day` for pure Amazon P&L (`AMZ Only`) and `gold_biz_sku_profitability_day` (or compatibility view `gold_sku_profitability_day`) when including Landed COGS and pro-rata monthly OpEx (`AMZ + BIZ`).
3. **Never write directly to `warehouse.sqlite3` or `analytics.sqlite3`** — treat `warehouse.sqlite3` as immutable raw truth and rebuild `analytics.sqlite3` via the app.

# Open 4-Database Medallion Architecture & SQL Reference

Amazon Seller Agent separates raw downloaded Amazon records from calculated analytics, private COGS, and app state across **four isolated local SQLite WAL databases**.

By default, all four files live inside `<install_dir>/data/` (configurable in **Settings → Storage & Privacy**):

| # | Database File | Layer | Ownership & Mutability | Safe for External BI Tools? |
|---|---|---|---|---|
| 1 | `warehouse.sqlite3` | **Bronze (Raw Amazon Truth)** | 100% immutable raw data downloaded verbatim from Amazon SP-API & Ads API. Never modified by metric formula changes. | **Yes** — open read-only (`?mode=ro`) |
| 2 | `analytics.sqlite3` | **Gold (Governed Calculated Metrics)** | 6 version-stamped semantic tables rebuilt deterministically offline in milliseconds (`0` Amazon API calls) via atomic swap. | **Yes** — open read-only (`?mode=ro`) |
| 3 | `internal_accounting.sqlite3` | **Module 2 (Private Finance)** | Effective-dated SKU landed COGS (factory, freight, duty, 3PL) and monthly off-Amazon OpEx. Strictly isolated from raw Amazon tables. | **Yes (local owner)** — blocked on MCP by default |
| 4 | `agent_state.sqlite3` | **Control Plane (Operational State)** | Preferences, sync queue history, Store Notifications, Action Queue proposals, Guardrail settings, Audit Log, Chat threads, and Prompts. | Internal app state (read-only inspection supported) |

---

## Governed Gold Tables (`analytics.sqlite3`)

Query Gold tables first for consistent, reconciled metrics across the UI, built-in Analyst, and external MCP clients:

| Gold Table | Grain | Key Columns |
|---|---|---|
| `gold_sku_profitability_day` | `marketplace × date × sku` | `gross_sales`, `refunds`, `referral_fees`, `fba_fees`, `storage_fees`, `ad_spend`, `amazon_net_proceeds`, `unit_landed_cogs`, `contribution_profit`, `breakeven_acos_pct` |
| `gold_inventory_runway` | `marketplace × sku` | `fba_fulfillable`, `fba_reserved`, `fba_unfulfillable`, `awd_onhand`, `awd_distributable`, `daily_velocity`, `fba_cover_days`, `combined_cover_days`, `reorder_urgency` |
| `gold_ppc_keyword_efficiency` | `marketplace × campaign × ad_group × search_term` | `impressions_30d`, `clicks_30d`, `spend_30d`, `orders_30d`, `sales_30d`, `acos_pct`, `cvr_pct`, `cpc`, `zero_order_spend`, `suggested_action` |
| `gold_fba_reimbursement_audit` | `marketplace × claim_id` | `claim_category`, `sku`, `fnsku`, `asin`, `order_or_ref_id`, `days_to_expiry`, `claim_status`, `unreconciled_units`, `estimated_recovery_value`, `valuation_basis` |
| `gold_asin_return_defects` | `marketplace × country × child_asin` | `shipped_units`, `returned_units`, `damaged_units`, `sellable_returns`, `damaged_share_pct`, `return_rate_pct`, `top_return_reasons`, `defect_severity` |
| `gold_sqp_funnel` | `marketplace × period × asin × search_query` | `search_query_volume`, `impression_share_pct`, `click_share_pct`, `cart_adds_asin`, `purchases_asin`, `purchase_share_pct`, `click_to_purchase_pct` |

---

## Stable Public SQL Views (`warehouse.sqlite3`)

Raw Bronze tables store currency amounts in integer micro-units (`*_micros` where `1.00 = 1_000_000`) and percentages in basis points (`*_bps` where `100% = 10000`) to avoid floating-point rounding drift.

For convenient external querying, `warehouse.sqlite3` ships with pre-built decimal `v1_*` views:
- `v1_daily_store_sales`
- `v1_sku_economics`
- `v1_inventory_snapshots`
- `v1_ads_campaign_daily`
- `v1_ads_search_terms_daily`

In addition, `_warehouse_tables` and `_warehouse_schema_changelog` document every cataloged table, API family, grain, lookback window, and auto-evolved `ext_*` table schema change.

---

## Connecting External BI Tools & Scripts (Read-Only)

Because all databases run in SQLite **WAL (Write-Ahead Logging)** mode, you can query them live while the desktop app is running and syncing — always open with read-only mode so you never hold write locks.

### Python Example
```python
import sqlite3
from pathlib import Path

analytics_db = Path(r"%LOCALAPPDATA%\Amazon Seller Agent\data\analytics.sqlite3")
conn = sqlite3.connect(analytics_db.resolve().as_uri() + "?mode=ro", uri=True)
conn.row_factory = sqlite3.Row

rows = conn.execute("""
    SELECT sku, fba_fulfillable, awd_onhand, ROUND(fba_cover_days, 1) AS fba_days, reorder_urgency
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
ATTACH 'analytics.sqlite3' AS amz_gold (TYPE SQLITE, READ_ONLY);

SELECT sku, SUM(gross_sales) AS sales, SUM(amazon_net_proceeds) AS proceeds
FROM amz_gold.gold_sku_profitability_day
WHERE marketplace_id = 'ATVPDKIKX0DER'
GROUP BY sku
ORDER BY sales DESC;
```

### Important Query Rules
1. **Always filter by `marketplace_id`** on single-marketplace analysis — never sum `USD`, `CAD`, `EUR`, and `JPY` rows directly without FX conversion.
2. **Never double-count inventory:** `gold_inventory_runway` already selects the latest `snapshot_date` per marketplace and keeps FBA and AWD pools cleanly separated.
3. **Never write to `warehouse.sqlite3` or `analytics.sqlite3` directly** — rebuild Gold tables anytime offline from **Data & Sync → Calculated Gold → Rebuild Gold Analytics**.

# Built-In Concurrent AI Assistant, Domain Skills & Local MCP Server

Amazon Seller Agent provides **two complementary AI workflows** backed by the exact same C-level read-only SQLite sandbox, deterministic PPC guardrail kernel, `StoreReadiness` onboarding gate, and 5 bundled Amazon domain skills:

1. **Built-In AI Assistant (BYOK):** Concurrent multi-chat workspace directly inside the desktop app using your own LLM API key or local model server.
2. **Opt-In Local MCP Server (v2):** Connect external AI clients (Claude Desktop, Cursor, or custom agent harnesses) over localhost HTTP or packaged Stdio.

---

## 1. Built-In Concurrent AI Assistant (Bring Your Own Key)

### Supported Providers
Configure one or more provider profiles in **Settings → Connections → AI Assistant Providers**:
- **OpenAI:** Auto-discovers models via `/v1/models`, uses `/v1/responses` with model-matched reasoning levels and sticky ZDR stateless replay (`store: false`).
- **Google Gemini:** Auto-discovers available models and supports model-matched thinking budgets/levels.
- **Anthropic Claude:** Supports extended thinking / adaptive reasoning controls.
- **OpenAI-Compatible / Local:** Connect **Ollama**, **LM Studio**, **vLLM**, or private inference endpoints (with automatic plain-chat retry if a local model does not support tool calling).

### Built-In Capabilities
- **Concurrent Multi-Chat Workspace & Live Chat List Rail:** Start multiple conversations in parallel (`+ New Chat` is never blocked while another query runs), switch freely between active threads, monitor elapsed run time in the collapsible Chat List sidebar, stop individual running threads cleanly, and see unread completion indicators.
- **C-Level Read-Only SQLite Sandbox:** SQL queries run through a native SQLite authorizer (`PRAGMA query_only=ON`) that blocks `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ATTACH`, `PRAGMA`, extensions, and untrusted email/notice text tables (`email_quarantine.sqlite3` and `compliance_notices`).
- **Verified Charts & Metric Tables:** Interactive SVG charts (`line`, `area`, `bar`, `horizontal_bar`, `waterfall`), KPI strips, and sortable data tables are hydrated directly from SQL query handles — preventing LLM arithmetic hallucinations.
- **Spend & Context Caps:** Built-in standard-pricing context auto-trimming (avoiding 2x long-context surcharge cliffs) plus configurable per-turn USD spend cap.
- **PII Redaction & Untrusted-Data Framing:** Prompt payloads redact accidental secret/email patterns and isolate external Amazon text fields (e.g., search terms, review/return strings) inside untrusted-data boundaries.

---

## 2. Five Bundled Amazon Domain Skills & Store Context

Both the built-in AI Assistant and external MCP agents receive **5 versioned Amazon Domain Skills**:
1. **`core-readiness-and-data-honesty`** — Requires `StoreReadiness` (`S0–S6`) inspection before diagnosis, enforces multidimensional report-coverage honesty, distinguishes `Amazon Data` vs. `Amazon + COGS`, and prevents attributing click-attributed Ads sales to order-date seller revenue.
2. **`warehouse-medallion-and-sql`** — Teaches exact selection across all 17 Calculated Metrics objects (`gold_amz_sku_economics_day`, `gold_biz_sku_profitability_day`, `gold_amz_sqp_ppc_funnel`, `gold_amz_action_outcomes`, `gold_amz_fee_structure_history`, etc.) plus pure-Amazon audit snapshots (`fact_inventory_eom_snapshot`, `listing_revision_history`) vs. raw Bronze `*_micros` / `*_bps` tables, and 2025–2026 SP-API & Ads v1 deprecations.
3. **`ppc-safety-and-optimization`** — Enforces conversion maturation (`D+7`) vs. reporting freshness, 4-layer effective max bid stacking with real SP v3 bidding enums (`AUTO_FOR_SALES`, `LEGACY_FOR_SALES`, `MANUAL`), Own-ASIN negative hard-blocks, Protected Exact Terms, verified read-back & `EXECUTION_UNCERTAIN` discipline, and causal outcome rigor.
4. **`inventory-reimbursements-and-returns`** — Enforces inventory availability vs. ownership deduplication, Dual Cost Basis (EXW sourcing cost for 60d FC lost/damaged IDR vs. Net Sales Proceeds for Day 45–120 Refund-Without-Return vs. FIFO Landed COGS for P&L), 90-day Cubiscan quota/cooldown discipline, 2026 fee cliffs, return measure separation, and China SAT Decree 810 tracking.
5. **`sqp-listings-and-analytical-rigor`** — Combines Brand Analytics Search Query Performance (distinguished strictly from ranked Search Terms) with PPC funnel indices, Rufus/COSMO 15-relation & Project Starfish catalog defense, auction-time effective bid invariants, quiet-period controls, and non-binomial attribution-index statistics.

You can also maintain private brand notes, store history, and custom rules in **Settings → Connections → Store Context & Skills** — stored locally and shared with both built-in and MCP agents (alongside your live inventory cover thresholds).

---

## 3. Opt-In Local MCP Server (v2)

The Local MCP Server is **OFF by default** until you explicitly enable it in **Settings → Connections → Local MCP Server**.

### Security & Privacy Controls
- **Loopback-Only Binding:** Listens strictly on `127.0.0.1` (default port `3029`, configurable).
- **256-Bit Vaulted Bearer Token:** Encrypted in Windows DPAPI or macOS Login Keychain; revealed only via explicit CSRF-protected click and rotatable anytime.
- **Fail-Closed Session Lock Gate:** Both Streamable HTTP (`/mcp`) and Stdio (`--mcp-stdio`) reject all `tools/call`, `resources/read`, and `prompts/get` requests while the desktop session is locked.
- **Private COGS Privacy Gate (`Expose Private COGS`, default OFF):** When OFF, MCP clients are blocked from reading `internal_accounting.sqlite3`, `_analytics_manifest`, COGS/profitability tables (`gold_biz_sku_profitability_day`, `gold_sku_profitability_day`, `gold_biz_action_outcomes`, `gold_fba_reimbursement_audit`), hidden table names in `sqlite_master` / `PRAGMA table_list`, `cogs_coverage_pct` metadata, COGS/OpEx/Supplier audit rows, and reimbursement recovery amounts in notifications.
- **Zero Direct Amazon Write Tools:** External MCP agents can **never** mutate live Amazon Ads campaigns. They can only stage proposals via `stage_action_proposal` (validated by `DeterministicGuardrailKernel`), which still requires your explicit click on **Approve & Apply Live** inside the desktop app.

### Complete MCP v2 Surface

#### 13 Tools (`tools/list`)
| Tool | Purpose |
|---|---|
| `get_store_readiness` | Deterministic `S0–S6` store readiness, domain coverage, and live queue check |
| `get_store_notifications` | Active store alerts plus strictly structured verified Inbox counts (zero raw email text) |
| `get_action_queue` | Inspect staged, approved, applied, uncertain, or expired action proposals & recent audit events |
| `get_action_outcomes` | Read-only 7d or 14d post-action Ads impact outcomes (`gold_amz_action_outcomes`), confounders, and rollback advisories |
| `get_store_kpi_summary` | Windowed store KPI summary (`days` parameter supported) |
| `get_inventory_runway` | 9-state FBA + AWD stock cover & reorder urgency table |
| `get_return_defects` | Strictly per-ASIN return rates & unsellable defect attribution |
| `get_fba_reimbursement_claims` | Open reimbursement claims & filing deadlines (COGS-gated) |
| `run_readonly_sql` | Execute read-only SQL against `analytics`, `warehouse`, or (if allowed) `accounting` inside the C-level authorizer |
| `get_schema_and_skills` | Live schema manifest, active tables, Store Context, and bundled skill digest |
| `stage_action_proposal` | Stage a guardrail-checked proposal (`amazon_only` or `amazon_plus_business`) for human approval |
| `record_compliance_notice` | Log a schema-validated tax/regulatory compliance deadline into the local Compliance Inbox |
| `get_amazon_changes_fyi` | Read the Ed25519-verified **Amazon News** policy & API changelog feed |

#### 9 Resources (`resources/list`, `resources/read`)
- `amz-agent://status/readiness`
- `amz-agent://context/store-profile`
- `amz-agent://schema/live`
- `amz-agent://skills/index`
- `amz-agent://skills/core-readiness-and-data-honesty`
- `amz-agent://skills/warehouse-medallion-and-sql`
- `amz-agent://skills/ppc-safety-and-optimization`
- `amz-agent://skills/inventory-reimbursements-and-returns`
- `amz-agent://skills/sqp-listings-and-analytical-rigor`

#### 8+ Prompts (`prompts/list`, `prompts/get`)
- 3 built-in workflows: `onboarding_readiness_check`, `daily_store_briefing`, `weekly_ppc_audit`
- 5 bundled starter prompts (`saved_prm_builtin_*`), plus any custom starter prompts you save in **Assistant → Chat → Prompts**

---

## 4. Client Configuration Examples

### Streamable HTTP (Recommended While Desktop App Is Running)
Copy your exact URL and Bearer token in one click from **Settings → Connections → Local MCP Server**:
```json
{
  "mcpServers": {
    "amazon-seller-agent": {
      "url": "http://127.0.0.1:3029/mcp",
      "headers": {
        "Authorization": "Bearer <YOUR_LOCAL_MCP_TOKEN>"
      }
    }
  }
}
```

### Stdio Bridge (Packaged Desktop Runtime — Windows & macOS)
Copy the pre-filled OS-specific JSON directly from **Settings → Connections → Local MCP Server** (uses the app's bundled Python `3.13` runtime and packaged `backend/amazon_seller_agent_app.py --mcp-stdio` entry point):

**Windows (`%LOCALAPPDATA%\Amazon Seller Agent`):**
```json
{
  "mcpServers": {
    "amazon-seller-agent": {
      "command": "%LOCALAPPDATA%\\Amazon Seller Agent\\python-runtime\\python.exe",
      "args": [
        "%LOCALAPPDATA%\\Amazon Seller Agent\\backend\\amazon_seller_agent_app.py",
        "--mcp-stdio"
      ]
    }
  }
}
```

**macOS (`/Applications/Amazon Seller Agent.app`):**
```json
{
  "mcpServers": {
    "amazon-seller-agent": {
      "command": "/Applications/Amazon Seller Agent.app/Contents/Resources/python-runtime/bin/python3",
      "args": [
        "/Applications/Amazon Seller Agent.app/Contents/Resources/backend/amazon_seller_agent_app.py",
        "--mcp-stdio"
      ]
    }
  }
}
```

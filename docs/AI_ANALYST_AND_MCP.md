# Built-In BYOK AI Analyst, Domain Skills & Local MCP Server

Amazon Seller Agent provides **two complementary AI workflows** backed by the exact same C-level read-only SQLite sandbox, deterministic 6-gate PPC guardrails, `StoreReadiness` onboarding gate, and bundled Amazon domain skills:

1. **Built-In Store Analyst (BYOK):** Chat directly inside the desktop app using your own LLM API key or local model server.
2. **Opt-In Local MCP Server (v2):** Connect external AI clients (Claude Desktop, Cursor, or custom agent harnesses) over localhost HTTP or Stdio.

---

## 1. Built-In Store Analyst (Bring Your Own Key)

### Supported Providers
Configure one or more provider profiles in **Settings → Connections → AI Analyst Providers**:
- **OpenAI:** Auto-discovers models via `/v1/models`, uses `/v1/responses` with model-matched reasoning levels and sticky ZDR stateless replay (`store: false`).
- **Google Gemini:** Auto-discovers available models and supports model-matched thinking budgets/levels.
- **Anthropic Claude:** Supports extended thinking / adaptive reasoning controls.
- **OpenAI-Compatible / Local:** Connect **Ollama**, **LM Studio**, **vLLM**, or private inference endpoints (with automatic plain-chat retry if a local model does not support tool calling).

### Built-In Capabilities
- **C-Level Read-Only SQLite Sandbox:** SQL queries run through a native SQLite authorizer (`PRAGMA query_only=ON`) that blocks `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ATTACH`, `PRAGMA`, and extensions.
- **Verified Charts & Metric Tables:** Interactive SVG charts (`line`, `area`, `bar`, `horizontal_bar`, `waterfall`), KPI strips, and sortable data tables are hydrated directly from SQL query handles — preventing LLM arithmetic hallucinations.
- **PII Redaction & Untrusted-Data Framing:** Prompt payloads redact accidental secret/email patterns and isolate external Amazon text fields (e.g., search terms, review/return strings) inside untrusted-data boundaries.
- **Persistent Chats, Turn Finder & Editable Prompts:** Save, rename, switch, and delete chats locally; jump between turns with the Turn Finder; customize starter prompts preserved across updates; inspect turn-start and turn-end token, API/estimated USD cost, and context-window usage.

---

## 2. Four Bundled Amazon Domain Skills & Store Context

Both the built-in Analyst and external MCP agents receive **4 versioned Amazon Domain Skills**:
1. **`core-readiness-and-data-honesty`** — Requires `StoreReadiness` (`S0–S6`) inspection before diagnosis, forbids reporting unsynced domains as `$0.00`, and requires citing exact date windows and currencies.
2. **`warehouse-medallion-and-sql`** — Teaches exact selection across all 10 Calculated Metrics objects (`gold_amz_sku_economics_day`, `gold_biz_sku_profitability_day`, `gold_amz_fee_drift`, `gold_amz_special_events`, etc.) vs. raw Bronze `*_micros` / `*_bps` tables.
3. **`ppc-safety-and-optimization`** — Enforces 7-day click attribution maturity, least-footprint bid/budget edits, `DYNAMIC_FOR_SALES` checks, Promo Window blackouts, and 72-hour proposal expiration.
4. **`inventory-reimbursements-and-returns`** — Enforces continuous calendar-day velocity, US-hub NA AWD deduplication, 60-day FC lost/damaged & 90-day Cubiscan fee-drift cliffs, and strict per-ASIN return attribution.

You can also maintain private brand notes, margin goals, and operational rules in **Settings → Connections → Store Context & Skills** — stored locally and shared with both built-in and MCP agents.

---

## 3. Opt-In Local MCP Server (v2)

The Local MCP Server is **OFF by default** until you explicitly enable it in **Settings → Connections → Local MCP Server**.

### Security & Privacy Controls
- **Loopback-Only Binding:** Listens strictly on `127.0.0.1` (default port `3029`, configurable).
- **256-Bit Vaulted Bearer Token:** Encrypted in Windows DPAPI or macOS Login Keychain; revealed only via explicit CSRF-protected click and rotatable anytime.
- **Private COGS Privacy Gate (`Expose Private COGS`, default OFF):** When OFF, MCP clients are blocked from reading `internal_accounting.sqlite3`, `_analytics_manifest`, COGS/profitability tables (`gold_biz_sku_profitability_day`, `gold_sku_profitability_day`, `gold_fba_reimbursement_audit`), `cogs_coverage_pct` metadata, COGS/OpEx/Supplier audit rows, and reimbursement recovery amounts in notifications.
- **Zero Direct Amazon Write Tools:** External MCP agents can **never** mutate live Amazon Ads campaigns. They can only stage proposals via `stage_action_proposal` (validated by `DeterministicGuardrailKernel`), which still requires your explicit click on **Approve & Apply Live** inside the desktop app.

### Complete MCP v2 Surface

#### 12 Tools (`tools/list`)
| Tool | Purpose |
|---|---|
| `get_store_readiness` | Deterministic `S0–S6` store readiness & domain coverage check |
| `get_store_notifications` | Active store alerts (COGS/reimbursement amounts redacted when COGS gate is OFF) |
| `get_action_queue` | Inspect staged, approved, applied, or expired action proposals |
| `get_store_kpi_summary` | Windowed store KPI summary (`days` parameter supported) |
| `get_inventory_runway` | 9-state FBA + AWD stock cover & reorder urgency table |
| `get_return_defects` | Strictly per-ASIN return rates & unsellable defect attribution |
| `get_fba_reimbursement_claims` | Open reimbursement claims & filing deadlines (requires COGS gate or returns safe summary) |
| `run_readonly_sql` | Execute read-only SQL against `warehouse` or `analytics` inside the C-level authorizer |
| `get_schema_and_skills` | Live schema manifest, active tables, and bundled skill digest |
| `stage_action_proposal` | Stage a guardrail-checked proposal (`AMZ Only` or `AMZ + BIZ`) for human approval |
| `record_compliance_notice` | Log a tax/regulatory compliance deadline into the local Compliance Inbox |
| `get_amazon_changes_fyi` | Read the Ed25519-verified Amazon Seller FYI policy & API changelog feed |

#### Resources (`resources/list`, `resources/read`)
- `amz-agent://status/readiness`
- `amz-agent://context/store-profile`
- `amz-agent://schema/live`
- `amz-agent://skills/index`
- `amz-agent://skills/core-readiness-and-data-honesty`
- `amz-agent://skills/warehouse-medallion-and-sql`
- `amz-agent://skills/ppc-safety-and-optimization`
- `amz-agent://skills/inventory-reimbursements-and-returns`

#### Prompts (`prompts/list`, `prompts/get`)
- Built-in workflows: `onboarding_readiness_check`, `daily_store_briefing`, `weekly_ppc_audit`
- Saved starter prompts: `saved_prm_builtin_summary`, `saved_prm_builtin_bleeders`, `saved_prm_builtin_inventory` (plus any custom prompts you create in the app)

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

### Stdio Bridge (Windows & macOS)
For desktop MCP clients that launch local stdio processes:

**Windows (`%LOCALAPPDATA%\Amazon Seller Agent`):**
```json
{
  "mcpServers": {
    "amazon-seller-agent": {
      "command": "%LOCALAPPDATA%\\Amazon Seller Agent\\python\\python.exe",
      "args": [
        "-m",
        "amazon_seller_agent.mcp_server",
        "--stdio"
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
      "command": "/Applications/Amazon Seller Agent.app/Contents/Resources/python/bin/python3",
      "args": [
        "-m",
        "amazon_seller_agent.mcp_server",
        "--stdio"
      ]
    }
  }
}
```

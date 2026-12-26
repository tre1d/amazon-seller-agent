# Built-In BYOK AI Analyst, Domain Skills & Local MCP Server

Amazon Seller Agent supports **two complementary AI workflows** sharing the exact same local read-only SQLite sandbox, deterministic safety guardrails, `StoreReadiness` onboarding gate, and Amazon domain skills:

1. **Built-In Store Analyst (BYOK):** Chat directly inside the desktop app using your own API key.
2. **Opt-In Local MCP Server (v2):** Connect external AI clients or agent harnesses (Claude Desktop, Cursor, custom MCP clients) directly to your local warehouse and guarded Action Queue.

---

## 1. Built-In Store Analyst (Bring Your Own Key)

### Supported Providers
Configure one or more saved entries in **Settings → Connections & AI → AI Analyst Providers**:
- **OpenAI** (auto-discovers models via `/v1/models`, uses `/v1/responses` with reasoning effort tiers & ZDR-compatible `store: false`)
- **Google Gemini** (auto-discovers available models, supports model-matched thinking levels)
- **Anthropic Claude** (supports extended thinking / adaptive reasoning controls)
- **OpenAI-Compatible / Local** (connect Ollama, LM Studio, vLLM, or private inference gateways)

### Built-In Capabilities
- **Read-Only C-Level SQLite Sandbox:** The analyst executes SQL strictly through a SQLite C authorizer (`PRAGMA query_only=ON`, blocking `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ATTACH`, `PRAGMA`, and `load_extension`).
- **Zero-Hallucination Charts & Verified Metric Tables:** Interactive SVG charts (`line`, `area`, `bar`, `horizontal_bar`, `waterfall`), sortable data tables, and executive KPI strips are hydrated directly from local SQLite query results — not LLM-invented digits.
- **Persistent Chats, Turn Finder & Editable Prompts:** Save, rename, search, and delete chat threads locally in `agent_state.sqlite3`; jump between turns with the Turn Finder; customize and add reusable starter prompts preserved across app updates.
- **Turn-Start & Turn-End Telemetry:** Inspect input/output/cached/reasoning token counts, API/estimated USD cost, and context-window utilization on every turn.

---

## 2. Bundled Domain Skills & Editable Store Context

Both the built-in Analyst and connected external MCP agents automatically receive **4 versioned Amazon Domain Skills** bundled inside the app:
1. **`core-readiness-and-data-honesty`**: Enforces `StoreReadiness` (`S0–S6`) checks before diagnosing, forbids reporting missing/disconnected sources as `$0.00`, and requires citing exact date ranges and currencies.
2. **`warehouse-medallion-and-sql`**: Teaches exact Gold vs Bronze table selection, `*_micros` / `*_bps` conversions, and marketplace/currency scoping.
3. **`ppc-safety-and-optimization`**: Enforces 7-day click attribution maturity, least-footprint action hierarchy (bid cut → pause, never blind halving or archive), `DYNAMIC_FOR_SALES` up-and-down warnings, promo window awareness, and 72-hour proposal TTL.
4. **`inventory-reimbursements-and-returns`**: Enforces deduplicated FBA + AWD stock math, 60-day reimbursement claim cliff triage, and strict per-ASIN return defect attribution.

You can also add your own private business notes, brand positioning, margin targets, and rules in **Settings → Connections & AI → Store Context & Agent Skills** — stored locally and shared with both built-in and MCP agents.

---

## 3. Connecting External Agents via Local MCP Server (v2)

The Local MCP Server is **strictly OFF by default** until you enable it in **Settings → Connections & AI → Local MCP Server**.

### Security Controls
- Binds strictly to loopback (`127.0.0.1`, default port `3029`).
- Protected by a **256-bit Bearer token** encrypted in Windows DPAPI (revealed only via explicit click + CSRF-protected action; rotatable at any time).
- **Private COGS Privacy Toggle (`Expose Private COGS`, default OFF):** When OFF, MCP clients are blocked from reading `internal_accounting.sqlite3`, COGS-bearing Gold tables (`gold_sku_profitability_day`, `gold_fba_reimbursement_audit`), COGS/OpEx audit entries, and negative-margin COGS alerts.
- **Zero Direct Amazon Write Tools:** MCP exposes **zero** live Amazon mutation tools. External agents can only **stage** proposals into your Action Queue via `stage_action_proposal` (validated by `DeterministicGuardrailKernel`), which still requires your explicit click on **Approve & Apply Live** inside the desktop app.

### Available MCP v2 Surface
- **10 Read & Stage Tools:**
  `get_store_readiness`, `get_store_health`, `get_store_notifications`, `get_inventory_runway`, `get_action_queue`, `get_schema_and_skills`, `run_readonly_sql`, `get_reimbursement_claims`, `get_active_promo_windows`, `stage_action_proposal`
- **MCP Resources (`resources/list`, `resources/read`):**
  `amz-agent://status/readiness`, `amz-agent://skills/index`, `amz-agent://skills/<skill_id>`, `amz-agent://context/store-profile`, `amz-agent://schema/gold-tables`
- **MCP Prompts (`prompts/list`, `prompts/get`):**
  `store_daily_briefing`, `ppc_waste_audit`, `inventory_and_reimbursement_triage`, `onboarding_setup_guide`
- **Automatic Skill Drift Detection:** `initialize` returns full operating instructions and `serverInfo.skillsDigest` (SHA-256) so external agents always know when app skills or schema definitions update.

### Transport Options (1-Click Copy in Settings)
1. **Streamable HTTP (`http://127.0.0.1:3029/mcp`):** Recommended while the desktop app is open; authenticates with `Authorization: Bearer <token>`.
2. **Stdio CLI (`amazon_seller_agent_app.py --mcp-stdio`):** Launches a lightweight read-only MCP bridge directly against your local SQLite directory for desktop MCP clients that prefer stdio transport.

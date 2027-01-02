# Changelog

All notable public releases of **Amazon Seller Agent** are documented here.
You can also view the per-version release timeline directly inside the app
under **Settings → Updates**.

---

## [3.1.10] - 2027-01-02

### Upgrade Migration Hotfix & Refresh-Proof Desktop Recovery Screen
- Fixed Pre-v3.1.9 Inbox Database Upgrade Crash: Removed the premature idx_inbox_msg_cat_store index from initial schema DDL so existing pre-v3.1.9 email_quarantine.sqlite3 databases cleanly run ALTER TABLE migrations (adding is_other_store, oldest_synced_uid, and Customer Messages columns) before creating the index, with a dedicated pre-v3.1.9 legacy database upgrade regression test.
- Refresh-Proof Desktop Recovery Shell: Persisted the last sidecar boot error in Rust state via get_boot_status and upgraded the Tauri startup shell so refreshing the window (F5 or Ctrl+R) after a failed backend boot immediately restores the interactive recovery controls (Check & Install Update, Retry Start, Open Releases Page, and automatic hotfix detection) instead of hanging on the Connecting splash screen.

---

## [3.1.9] - 2027-01-02

### Customer Messages Workspace, Full-History Inbox Engine, China SAT PN15 Portal Locking & AI Context Controls
- Customer Messages Workspace & 24h SLA Tracking: Added a dedicated Customer Messages tab inside Inbox with live 24-hour SLA countdown badges (turning the Inbox sidebar pill red on urgent or overdue messages within the active 30-day horizon), isolated read-only customer question cards with Order ID, ASIN, and Product Title chips, editable Amazon Buyer-Seller Messaging policy-checked reply drafts (zero em-dashes, live URL/email/phone/off-Amazon/review-solicitation guardrails), schematic Seller Central reply step rails with strictly allowlisted Buyer-Seller thread links and 1-click Copy, isolated tool-less Draft with AI, Mark Replied and Reopen audit logging, and CUSTOMER_MESSAGE_REPLY proposal support across AI Assistant and Local MCP without exposing buyer PII.
- Inbox Engine Overhaul & Slide-Over Drawers: Replaced inline Inbox Settings and Self-Hosted Mail Server Guide blocks with shared slide-over drawers (with keyboard focus preservation, mutual exclusion, and automatic cleanup on view switch); added an HTML parser stripping CSS/script/head boilerplate with automatic HTML-stub fallback; added 11-tier deterministic classification with auto-archiving of marketing and refund noise, fail-open multi-store MCID tagging, gap-free missing-UID IMAP sync with Backfill Older Emails and Re-parse & Reclassify Stored Emails, zero-safe All History lookback and Keep Forever body retention defaults, and repaired Microsoft Graph KQL and Gmail OAuth queries.
- China SAT Decree 810 (PN15) Two-Era Locking & Official CSV Importer: Split SAT PN15 reconciliation into Legacy Email Era (pre-2026-Q3 manual entry or CSV import) and Portal CSV Era (2026-Q3 onward official Seller Central Global Transaction Reports CSV import only, locked read-only once ingested with HTTP 409 replacement confirmation), calibrated gross ProductCharges extraction excluding DEFERRED/REVERSED/CANCELLED rows with per-quarter coverage gating and gross refund overlays, fixed the SKU Economics refund column typo, and added bilingual BOM/CRLF/multi-row CSV parsing with recursive local data purge support.
- Editable Per-Model AI Context Limits & Navigation/Layout Polish: Added per-model editable Context Limit (Tokens) settings in Settings -> AI & MCP -> AI Providers (inheriting safe defaults by default, with live amber cost warnings above the ~258k/272k Astra long-context pricing cliff and Assistant popover parity), aligned the active sidebar sub-item accent bar directly onto the parent vertical guide rail, removed sibling panel reflow when expanding Store Data Timeline on Data & Sync, removed the gappy internal ID column from Activity Log with full-table SQL domain filtering, and downgraded invite-only closed-beta Amazon Ads API announcements to Info in Amazon News.

---

## [3.1.8] — 2027-01-02

### Navigation, Active Menu Contrast, Traceable Warnings & Unified Controls
- High-Contrast Active Sidebar & In-Place Storefront Switching: Upgraded the active left-sidebar indicator across both Light and Dark themes with an elevated card surface, crisp border, 3px blue accent rail, bold active parent header, colored vertical connector rail, and strict single-leaf aria-current tracking while keeping zero vertical scroll at 1280x760 and 1400x900; clicking Select on Canada or any marketplace in Settings -> Amazon -> Marketplaces now switches the active storefront in place (keeping Active full-contrast and disabled, and keeping every country selectable under Rollup scopes) instead of jumping to Overview.
- Universal Back/Forward History & Clickable Hierarchical Breadcrumbs: Added persistent Back and Forward navigation buttons in the top-left toolbar (with exact destination tooltips, Alt+ArrowLeft / Alt+ArrowRight keyboard shortcuts, and hardware mouse Back/Forward buttons safely blocked while modals or drawers are open), clickable hierarchical breadcrumbs referencing every screen and inner sub-tab across Monitor, Actions, Inbox, Accounting, Data & Sync, and Settings, preserved Monitor sub-tabs across remounts and SQL Explorer results across screen switches, and fixed Overview Open Schema Log to open the Report Catalog & Lifecycle Log drawer with clean Back return.
- Class-Wide Traceable In-Page Menu Warning Banners: Added a unified MenuWarningBanner paired 1:1 with every sidebar warning badge (Safety Limits unconfirmed warning with humanized country labels, Overview payout-alert visibility, all 5 Monitor tabs, Actions pending/blocked/uncertain parity, Inbox bridged-notice deduplication, Data & Sync failed-job inspector, and Amazon News high-priority unread filter with automatic recovery on Mark All Read) so every sidebar alert badge traces directly to the exact items producing it in one click.
- Plain Seller Language, Visual Hierarchy & Standardized Lock Checkboxes: Upgraded page titles above section card titles for clear hierarchy across the app, replaced developer jargon across Settings with plain seller English, separated Marketplace Safety Limits into three distinct section cards (Profitability & Spend Ceilings, Keyword & Campaign Rules, and Safety Locks & Protections), and standardized editable vs built-in locked rules into one consistent checkbox pattern across both Safety Limits and AI & MCP -> Local MCP.

---

## [3.1.7] — 2027-01-02

### Pure 2-Level Settings Structure, Action-Triggered Auto-Sync & Data & Sync Overhaul
- Pure Flat 2-Level Settings Navigation: Split Amazon accounts and AI configuration into separate Settings domains (Amazon, AI & MCP, Safety Limits, General, Security & Privacy, Storage & Backups, and Updates) across a clean 24-row sidebar with zero 3rd-level nesting and zero vertical scroll at 1400x900, 1280x800, and 1280x760; grouped Session Lock, Backup Passcode, Disk Encryption, Data Retention, and Danger Zone inside Security & Privacy with fail-closed self-lockout protection; moved Desktop Startup into General; isolated unsaved form drafts across Settings tabs; and wired direct jumps from Assistant, Actions, and Command Palette (Ctrl+K).
- Automatic Post-Upgrade Backfill & Action-Triggered Freshness Sync: Added an automatic one-time post-upgrade enrichment backfill for Amazon Ads SP Budget Rules campaign associations, wired live budget-rule badges onto campaign rows inside Monitor -> Advertising, and added PAUSE-safe targeted background refreshes that automatically refresh stale backing datasets when running PPC Optimizer, Store Health Check, Store Alert Scans, or live Ads executions and reverts without interrupting active sync queues or progress bars.
- In-Place Contextual Refresh Controls: Added 1-click inline Refresh Budget Rules, Refresh Fee Preview, Refresh Listings, and Refresh Offers controls directly inside Advertising, Fees & Claims, and Listings & Health (plus 1-click backing-data refresh prompts when Auto-Sync is off), with live syncing indicators and automatic view refresh on completion so operators never have to hunt through the catalog table to refresh a single report.
- Overhauled Data & Sync Layout, Controls & Search: Collapsed Store Data Timeline to a compact 1-line summary bar by default once a Sync Plan is configured (with humanized account labels and inline Edit Date), capped the active queue preview to two lines with a Queue Jobs drawer link, disabled and demoted Sync Now and Refresh Recent while a queue is running or paused, and rebuilt the report catalog table with fixed-pixel columns, compact locale-aware date ranges, scoped All Categories counts, tokenized title-first search, single clear button, and a cross-filter recovery banner so the report list appears above the fold with zero column overlap or horizontal scroll from 980px to 1440px+.

---

## [3.1.6] — 2027-01-02

### Overstock Recovery Ladder, Proposal Feedback Loop, Settings Clarity & Sync Hardening
- Multi-Option Overstock Recovery Plans: Added OVERSTOCK_SELLTHROUGH_PLAN as a non-executable guided strategy proposal type across the built-in AI Assistant, external MCP agents, and deterministic health scans so overstock reviews diagnose root causes first (including temporary ad pauses and active budget rules) and rank Hold, Targeted Ad Restart, Price Discount/Coupon, Outlet Deal, and AWD Rebalance before last-resort liquidation, with a structured alternatives comparison table, stop conditions, and review dates inside Actions.
- Operator Feedback, Revision Loop & Pinned Store Directives: Replaced binary Approve/Dismiss actions with Request Revision and Dismiss with Context drawers featuring 1-click reason chips, optional Revisit Dates, and optional pinned Store or SKU Directives managed under Settings -> Connections -> Context & MCP; frozen NEEDS_REVISION proposals accept at most one bounded replacement revision per feedback event (capped at revision depth 3), protect open AI revisions from background sweep overwrites, keep private-economics feedback strictly isolated when Expose Private COGS to MCP is OFF, and give the built-in AI Assistant full get_action_queue parity alongside external MCP clients.
- Always-Visible Connections Sub-Navigation & Consistent Settings Feedback: Promoted Amazon & AI, Marketplaces, and Context & MCP as always-visible level-3 sidebar items under Settings -> Connections while keeping zero-scroll fit at 1400x900, 1280x800, and 1280x760; replaced ambiguous MCP permission controls with honest live status rows and a clear Expose Private COGS & OpEx checkbox decoupled from Local Port; separated instant-apply toggles (with inline Applied immediately timestamps) from Save-required forms (with consistent Unsaved changes indicators) across Settings; and fixed the External AI (MCP) source filter in Actions.
- Clean Empty-Dataset Status, Capped SP-API 429 Cooldown & Data Completeness Fixes: Updated Data & Sync to show Checked · 0 rows on Amazon for verified empty datasets and single-line ellipsized dataset pills with zero orphan character wrapping; added capped escalating cooldown retries for SP-API createReport HTTP 429 throttles (such as Coupon and Promotion reports) with reportOptions-safe reuse and incremental multi-window flushing; synced Amazon Ads budget-rule campaign associations with fail-closed error handling; added LPN-deduplicated hybrid daily customer-return fallbacks to the Executive Cockpit KPI summary; and included currency-agnostic account-level Subscription ServiceFees in the Completed-Month Close Bridge.

---

## [3.1.5] — 2027-01-02

### Multi-SKU P&L Selection, App-Wide Search & Pickers, Autostart Self-Healing & B2B Sync Fix
- Multi-SKU P&L Picker & Combined Family Statements: Replaced the 60-SKU Profitability dropdown with a full-catalog searchable multi-select SKU picker supporting Parent ASIN family toggles, quick presets (Current Filter, Neg Margin, Missing COGS, With Refunds), combined multi-SKU and parent-family P&L statement rollups, row and parent checkboxes with removable SKU chips, quick filter pills, and Export Selected CSV.
- App-Wide Searchable Pickers, Multi-Term Search & Bulk Selection: Upgraded every FilterBar and view search field with instant clear buttons, Escape-to-clear, and comma-separated multi-SKU/ASIN paste matching; added Supplier filtering and multi-select bulk CSV/PO-brief export to Inventory Runway and Restock Planner; added search, audit/AWD/COGS pills, and filtered subtotals to EOM Snapshots; replaced the 80-SKU Fee Simulator dropdown with a searchable full-catalog picker; added search, reason filters, and payout subtotals to Paid Reimbursements; added signal and cross-sell filters to Advertising, contextual quick filters to Listings & Health, Product Costs search/bulk-select plus a Missing-COGS warehouse picker and Monthly Expenses filters to Accounting, and search to Activity Log and Action Queue.
- Login Startup Self-Healing & Reassuring Refresh Status: Persisted launch-at-login in local app preferences so desktop updates and reinstalls automatically restore the Windows login startup entry on launch, and updated routine background refreshes (Daily Refresh, incremental, auto-retry) to display Refreshing XX% with a tooltip confirming existing warehouse rows stay intact rather than alarming Syncing XX% labels.
- Fixed B2B Assortment Opportunities Sync Failure & Sidebar Section Hierarchy: Fixed sp_b2b_product_opportunity calling a nonexistent fetch_sp_report helper (restoring clean 168/168 catalog syncs), upgraded DATA & FINANCE and SYSTEM sidebar section headers to 12px bold with subtle top dividers while preserving zero-scroll fit at 1400x900 and 1280x800, fixed At Risk <14d inventory filter count parity, and hardened calendar-boundary tests across month and year rollovers.

---

## [3.1.4] — 2027-01-01

### Responsive EOM Inventory Charts, Cross-Screen Figure Coherence & Variation Quality Separation
- Responsive EOM Inventory Chart & Zero-Clip Snapshot Table: Upgraded the Monthly Ending Physical Inventory chart with full-width ResizeObserver layout, stacked FBA + AWD bars with an explicit AWD tracking start divider and FBA + AWD / FBA Only toggle, true null-gap handling for pre-tracking months, click-to-select historical snapshot bars, pixel-spaced bar X-axis labels, and a 7-column zero-clip snapshot table with accurate 35-column accountant CSV labels.
- Cross-Screen Valuation, Deduplication & Coverage Parity: Standardized inventory cost valuation across Overview, Accounting, Stock Runway, and EOM Snapshots on deduplicated physical on-hand units without double-subtracting AWD-to-FBA in-transit overlap, reconciled At-Risk counts strictly to Critical plus Low Cover, fixed COGS unit-coverage denominators on refunded orders, resolved storage utilization backfill date ordering, and fixed 13-week cash-flow signed net proceeds and dual-axis cumulative chart scaling.
- Variation Quality Watch vs. Section 3 Policy Guard: Separated sibling damaged-return and conversion divergence into a calm Variation Family Quality Watch with Collateral Review Risk guidance and explicit n/N return-share counts, reserving Amazon Section 3 Policy Warnings exclusively for genuine sibling review-count or star-rating splits.
- Broken Tier-1 Field Fixes, Payout Math & Zero-Overflow Responsive Tables: Fixed reserved breakdown, recommended removal, Amazon restock benchmark, and Customer Feedback AI topic field bindings, aligned Next Payout Forecast inflow pool arithmetic and Reserve display, normalized negative-zero currency formatting, eliminated right-edge table overflow and clipped action buttons across 1400x900 and 1000x820 viewports, and hardened headless E2E CI timing checks.
- Store Readiness, Restock Planner & Screen Clarity Polish: Excluded overstocked SKUs without lead times from missing-lead-time PO prompts, fixed Catalog & Health live-only timeline bar scaling, made Overview chart summary stats follow the selected metric, deduplicated guided task external shortcuts, and clarified Pre-COGS, Paid & Special Events, and Amazon News unread priority indicators.

---

## [3.1.3] — 2027-01-01

### Zero-Clipping Tables, Compact Open Claims Spacing & Direct Removal Order Flow
- Eliminated Vertical Whitespace & Clipping on Open Claims: Consolidated Open Claims into five balanced top-aligned columns with hover-truncated reference ID chips so long 43-character Amazon clawback reference IDs never push evidence off-screen or stretch rows vertically, and aligned the FBA Fee & Cubiscan Jumps info icon inline on the KPI strip.
- Eliminated Right-Edge Clipping Across All Five Listings & Health Tables: Folded redundant side-by-side columns (Web/App sessions under Sessions, Shipped under Returns Rate, ASIN/Period under SQP Search Query, Watchdog and COSMO into one status cell, and Offers/Buy Box/Competitors into one Hijacker cell) and added 2-line action wrapping so Suggested Actions and buttons fit cleanly at 1000x820, 1200x800, and 1400x900 with zero clipping.
- Clearer Priority Suggested Action Labels: Fixed the top Suggested Actions priority deck so staging buttons always read Stage Action alongside Audit rather than repeating Audit & Fix.
- Bundled Direct Seller Central Create Removal Order Flow (Schema 1.1.3): Synced the verified live Create removal order flow (/recoveryui/removal-order/create with exact Liquidations, Dispatch-to address, Dispose, Search SKU/ASIN, and Review steps) directly into the desktop binary alongside the live signed CDN feed.

---

## [3.1.1] — 2027-01-01

### Case Submission Tracking, Actionable Listings & Health & Sidebar Polish
- Fixed Cubiscan Case ID Persistence, Validation & Edit/Cancel Flow: Pinned an always-visible Active Tracked Case card at the top of the Cubiscan Dispute Drawer with clickable Seller Central case links, required valid numeric Case IDs to prevent accidental blank duplicate submissions, preserved typed inputs on errors, and added inline Edit Case ID, Mark Resolved, Reopen, and Cancel controls that accurately restore monthly quota and 60-day cooldown counts.
- Immediate Pending-Alert Clearance & Zero-Login Case Tracking: Logging a Seller Central Case ID on either a Cubiscan fee jump or an Open FBA Claim now immediately clears the item from pending warning counts across Overview, Monitor, Fees & Claims, and proactive alerts, moves it into a dedicated Tracking filter with clickable View Case links, and automatically monitors verified Inbox Amazon replies and SP-API reimbursement payouts (Awaiting Reply, SLA Overdue, Promised but Not Paid, and Resolved).
- Actionable Listings & Health Across All Five Sub-Tabs: Added a zero-token Priority Suggested Actions deck at the top of Listings & Health plus concrete per-row Suggested Action guidance and 1-click Stage Action, Audit, Check Claims, and Seller Central controls across Featured Offer & Traffic, Return Defects, Brand Analytics SQP, Listing Guard & Search Quality, and Account Health & Hijackers (including direct Listing Restriction approval links).
- Exception-Only Sidebar Badges & Bundled Flow Sync: Removed the idle green indicator dots on Accounting and Settings -> Safety Limits so sidebar indicators stay strictly exception-only, and synced the latest Seller Central Weights and Dimensions wizard steps (schema 1.1.2) into the bundled desktop binary.

---

## [3.1.0] — 2027-01-01

### Zero-Reinstall Signed Seller Central UI Flows & Live Drift Refinements
- Ed25519-Signed Zero-Reinstall Seller Central Flow Feed: Added a cryptographically signed static CDN overlay (feeds/seller_central_flows.json) using the isolated RFC 8032 Ed25519 feed key so Seller Central UI wording shifts and Seller Assistant cutovers update live without waiting for a desktop installer release.
- Fail-Closed Signature, Path & Anti-Rollback Verification: Verified every remote flow overlay for valid Ed25519 signature, strict relative-path-only URLs bound exclusively to your official marketplace Seller Central host, zero retired 404 routes, and monotonic verified-date anti-rollback, caching verified overlays offline in agent_state.sqlite3 and falling back cleanly to bundled defaults on any error.
- Dynamic Live Flow Rendering & Refresh Control: Wired Cubiscan Dispute Drawer, Open Claims, Special Events, and Guided Action Queue cards to consume the live verified flow overlay automatically on scope changes, and added a Seller Central UI Flows status row (Signed CDN or Bundled badge, verified date, and Refresh Flows button) under Settings -> Updates.
- Live Seller Central UI Refinements & Public CI Audit: Folded live verified UI updates (Actions -> Create promotion on Manage Promotions and Inventory Defect and Reimbursement at /inventory-reimbursement/overview) into the registry and extended Public CI to verify feeds/seller_central_flows.json Ed25519 signatures and relative paths automatically on every push.

---

## [3.0.5] — 2027-01-01

### Schematic Seller Central Click Paths, Inline Copy Chips & Live URL Fixes
- Schematic Step-Chip Flows Across Manual Workflows: Replaced long prose filing instructions with scannable tag-and-chevron step chains (WorkflowStepRail) featuring distinct pills for Seller Central links, option selectors, action buttons, measurement units, and 1-click Copy buttons with inline Copied confirmation.
- Cubiscan Dispute Drawer Upgraded for Live Seller Central Wizard: Added structured baseline Suggested Length, Width, Height, Weight, and Seller Central unit selectors (FT/IN/CM and KG/LB) to Cubiscan packets so Step 1 (FC Re-Measurement with Dimensions or Weights toggle) and Step 2 (Fee Reimbursement without re-measurement) provide exact 1-click copyable values matching Amazon's multi-step Weights and Dimensions wizard, with the free-text brief available in a collapsible reference panel.
- Inline Filing Guides for Open FBA Claims & Clawbacks: Added expandable How to File step-chip rails on Open Claims and disputable Special Financial Events covering 60-day FC Lost/Damaged claims, 45-to-120-day Refund-Without-Return claims (with a direct Defect and Reimbursement Portal shortcut), and Reimbursement Re-Evaluation disputes.
- Fixed Dead Seller Central 404 Links & Updated Guided Action Tasks: Replaced dead Seller Central links (/sellercoupons and /fba/fulfillmentinventory/removal) with live /manage/promotions, /manage/fba-inventory, /amazonsell/manage-products, and /help/center destinations across Action Queue guided tasks, Fees & Claims, and Seller Central shortcuts, backed by a central versioned seller_central_flows.json registry.

---

## [3.0.4] — 2026-12-31

### Streamlined Navigation, Consolidated Screens & Reduced Visual Clutter
- Flatter Zero-Scroll Sidebar & Menu Realignment: Rebuilt the left navigation into a 22-row, always-visible 2-level menu with zero expand/collapse arrows and no vertical scrolling at 1400x900 or 1280x800, promoted Actions, Assistant, and Activity Log to standalone top-level destinations, moved Safety Limits under Settings, placed Amazon News at the bottom of the menu, and synchronized the desktop system tray menu order.
- Retired Redundant Monitor Summary & Deduplicated Overview: Removed the duplicate Monitor Summary hub and upgraded Overview with 1-line clickable top-exception badges across all five store domains, an on-demand Store Health Check drawer, an explicit Latest Complete Day Morning Pulse header, non-duplicated chart footer comparisons, and automatic payout-alert deduplication.
- Dedicated Actions, Outcomes, Activity Log & Assistant Workspaces: Split the overloaded Assistant hub into focused top-level Actions (Action Queue and Outcomes & ROI with in-drawer 1-click Revert Live), standalone Assistant chat with direct Store Playbook access, and a dedicated System Activity Log with direct links to 7-day and 14-day live impact tracking.
- Tighter Settings & Contextual Safety Limits: Consolidated Settings into five clear sections (Connections, Safety Limits, General, Storage, Updates), organized Connections into Amazon & AI, Marketplaces, and Context & MCP tabs with compact credential slots, isolated unsaved Safety Limits edits from background refreshes, and added contextual Back links when jumping to Safety Limits from Actions or Advertising.
- Cleaner Monitor, Inbox, Accounting & Data Sync Screens: Moved Profitability tabs to the top and embedded Revenue Mix and Daily Trend into the P&L card, collapsed Advertising controls to two rows with clickable target links, hid redundant Fees & Claims summary cards in the Fee Simulator, made the 13-week Inventory cash-flow chart expandable on demand, linked Brand Analytics SQP and Compliance Archive cleanly between Listings, Advertising, and Inbox, added top-level Product Costs and Monthly Expenses tabs plus the global date-range bar on Accounting, and unified Sync Scope and Schedule inside the Data & Sync drawer.

---

## [3.0.3] — 2026-12-31

### Plain-English Nomenclature, Streamlined Menus, Alert Badge Sync & Responsive Controls
- Instant Warning Dismissal & Sidebar Badge Sync: Dismissing any alert on Overview, Payout Forecast, Monitor, or Store Notifications now immediately refreshes Overview and sidebar warning counts, scopes alert counts accurately to the selected marketplace, flags uncertain live Ads actions in red, and removes completed Guided Tasks from pending counts.
- Responsive Controls & Double-Click Protection Across All Views: Upgraded Check Database Health, Optimize Storage, and 50+ async actions, sync controls, and exports across the app with per-button busy states, inline progress spinners, clear completion summaries, and double-click protection so every action gives immediate visible feedback.
- Plain-English Nomenclature Throughout the App: Simplified technical terms across Settings, Accounting, Data & Sync, Assistant, and Monitor into everyday language (such as Synced Amazon History, Keep All History Locally, Cost & Profit Tracking, Syncable Reports, Safety Limits, and Activity Log), keeping policy and technical notes inside info tooltips.
- Simplified Sub-Tabs & Cleaner Navigation Hierarchy: Preserved the flat, always-visible 2-level sidebar while streamlining Advertising from 9 tabs to 5, Fees & Claims from 6 tabs to 4, and Data & Sync into 5 core tabs plus an Advanced menu, consolidating Compliance Archive uploads into Inbox, removing redundant desktop chat buttons, and removing noisy static count pills from sidebar links.
- Database Maintenance, Backup Restore & Backend Hardening: Fixed silent backend errors when toggling Cost & Profit Tracking or logging backup history, expanded database integrity checks across all five local databases with free-space verification and sync-conflict guards for Optimize Storage, hardened live backup restores with safe ingestion pause and reload, restarted background sync scheduling after storage folder moves or resets, and fixed Monitor Summary health findings and Amazon News Deprecations filtering.

---

## [3.0.2] — 2026-12-31

### Silent Post-Upgrade Migration Retry & Direct Fee Jump / Exception Sub-Tab Routing
- **Silent Post-Upgrade Migration Retry:** Read requests now automatically retry while the local warehouse finishes pre-upgrade backups and startup migrations, replacing transient `Accounting load error` toasts with a calm startup progress banner until your data appears.
- **Direct Fee Jump & Exception Sub-Tab Routing:** Clicking a **Fee Jump** row in **Monitor → Summary** (or the **Fee Jumps** pill/box on **Overview**) now opens **Monitor → Fees & Claims → FBA Fee & Cubiscan Drift** directly instead of **Open Claims**, and other Monitor Summary exception rows (**Budget Cap**, **0-Order**, **Damaged Returns**, **Featured Offer**) route straight to their matching sub-tabs.

---

## [3.0.1] — 2026-12-31

### Configurable 72h Dismissal Snooze, Uniform Release Notes Style & UI Race Fixes
- **Snooze-Based Suggestion & Alert Dismissals (Default 72h):** Dismissed Action Queue suggestions and Store Notifications now snooze for a configurable duration (`dismissal_snooze_hours`, default `72` hours, adjustable from `0h` to `30d` in **Settings → Display**) instead of permanently hiding still-valid issues. Once the snooze elapses, valid suggestions preserve the previous dismissal in History and re-create a fresh revision with updated metrics (with `0h` snooze on expired-cleared cards), and snoozed Store Notifications automatically reopen with updated details.
- **Uniform Release Notes Typography:** Standardized the in-app **Settings → Updates → Release Timeline** renderer and release publisher to one consistent style across all past and future releases (clean semibold lead-in labels with regular body text and zero raw asterisks or erratic bolding).
- **UI Poll-Race & CI Reliability Fixes:** Guarded Guardrail Limits against stale-poll overwrites, prevented Cancel-after-Resume button click races in Data & Sync, and hardened GitHub Actions QA concurrency and workflow triggers.

---

## [3.0.0] — 2026-12-31

### Uninstall-Proof Storage, Pre-Upgrade Encrypted Backups, PPC Optimizer v2, 2027 Financial Parity & Probabilistic Forecasting
- **Uninstall-Proof Windows Storage & Automatic In-Place Migration:** Decoupled packaged Windows storage from the NSIS install directory into `%LOCALAPPDATA%\AmazonSellerAgentData\data\`, with atomic first-boot migration (`sqlite3.backup()` WAL checkpoint + `PRAGMA quick_check` + SHA-256 verification of `vault/`, `backups/`, and `compliance_inbox/`) so future uninstalls or reinstalls never delete your local databases or vault. Packaged Windows `--mcp-stdio` resolves the exact same persistent directory, and macOS custom data folders in `agent_boot.json` are preserved without environment overrides.
- **Instant Non-Blocking Boot & Automatic Pre-Upgrade Encrypted Backups:** Vectorized HMAC-SHA256-CTR Encrypt-then-MAC (`AMZKC1`) encryption enables fast automatic fail-closed encrypted backups (`pre-upgrade-v<from>-to-v<to>-*.enc`, retaining the latest 3 pre-upgrade snapshots separately from 7 daily backups) whenever an app upgrade runs, while `/api/health` responds immediately (`HTTP 200 migrating`) during background database migrations.
- **PPC Optimizer v2 & Unified Amazon Ads API v1 Parity:**
  - Upgraded bid optimization with **Empirical-Bayes RPC shrinkage**, **Gamma-Poisson CVR**, 7-day PPC attribution maturity (distinct from 14-day Ads backfill) plus a raw 0–7d emergency bleeder stop-loss, promo-window prior exclusion, and accurate per-context stacked Max CPC ceilings (Consumer, Amazon Business, and Video Spotlight — honoring `RULE_BASED_BIDDING` mutual exclusivity and excluding `budgetRules`).
  - Added first-class manual Product Target optimization (`AUTO` campaigns locked by default, own-catalog ASIN protection), ASIN-level Buy Box % (`>= 80%`) + stock-cover gates on `SCALE_UP`, destination negative & paused ad-group guards on `HARVEST_UP`, and new safety-gated actions: **`ADD_NEGATIVE_PHRASE`** (2–4 words, `>= 60d` history, plural-aware zero-blast check across converting terms & active positive keywords, disabled on `ja-JP`), **`DISABLE_OFF_AMAZON_REACH`**, **`PAUSE_AD_EXTENSION` / `OPT_OUT_AUTO_VIDEO`**, and paired zero-sum **`UPDATE_CAMPAIGN_BUDGET`** reallocations.
  - Added shared Ads write guardrails (modifiable-field allowlist, HTTP `207` index bounds validation, currency-aware zero-decimal JPY ceilings, and fail-closed `EXECUTION_UNCERTAIN` read-back verification) plus Unified Ads Reporting v1 (`/adsApi/v1/*`) readiness ahead of Amazon's June 30, 2027 Legacy v3 / Marketing Stream v1 retirement.
- **2027 Financial Parity & Settlement Accuracy:** Eliminated double-counting across completed-month Close Bridges and cockpit settlement counts when combining Finances v0 groups with Settlement V2 reports, preserved same-day `Standard Orders` + `Invoiced Orders` payouts separately, drained multi-batch Finances transaction index backfills completely, handled HTTP `404`/`410 Gone` gracefully ahead of Finances v0 retirement, upgraded global `transfers_2024-06-01` pagination, extracted `PaymentsContext` account tails and `AmazonPayContext` store metadata on `DebtRecovery` events, and guarded brand-new Jan 1–2 stores against synthetic December EOM snapshots.
- **Probabilistic Inventory Forecasting & Split Amazon vs. Business Runway (`formula_version 2026.26.0`):** Fixed sparse-day stockout velocity inflation and non-buyable active-demand OOS suppression; split pure-Amazon **`gold_inventory_runway`** (zero private supplier lead-time leakage when MCP COGS exposure is OFF) from private **`gold_biz_inventory_restock`** (probabilistic safety stock with Poisson variance floor and damped seasonality across Track A FBA transfers and Track B Factory POs); upgraded **`gold_asin_return_defects`** to 4 non-conflated VoC columns (`return_events`, `returned_units`, `refunded_units`, `financial_refund_dollars`); and added local FBA & AWD fulfillment-center lookup labels.
- **Listing Defense, 7-Locale NFC Keyword Linter & Local Main-Image QA (`Monitor → Listings & Health`):** Replaced UTF-16 character counts with accurate UTF-8 byte counters (`500B` JP / `249B` NA+EU) and 7-locale NFC backend keyword linting (word-boundary promo checks so `"BPA-free"` is never misflagged as `"free"`), cached `< 30 KB` gzipped distilled SP-API Product Type schemas with checksum verification, joined real SKUs & sanitized official links on Listing Restrictions, and added a 100% local drag-and-drop `<canvas>` Main-Image QA checker (`RGB >= 250` white background, zoom resolution, aspect ratio, and frame fill).
- **Security & MCP COGS-OFF Isolation:** Blocked HTTP `302` presigned redirect SSRF and bounded gzip decompression against zip/gzip bombs, hardened AMC presigned URL allowlists & identifier validation (strictly SP-only templates), banned unauthorized payment-initiation paths, and enforced strict COGS-OFF redaction across all 18 MCP tools, saved report resources, and `gold_biz_inventory_restock`.

---

## [2.59.1] — 2026-12-31

### Pre-v2.59.0 Upgrade Stability & Resilient Native Updater Recovery
- **Pre-v2.59.0 SQLite Index Order Fix:** Deferred creation of `transaction_status` and `financial_event_group_id` indexes until after idempotent `ALTER TABLE` migrations complete on legacy databases.
- **Resilient Startup & Native Updater Recovery:** Decoupled in-app updates from local warehouse boot health checks so users can always inspect versions and trigger recovery updates cleanly even if the backend is initializing, and eliminated a transient `Accounting` boot-race JSON parse error.

---

## [2.59.0] — 2026-12-31

### Stateless MCP (`2025-11-25` / `2026-07-28`), Unified Tool Registry, Data Kiosk 2025 & Saved Reports
- **Unified Tool Registry & Stateless MCP Server (`18` Tools · `6` Skills):** Aligned built-in AI Assistant and Local MCP tools behind a single unbypassable `ToolExecContext` registry supporting stateless MCP `2025-11-25` / `2026-07-28`, progressive domain skills (`payout-close-and-accounting-bridge`), saved deterministic briefings (`amz-agent://reports/recent`), and `llms-install.md` / Claude & Gemini extension manifests.
- **Expanded 2025–2026 Amazon Surfaces (`232` Cataloged Surfaces):** Added Brand Metrics, Data Kiosk 2025 schema support, Featured Offer Expected Price (FOEP), Subscribe & Save forecasting, and Completed-Month Close Bridge automation.

---

## [2.58.0] — 2026-12-30

### Non-Blocking Upgrade Boot, SP-API Orders v2026-01-01 & 2027 Fee Schedule Awareness
- **Orders API `v2026-01-01` & 2027 Fee Calendar:** Migrated order sync and MFN capability discovery ahead of Orders v0 retirement, added 2027 US FBA & AWD storage/aged-surcharge schedule awareness, restored AWD/Inbound/Ads Billing/EU Payout reads, and introduced non-blocking startup migration handling.

---

## [2.57.0] — 2026-12-30

### Payout Visor, End-of-Month Inventory Snapshots, Listing Quality Audit & Seller Central Parity
- **Payout Visor & Credit Card Charge Alarms (`Monitor → Profitability → Settlement Payouts` & `Overview`):** Forecasts your next biweekly settlement payout (Expected vs. Conservative scenarios), maps DD+7 deferred-fund release schedules, projects next-cycle fixed fee & monthly Ads invoice sweeps (`Next Cycle Watch`), detects direct credit-card vs. Seller-balance Ads billing, displays payout bank tails & trace IDs, logs historical negative payouts / `DebtRecovery` events, and fires a `CRITICAL` proactive alert + native desktop OS notification whenever a negative payout (credit-card charge risk) is projected.
- **Accrued vs. Cash Bridge (`Monitor → Profitability → Store P&L Statement`):** Added an **Accrued vs. Cash** view reconciling Period Net Proceeds against Actual Cash Transferred across Deferred Holds, Open Settlements, and Prior-Cycle Payouts.
- **End-of-Month (EOM) & Point-in-Time Inventory Snapshots (`Monitor → Inventory → Snapshots & EOM Valuation`):** Automatically freezes deduplicated FBA + AWD physical counts in your marketplace's local timezone (`America/Los_Angeles` for US), reconciles closed months against Amazon's monthly FBA Inventory Ledger, flags cutoff anomalies (AWD-to-FBA overlap, timestamp skew, compressed windows), joins effective-dated Landed COGS & FOB cost dynamically from `internal_accounting.sqlite3` without writing private costs to `warehouse.sqlite3`, supports manual on-demand snapshots, and exports a formula-sanitized **28-column Accountant Valuation CSV**.
- **Listing Snapshots, Revision History & 5-Pillar Quality Audit (`Monitor → Listings & Health → Catalog Guard`):** Added an **Audit & Snapshots** drawer scoring every active SKU deterministically (`0–100`, Grade `A–F`, zero LLM tokens) across Compliance & Attributes, Media & Visuals, Rufus / COSMO Readiness, Search Funnel (SCP/SQP), and Return & Voice Alignment, with Pinned vs. Live diffs, field change history (`listing_revision_history`), **Compliance / Defect Fix** vs. **Conversion Hypothesis** tagging, and 1-click guided proposal staging.
- **Cubiscan Fee Defense Accuracy, Unclipped Default Layout & Guided Filing Steps (`Monitor → Fees & Claims`):** Isolated `< $10` Low-Price FBA promos and scheduled US fuel/peak surcharges to eliminate false-positive fee jump alerts, added Before vs. After measured dimension proof, renamed `90d Left` to **Claim Window (Before 90d Expiry)** with oldest order dates, collapsed `$0.00` retired/stickered SKU rows behind a toggle so **History / Dispute** buttons never clip at default `1400px` widths (plus visible horizontal scrollbars on wide tables), and added an inline 4-step manual Seller Central filing guide.
- **Seller Central Parity, Hidden Dataset Surfacing & Sync Resilience:** Surfaced FBA Storage Utilization Ratio (SUR), Low-Inventory-Level fee exemptions, Restock & Aged Removal recommendations, Inbound Receiving Tracker, Advertising Portfolio filters & Ad Group/SKU breakdowns, SCP Funnel, Customer Feedback topics, Loyalty & Market Basket, and Storefront Participations; added lightweight 1-click **Amazon Web Only** Seller Central deep-link strips across Monitor views; fixed AWD/FBA handoff dedup and `GET_REFERRAL_FEE_PREVIEW_REPORT` timeout handling; sorted **Action Queue** History newest-decided-first with clear expiration notes on **Clear Expired**; and eliminated a `Cancel`-after-`Resume` race in **Data & Sync**.

---

## [2.56.1] — 2026-12-30

### Instant Progressive Startup, Calm Post-Update Loading State & 8x Faster Status / Hub Refresh
- **Progressive Independent Data Loading (Zero Manual Refresh Needed):** Replaced the all-or-nothing startup `Promise.all` with independent progressive hydration so **Data & Sync** and **Overview** populate immediately the moment their own responses return; stopped sidebar tab switches from aborting an in-flight boot load for the same storefront/window; and added automatic background retry on transient startup locks so data always loads without clicking Refresh.
- **Calm Post-Update & Initial Warehouse Loading State:** Replaced the `0 B · 0 rows` / `0 / 165` empty-table flash during initial load with a reassuring loading strip (confirming your existing database is intact immediately after an app update), `Loading…` card placeholders, and explicit table loading rows inside **Datasets** and **Calculated Metrics**.
- **8x–40x Backend Startup & Hub Speedup:** Moved cold-start OS disk-encryption inspection (BitLocker / FileVault) off the synchronous `/api/status` critical path, memoized fallback CNY FX lookups and pre-parsed shipment lines once in SAT Decree 810 shadow calculations (eliminating thousands of redundant SQLite open/close cycles), and skipped heavy SAT PN15 shadow aggregation inside the **Monitor Summary** hub endpoint.

---

## [2.56.0] — 2026-12-30

### Aligned Non-Foldable Sidebar, Uniform Navigation, Balanced Layouts, Action Clarity & Seller Central Data Parity
- **Static Aligned Sidebar & Uniform 1st-Level Navigation:** Removed foldable sidebar chevrons so every top-level and child right-rail badge, dot, and counter aligns flush on one clean vertical rail with zero duplicate parent/child badges; added an explicit **Summary** child under **Monitor** (`Monitor / Summary`) and unified all five parent menus (**Monitor**, **Assistant**, **Accounting**, **Data & Sync**, **Settings**) to route consistently to their first child with active highlighting strictly on the active leaf screen.
- **Balanced Layouts Across Profitability & Overview:** Eliminated vertical dead space beneath Daily Ordered Sales on **Monitor → Profitability** by stretching the split layout and adding a **Revenue Allocation & Period Mix** panel plus boxed top-strip cards with live **Amazon Payments Balance** (`Total / Available / Deferred`), and balanced **Overview**'s trend chart column with a compact **Chart Window Summary Footer** (`Daily Avg`, `Peak Day`, `Window Units`, `Blended TACoS`).
- **Action Queue Disabled-State Clarity & Clean Headers:** Added always-visible inline explanations beside greyed-out Approve/Apply buttons (`Expired >72h`, `Guardrail Blocked`, `Multi-Store Rollup`, or `Guardrails Unconfirmed`) paired with 1-click contextual recovery links (**Re-run PPC Optimizer**, **Re-run Store Health Check**, **Open Guardrails**), removed duplicated priority prefixes from group headers, and separated actionable vs. expired counts in batch selection.
- **Payments, Settlements & Deferred Holds Ledger Truth:** Chunked SP-API `financialEventGroups` into `<=175`-day windows with clean `NextToken` pagination, raised `daily_refresh` settlement lookback to `>=45` days so biweekly payouts close cleanly, corroborated closed payouts from settlement flat-file totals, wired live Finances `2024-06-19` balances into Morning Pulse and Profitability, and refreshed deferred financial holds as clean scope snapshots so released holds prune automatically.
- **Sales, Advertising, Inventory, Account Health & Alert Parity:** Fixed Data Kiosk ASIN-day grain integrity and canonical deduplication so child-ASIN sales match Business Reports exactly; enforced strict 7-day attribution parity on Overview Ads KPIs, date-scoped Advertising search-term waste, hybrid 24-month SKU Economics fallback for full-year TACoS and P&L alignment, and clean Unified Ads Reporting v1 payloads without silent v3 fallback; deduplicated AWD-to-FBA in-transit stock overlap, scoped Overstock strictly to FBA excess, surfaced FBA `366–455d` / `456+` aged units and monthly AIS surcharges plus AWD auto-replenishment (`FBA ASDN`) tracking; fixed Account Health `performanceMetrics` list parsing (AHR score, ODR order/defect denominators, all 10 policy categories), scoped Hijacker Watch / Listing Issues / Catalog Guard strictly to active SKUs with exact New-condition matching, windowed Return Defects and latest-week SQP, normalized Orders `2026-01-01` fields, and deduplicated / auto-reconciled resolved Proactive Alerts.

---

## [2.55.0] — 2026-12-30

### Zero-Flash Startup Theme, Single-Scrollbar Overlays, Compact Sidebar & Multi-Screen Layouts, Faster Ads Refresh & Table Format-Drift Alerts
- **True Zero-Flash Startup Theme Across Ephemeral Ports:** Injected the saved Light/Dark/System theme attributes directly in `GET /` HTML (`index.html`) before first paint—completely immune to ephemeral desktop port changes—and deferred Tauri main-window reveal until backend navigation completes.
- **Single-Scrollbar Drawers & Modals:** Replaced `body`-only scroll lock with a unified ref-counted `<html>` + `<body>` lock (`overflow: hidden !important; scrollbar-gutter: auto !important`) plus exact scrollbar-width compensation across all slide-over drawers, the Table Inspector, Confirm Dialogs, Command Palette, and Session Lock overlay so the outer viewport scrollbar completely disappears whenever an overlay opens.
- **Reworked Compact Sidebar Menu & Multi-Screen Layout Pass:** Removed the left chevron gutter so every top-level menu item aligns flush left with right-side expand chevrons and unmistakable `+25px` child indentation; slimmed the sidebar (`214px`) and toolbar (`44px`), widened `.page-body` to `1520px`, paired Overview's Daily Trend bars (left) with Store Notifications (right), paired Data & Sync's Sync Plan/Queue beside Store Data Timeline, fit all 9 Advertising tabs cleanly on one row, moved Accounting Add/Edit COGS and OpEx forms into slide-over drawers so tables appear immediately above the fold, and condensed repetitive headers into `(i)` tooltips across screens.
- **Amazon Ads Daily Refresh Burst-Submit Speedup:** Promoted fresh queued `ads_report` items to Tier 0 ahead of deferred `awaiting_amazon` polling sweeps and cut initial submit-wait deferral from `90s` to `15s` when sibling Ads reports are queued, submitting all Sponsored Products reports up front so Amazon compiles them in one single parallel wave.
- **End-to-End Typed `fact_*` + `ext_*` Format-Drift Tracking & Store Alerts:** Added `_table_format_fingerprints` header/key tracking across typed core parsers (`fact_store_sales_day`, `fact_asin_sales_day`, `fact_sku_economics_day`, `fact_fba_ledger_month`, `fact_fba_reimbursements`, `fact_ads_*`) logging `TYPED_HEADER_ADDED` / `TYPED_HEADER_REMOVED` into `_schema_changelog`, styled drift/removal badges in amber inside the Schema Catalog Log, and promoted breaking column drops or type drifts into `SCHEMA_FORMAT_DRIFT` Store Notifications.

---

## [2.54.0] — 2026-12-30

### Faster Daily Syncs, Zero-Flash Startup, Drawer & Queue Fixes, Side-by-Side Bar + P&L Layout & Format-Drift Logging
- **Zero-Flash Theme & Version Startup:** Added pre-paint theme initialization (`theme-init.js` + `localStorage`) so Light/Dark/System renders immediately on restart with zero dark-to-light flash, and bound the fallback version readout directly to the bundled app version.
- **Drawer Scroll Isolation & Zero-Stutter Fee Timeline:** Added ref-counted background scroll locking and `overscroll-behavior: contain` across all slide-over drawers to eliminate double scrollbars and background scroll movement, and locked the SKU Fee Structure hover readout strip to a fixed height to eliminate card-gap hover stutter.
- **Major Daily Sync Speedups & Honest Empty Status:** Skipped immutable already-archived months older than the trailing 2 closed months in FBA monthly ledger syncs, deduplicated already-ingested immutable `reportDocumentId`s across `sp_list_done` runs (Settlements & Action Items), applied a 72h cadence to empty non-core async reports during automatic daily refreshes, persisted `EMPTY_OK` cleanly from `dataset_watermarks`, and made all 4 Pullable Tables counters (`data`, `empty`, `not synced`, `failed`) direct clickable filter links with an Empty explanation banner and 1-click **Exclude Empty from Plan**.
- **Sync Queue Jobs Drawer & Sidebar Failed Click:** Sorted failed and active jobs to the top with `All / Failed / Active / Done` filters, removed the 100-row cap, rendered full wrapped details and Copy buttons directly beneath each dataset with zero horizontal clipping, added a **Retry Failed** header button, and wired clicking `N sync failed` in the sidebar footer directly to the Failed queue drawer.
- **Side-by-Side Daily Orders Bar Chart + P&L Statement:** Removed the Waterfall chart in Profitability, switched daily sales/orders charts to vertical bars (with comparison overlays on Overview), placed Daily Ordered Sales bars on the left and the P&L Statement table on the right, and tightened card/panel spacing.
- **Schema Format-Drift Tracking:** Logged `COLUMN_TYPE_DRIFT` and `COLUMN_MISSING_IN_PAYLOAD` events in `_schema_changelog` alongside automatic new-table and new-column detection.

---

## [2.53.0] — 2026-12-30

### Per-ASIN & JPY PPC Economics, International VAT & Damaged-Return COGS, Encrypted Rolling Backups & 2025–2026 SP-API Expansion
- **Per-ASIN / Per-Campaign PPC Economics & Integer JPY Bids:** Upgraded the deterministic PPC Optimizer to resolve unit-weighted ASP, break-even ACoS, target CPA, and contribution margin per advertised ASIN and campaign (preferring reconciled Gold analytics before falling back to store-wide averages), and added zero-decimal currency support (integer yen bids and scaled minimum floors for JPY).
- **International VAT-Exclusive Revenue & Damaged-Return COGS (`formula_version 2026.25.0`):** Added `vat_tax_amount` and `net_sales_ex_vat` columns to daily SKU economics/profitability tables for tax-inclusive marketplaces (EU, UK, JP, AU, TR, AE, SA) so contribution margins and break-even ACoS compute on ex-VAT revenue, and weighted returned-unit COGS credits by each SKU's FBA Ledger damaged/defective share so unsellable returns remain expensed.
- **OS-Vault-Encrypted Rolling 7-Day Local Backups & Startup Auto-Recovery:** Added automated daily crash-safe snapshots of all four persistent SQLite databases compressed and encrypted with an OS-vaulted symmetric key (`backups/backup-YYYY-MM-DD.enc`), startup `PRAGMA quick_check` corruption detection with automatic quarantine and recovery, and manual **Backup Now / Restore** controls in **Settings → Storage**.
- **2025–2026 SP-API Expansion (`165` Pullable Endpoints):** Added native drivers for Promotions (`2025-12-01`) & Seller Action Items (`2026-06-01`), Data Kiosk 120-day forward `economicsPreview` (`2025-03-31`), Finances `listBalances` (`2024-06-19`), and Seller Wallet FX transactions (`fxRateDetails`), and corrected the Orders `2026-01-01` catalog description (`includedData=FULFILLMENT,PROCEEDS`).
- **Desktop Packaging & Verification:** Embedded the Windows WebView2 bootstrapper (`embedBootstrapper`), enabled headless Chromium E2E checks in release CI, and added a stdlib-only unittest check directly inside the bundled Embedded Python 3.13 runtime.

---

## [2.52.0] — 2026-12-30

### Native Desktop Notifications, 13-Week Cash-Flow Table, SAT PN15 Daily FX & Documentation Overhaul
- **Native Desktop OS Notifications & System Tray:** Added native Windows and macOS toast notifications (`tauri-plugin-notification`) for new `CRITICAL` / `HIGH` store alerts and signed updates with a **Settings → Display** toggle & test control, plus **Inbox** and **Amazon News** System Tray shortcuts.
- **13-Week Cash-Flow Breakdown & Supplier Payment Terms:** Added per-SKU supplier payment terms (`PO Deposit %`, `BOL Balance %`, payment terms note) wired into ROWC working capital and 13-week cash-flow curves, plus a collapsible **Weekly Breakdown (13w)** table directly below the chart.
- **China SAT Decree 810 (PN15) Historical Daily FX & PDF Variance:** Upgraded the SAT PN15 shadow estimator to apply date-matched historical PBOC/CFETS CNY rates (`fx_rates_daily`) with coverage badges, a **Year / Q1–Q4** selector, and inline **Amazon SAT PDF (CNY)** comparison inputs with automatic **Variance (CNY / %)** auditing.
- **Inbox, Tables, Accessibility & Backend Reliability:** Added live expiring download-link countdown badges (`Xd left` / `CRITICAL` / `EXPIRED`) and HTML-only `.eml` body fallback; added dedicated **Refunds (Units)** and **Margin (%)** columns in Profitability, `(i)` glossaries across screens, slide-over Queue Jobs drawer, drawer & lock modal keyboard focus traps, confirmation dialogs on destructive deletes, and Reopen controls for compliance notices; hardened scoped MCP queue fallback, side-effect-free `GET /api/analytics/action-outcomes`, Golden Copy audit/URL checks, fail-closed malformed proposal expiry, numeric bid read-back verification, live stock/promo proposal re-evaluation, full-scope paid reimbursement totals, refined Rufus intent matching, and marketplace-scoped catalog diffs & worst-case Account Health rollups.
- **Public Documentation Overhaul:** Updated `README.md`, `SECURITY.md`, and all `docs/*.md` guides to match the 5-database architecture, 17 Calculated Metrics, 162 pullable endpoints, and 13 MCP tools.

---

## [2.51.0] — 2026-12-30

### Concurrent Multi-Chat Workspace, Redesigned Calculated Metrics & Security / Wiring Hardening
- **Concurrent Multi-Chat Workspace & Live Chat List Sidebar:** Added a persistent collapsible **Conversations** rail in **Assistant › Chat** with live running spinners, elapsed seconds, unread completion dots, and per-chat **Stop** controls. Creating a **+ New Chat**, switching threads, or browsing **Prompts** is never blocked while another query runs — enabling true parallel AI queries while the sidebar tracks active job counts.
- **Redesigned Zero-Overflow Calculated Metrics Layout:** Overhauled **Data & Sync › Calculated Metrics** with **All / Amazon Data / Amazon + COGS** filters, search, balanced desktop column widths, flex-wrapped source chips keeping **Rows / Inspect / CSV** visible on-screen, and accurate source-table metadata.
- **Security, Lock & Storage Hardening:** Fixed `catalog_golden_copy` lookup in own-ASIN protection; blocked untrusted `compliance_notices` from built-in AI SQL; wired `email_quarantine.sqlite3` and Inbox/AMC into custom storage-folder switching and graceful WAL shutdown; hardened cold-boot lock metadata, self-lockout prevention, non-Windows/macOS fail-closed unlock, and `--mcp-stdio` session-lock gating; and enabled daily 18-month DPP auto-sweeps with confirmation prompts and Audit Log CSV export.
- **Action Queue, Inbox, Thresholds & Desktop Polish:** Added `EXECUTION_UNCERTAIN` reconciliation (`Mark Verified Live` / `Not Applied (Restore)` / `Dismiss`), preserved `sat_pn15_shadow` across all Inbox POST actions, added localhost OAuth2 PKCE loopback capture + accurate OAuth2 labels, fixed `safety_buffer_days = 0`, added `idle_lookback_days` UI + Rollup override cleanup + AI/MCP threshold context + Accounting/Brand Watch alert reconciliation, fixed packaged `--mcp-stdio` snippets & `backend/` install-root detection, hardened OAuth broker redirect checks, fixed macOS CI deep-sign keychain ordering, and resolved PO supplier-group `colSpan`, AMC region reset, native Tauri exports/links, and semantic badge CSS.

---

## [2.50.3] — 2026-12-30

### Clearer Advertising Campaign Status, Filters & Sorting
- **Campaign State Filters (`Active & Spent` Default):** Added a quick status filter bar above **Monitor › Advertising › Campaigns** (**Active & Spent**, **Enabled**, **Paused**, **Archived**, **All**) so archived `$0` campaigns no longer crowd out live or recently spending campaigns by default.
- **Paused Campaign Activity Clarity (`Last spent` Date):** Clarified why a currently **PAUSED** (or **ARCHIVED**) campaign can still display Spend, Orders, and Sales inside the selected date window by showing a color-coded status badge, a `Last spent <date>` indicator directly beneath it, and an explanatory tooltip on **State & Strategy**.
- **Smarter Campaign Sorting & State Breakdown:** Made **State & Strategy** sortable (`ENABLED` → `PAUSED` → `ARCHIVED`), updated tie-breaking across all sortable columns so `ENABLED` campaigns always rank ahead of `PAUSED` and `ARCHIVED` campaigns, subtly dimmed zero-spend archived rows, and added an `enabled / total` (`paused · archived`) breakdown to the top Campaigns KPI tile.

---

## [2.50.2] — 2026-12-30

### Card Accent Border Polish
- **Seamless Top-and-Left Fading Card Borders:** Extended the thicker `2px` fading accent rim on **Action Queue**, **Inbox**, and **Amazon News** cards smoothly around the top-left corner to cover both the top and left edges with a unified radial fade in Dark and Light themes.

---

## [2.50.1] — 2026-12-30

### Release Notes Formatting & Full Changelog Preservation
- **Fixed Truncated Release Notes & Stray Bold Markers:** Raised the backend release-note limit from 1,500 characters (which previously cut longer patch notes mid-token) to 12,000 characters with line-boundary trimming so full changelogs stay intact.
- **Multi-Section Release Timeline Rendering:** Upgraded **Settings › Updates & Startup** to render multiple section subheadings as clean headers instead of bullets, support inline `code` inside **bold** labels, and strip any stray Markdown markers from release cards, update banners, and desktop notifications.
- **Preserved Ed25519 Signature Metadata in Native Desktop Checks:** Kept the release manifest's Ed25519 signature string attached when merging native desktop update checks so manual **Download & Verify (Ed25519)** remains enabled inside the Tauri shell.

---

## [2.50.0] — 2026-12-30

### Fail-Closed Session Security, DPP Aug 2026 Compliance Controls, Stateless OAuth Broker Blueprint & Cryptographic Ed25519 Installer Verification
- **Fail-Closed OS Lock, Mandatory Passphrase/PIN Fallback & 10-Attempt Lockout:** Removed the fail-open fallback when Windows Hello / macOS Touch ID is unavailable. Added a salted `scrypt` **Local Unlock Passphrase / PIN** stored encrypted in the OS vault (`Settings › Display`), enforced server-side with a **10-attempt, 30-minute lockout** and clear attempt/cooldown feedback in the lock dialog.
- **Strict Local MCP Session-Lock Gating:** Local MCP (`tools/call`, `resources/read`, `prompts/get`) now fails closed (`JSON-RPC -32001`) whenever the desktop session is locked and logs blocked attempts to `mcp_audit_log`.
- **SP-API DPP Aug 2026 Disk Encryption & Retention Controls:** Added live read-only OS full-disk encryption posture detection (**Windows BitLocker** / **macOS FileVault**) in **Settings › Display** and **Settings › Storage**, plus a configurable **18-Month DPP Non-PII Fact Retention Policy** alongside **Self-Authorized Owner Archive Mode (Indefinite)** and guaranteed `>= 12`-month structured audit-log retention telemetry.
- **Stateless HTTPS OAuth Broker Blueprint & PKCE S256:** Enabled PKCE S256 across both SP-API and Amazon Ads OAuth flows and shipped a self-contained zero-persistence Cloudflare Worker reference (`oauth-broker-reference/`) with WAF rate-limiting rules and a 180-day LWA `client_secret` rotation runbook ahead of Seller Central Appstore onboarding.
- **Cryptographic Ed25519 Verification on Manual Installer Downloads:** Upgraded manual installer downloads in **Settings › Updates & Startup** to download and verify the Tauri minisign Ed25519 signature against the pinned public key (`A664F0F430167A29`) before saving to disk, aborting immediately on any tamper or signature mismatch.

---

## [2.49.0] — 2026-12-30

### Morning Cockpit, Dual-Mode Ledger Truth, Parent-ASIN Rollups, 13-Week Cash-Flow, SAT Decree 810 Shadow Estimator, Zero-AWS AMC & Native OAuth2 Inbox
- **60-Second Morning Pulse & Dual-Mode Ledger Truth:** Added a compact **Morning Pulse** bar on **Overview** comparing the latest complete day against the trailing 7-day daily average and YoY same-weekday (52-week alignment) across Sales (Ad-Attributed vs. Remaining Store Sales with attribution-clock clarity), Contribution Margin (`CM2`) / Net Proceeds, Blended TACoS, and Settlement Cash. Added explicit **Settlement-Verified** vs. **Estimated (Last 72h / Open Settlement)** period truth badges and a **Realized Settlement FX Spread** audit across **Overview** and **Profitability**.
- **Parent-ASIN Variation Rollups & Review-Split Watchdog:** Added expandable **Group by Parent ASIN** toggles across **Profitability (SKU P&L)**, **Inventory**, and **Listings & Health (Featured Offer & Traffic)**, plus a **Variation Review-Split Watchdog** flagging sibling review, star-rating, conversion, and return-defect divergence with an explicit Amazon Section 3 anti-remerge warning.
- **13-Week PO Cash-Flow Curve & Return on Working Capital (`ROWC`):** Extended **Monitor › Inventory › Restock & PO Planner** with a 13-week working-capital cash-flow projection (30% PO Deposit / 70% BOL / Freight timing vs. DD+7 settlement inflows), peak cash trough indicator, and per-SKU `ROWC %`.
- **China SAT Decree 810 (PN15) Quarterly Shadow Estimator:** Added a 4-quarter fulfillment-date CNY reconciliation table using stored PBOC/CFETS CNY parity inside both **Monitor › Listings & Health › Compliance** and **Inbox › Compliance Archive** to cross-check Amazon's quarterly SAT PDF before filing.
- **Zero-AWS Self-Serve Amazon Marketing Cloud (`AMC`, $0 Tier):** Added an opt-in **AMC ($0 Self-Serve)** tab in **Monitor › Advertising** that discovers self-serve AMC instances via `GET /amc/instances`, runs 3 curated read-only templates (5-Year New-to-Brand `amazon_retail_purchases`, Paid-to-Organic 12-Month CLTV, and `shopperCohortBidding` Lift), downloads results directly over HTTPS `downloadUrls` (zero AWS S3 required), and caches them locally.
- **Native OAuth2 PKCE Inbox Providers:** Extended **Inbox** with read-only **Microsoft Graph (`Mail.Read` OAuth2 PKCE)** for Microsoft 365 / Outlook.com and **BYO Gmail (`gmail.readonly` OAuth2 PKCE)** routed through the same isolated `email_quarantine.sqlite3` database, SPF/DKIM/DMARC sender gate, and warehouse reconciliation engine.
- **Upgraded Automated Privacy & Code Hygiene Audit:** Expanded pre-commit, release-bundle, and public CI audits to block internal development-tool and review-process traces in addition to secrets, private business hashes, and PII.

---

## [2.48.0] — 2026-12-30

### Unified Read-Only IMAPS Inbox, Executable Guardrail Hardening, Upgraded Universal Skills & Precision Card Redesign
- **Top-Level Inbox (Read-Only IMAPS TLS `:993` + Self-Hosted Stalwart VPS Guide):** Added a unified top-level **Inbox** screen next to **Amazon News** combining read-only IMAPS TLS (`:993`) sync, manual `.eml`/PDF/CSV drop-inbox ingestion, and a built-in inbound-only Stalwart Mail Server VPS setup guide (Docker Compose + receive-only DNS MX/SPF/DMARC).
- **Dedicated `email_quarantine.sqlite3` Isolation & 3-Tier Sender Verification:** Stored all email data in an isolated 5th local SQLite DB unreachable from LLM/MCP SQL queries; verified `Authentication-Results` (`SPF`/`DKIM`/`DMARC`) into `VERIFIED_AMAZON`, `UNAUTHENTICATED`, and `SPOOF_RISK`; auto-archived allowlisted direct attachments (`.pdf`/`.csv`/`.txt`/`.xml`, `<= 25 MiB`) only on verified mail; paired allowlisted Seller Central portal links with an inline **Attach Downloaded PDF/CSV** dropzone; enforced 365-day raw body auto-purge while retaining SAT Decree 810 & compliance PDFs until manual delete or Disconnect & Purge.
- **Deterministic Store Reconciliation:** Cross-checked verified Case IDs, Reimbursement IDs (flagging **Promised-Not-Paid** cases after 5 days), Order IDs, ASINs, Fee Change Events, and SAT Decree 810 notices directly against local warehouse & analytics tables.
- **Executable Guardrail Hardening:** Added always-on **Own-Catalog ASIN Negative Exclusion**, user-editable **Protected Exact Terms** (normalized exact equality, never substring), **Graduation Min Destination Clicks** delivery validation, and optional **Lock AUTO Campaign Bid Edits** across the PPC optimizer, AI/MCP staging, and live pre-flight checks.
- **Upgraded Bundled Domain Skills (`amz-agent://skills/*`):** Refined auction-time effective bid, attribution maturation vs. fetch freshness, non-binomial attribution index, quiet-period baseline churn controls, and ASIN ownership rules, and added multidimensional report coverage, Search Terms vs. SQP separation, non-subtractive organic revenue, parent/child grain transitions, inventory availability vs. ownership, return measure separation, and causal inference rules.
- **Precision Dossier Card Aesthetic:** Replaced generic curved 3px colored left-border card stripes across **Inbox**, **Amazon News**, **Action Queue**, and **AI Chat** with machined inset bevels, straight top-edge precision hairlines, subtle directional washes, monospace eyebrow rails, and borderless editorial AI Assistant canvases in Dark and Light themes.

---

## [2.47.0] — 2026-12-30

### Persistent Non-Blocking Amazon Ads Collector, Action Queue Cleanup & Uniform Bold Navigation
- **Persistent Non-Blocking Amazon Ads Async Report Collector:** Persisted submitted Amazon Ads async report IDs in local SQLite (`pending_async_reports`, 24-hour TTL) and introduced a non-blocking `Awaiting Amazon` queue state (`awaiting_amazon`). Reports that stay `PENDING` on Amazon past 90 seconds release the worker so other SP-API and Ads datasets finish immediately, then sweep automatically every 60 seconds using the exact same `reportId` across restarts without duplicate report requests or 8-minute timeouts.
- **Honest Ads Unified Reporting v1 Diagnostics:** Recorded explicit per-dataset status details when an Advertising profile lacks Unified Reporting v1 access (such as `ads_sp_campaign_hour` hourly dayparting) instead of showing an unexplained empty table.
- **Action Queue `Clear Expired` Button:** Added a 1-click **Clear Expired (N)** action in **Assistant › Actions** backed by the themed confirmation modal to dismiss stale proposals older than 72 hours while keeping fresh proposals untouched.
- **Live `Awaiting Amazon` Queue Visibility:** Updated **Data & Sync**, Store Readiness, sidebar progress badges, and the system tray tooltip to track and display `awaiting Amazon` reports cleanly alongside active and queued jobs.
- **Uniform Bold Top-Level Sidebar Navigation:** Applied consistent bold primary typography (`font-weight: 650` / `700` active) across all top-level sidebar items (**Overview**, **Monitor**, **Assistant**, **Amazon News**, **Accounting**, **Data & Sync**, and **Settings**) above lighter child sub-items.

---

## [2.46.3] — 2026-12-29

### Toast Copy Action, Complete Failure Audit Logging, Flat Action Cards & Manual Task Playbooks
- **Copy Button on Error & Status Toasts:** Added a 1-click **Copy** button immediately before **Dismiss** on the floating notice banner so error messages and diagnostics can be copied cleanly before dismissing.
- **Complete Audit Logging for All Failed Executions & Reverts:** Recorded every pre-flight and live execution or revert failure (including expired `>72h` proposals, guardrail blocks, missing credentials/profiles, invalid states, and API rejections) as non-routine `EXECUTION_FAILED` / `REVERT_FAILED` rows in **Assistant › Audit Log**, and ensured failed credential/profile lookups cleanly release execution locks instead of stranding proposals.
- **Accurate 72-Hour Expiry Hydration:** Synthesized missing `expires_at` timestamps from `created_at + 72h` on older proposals so expired items consistently show the red `Expired` badge and disable live execution before clicking; updated stale `"Store Analyst"` copy to `"AI Assistant"`.
- **Flattened Action Queue Cards & Guided Task Instructions with Links:** Removed nested bordered sub-cards inside Action Queue cards so every section aligns on one crisp vertical rail, and added numbered **Manual Steps** with direct marketplace-aware Seller Central and Amazon Product Page links for every Guided Task in both Action Queue and AI Chat.

---

## [2.46.2] — 2026-12-29

### Sidebar Command Menu Hierarchy Polish
- **Bold Top-Level Command Menu:** Elevated top-level primary navigation items (**Overview**, **Monitor**, **Assistant**, and **Amazon News**) with bold primary typography and clear visual separation above child sub-items.
- **Cleaner Top Sidebar Header:** Removed the redundant small `COMMAND` section label above the top-level navigation menu.

---

## [2.46.1] — 2026-12-29

### Styled In-App Confirmation Dialogs & Word-Boundary Chat Titles
- **Replaced All Native Browser Confirm Dialogs:** Replaced all 8 browser `window.confirm` popups (which displayed `127.0.0.1:<port> says` in the desktop WebView) across **Assistant › Chat**, **Assistant › Actions**, and **Settings** with a unified theme-aware in-app confirmation modal supporting Escape-to-cancel, backdrop click, explicit action verbs, and destructive focus safety.
- **Clean Word-Boundary Chat Titles:** Fixed auto-generated chat conversation titles so long first prompts truncate cleanly at the last complete word with an ellipsis (`…`) instead of cutting words in half.

---

## [2.46.0] — 2026-12-29

### Upgraded AI Domain Skills, Analytical Rigor Playbooks & Store Context Import/Export
- **5 Bundled Domain Skills Shared Across Built-In AI & MCP:** Upgraded the bundled domain skill pack (`amz-agent://skills/*`) with a dedicated SQP × PPC, Listing Defense & Analytical Rigor skill covering SQP Advantage Indices, Long-Tail/Rufus Discovery Gap, 2-Week Non-Brand SQP Decay, Project Starfish 14-day Golden Copy catalog diffing, COSMO 15-relation scoring, `CPC <= Effective Bid` clock invariants, bid headroom (`>=97%` binding ceilings), 7-day attribution maturity splits, AUTO churn baselines, unbounded `purchases_7d / clicks` handling, two-signal return attribution (physical damage vs. `NOT_AS_DESCRIBED` / `POOR_FIT`), and thin Sales & Traffic pull detection.
- **2025–2026 PPC, Fee-Defense & API Playbook Accuracy:** Corrected the Sponsored Products Up & Down bidding strategy enum from `DYNAMIC_FOR_SALES` to `AUTO_FOR_SALES` alongside 4-layer effective max bid stacking (`Base × Placement × AMC Audience × Strategy`), Dual Cost Basis (EXW Manufacturing Cost vs. FIFO Landed COGS vs. Net Sales Proceeds), manual 90-day Cubiscan rules, 2026 FBA price/thickness/AWD 70% ARR fee rules, NARF vs. Local FBA separation, and 2025–2026 SP-API/Ads API sunset awareness.
- **Store Context Editor & Markdown Import/Export:** Expanded **Settings › Connections › Store Context** with 6-row editors, live per-field character counters, a combined per-turn token budget badge with soft cost-guard guidance above 3,500 characters, and 1-click **Import Context (.md)** and **Export Context (.md)** controls so private playbooks can be backed up and shared cleanly across the Built-In AI Assistant and connected MCP clients.
- **MCP Capability & Nomenclature Parity:** Updated MCP instructions, prompt templates, and Settings capability badges to reflect all 13 tools and 9 live resources, and aligned remaining AI/MCP descriptions to Calculated Metrics, Raw Amazon Data, Featured Offer, and Amazon News.

---

## [2.45.0] — 2026-12-29

### Amazon News Top-Level Promotion, Structured Card & Diff Presentation, App-Wide Arrow Sweep & Nomenclature Cleanup
- **Amazon News Moved Out of Data & Sync:** Renamed **Amazon FYI** to **Amazon News** and moved it directly under **Command** in the sidebar and `Ctrl+K` command search so **Data & Sync** stays purely focused on Datasets, Calculated Metrics, SQL Explorer, and Schedule.
- **Monitoring Hub Visual Overhaul:** Eliminated mid-word truncated scorecard labels (`NET PROCEEDS (P...`, `HIGH-DEFECT ASI...`) and cryptic `AT RISK / AWD: 0 · 0` values; replaced raw bullet exception strings (`5.46->6.72`, mixed `$` vs. `USD`) with scannable structured exception ledger rows using consistent formatted currency and subtle `Inspect ›` footers.
- **App-Wide Presentation & Arrow Sweep:** Replaced cramped `current → proposed (impact)` monospace lines in Action Queue with a 3-column **Current / Proposed Change / Expected Impact** strip; split **Fee & Rate History** `Before → After` into dedicated **Before** and **After** columns; replaced raw ASCII `->` and noisy inline `→` transitions across drawers, Audit Log Outcomes, Overview cards, alerts, readiness steps, and Amazon News hints with clean before/after pills, en-dashes, and `›` breadcrumbs.
- **Completed Missed Renamings:** Replaced remaining UI/backend `Gold`/`Bronze` labels with **Calculated Metrics** / **Raw Amazon Data**, updated **Calculated Metrics** badges from `AMZ Only` / `AMZ + BIZ` to **Amazon Data** / **Amazon + COGS** with hover tooltips, and updated remaining `Buy Box` alert titles and stale menu paths to **Featured Offer** and current menu names.

---

## [2.44.0] — 2026-12-29

### Ads Async Report Reuse, UX & Contrast Polish, SQLite Performance Indexes, and Desktop Sidecar/Updater Hardening
- **Amazon Ads Async Report Persistence & Longer Poll Window:** Raised the live Amazon Ads report polling ceiling from 4 to 8 minutes and cached timed-out in-flight `reportId`s so slow Amazon Ads reports resume polling directly on retry instead of timing out at 4 minutes and spawning duplicate async jobs.
- **Navigation, Deep-Links & Search Reliability:** Preserved search filters across `focusSubTab` deep-links in Monitor, prevented Profitability → Special Financial Events navigation from reverting back to Fee Drift, added missing `Ctrl+K` quick-search entries (`SQP × PPC`, `N-Gram Radar`, `Hourly Dayparting`, `2026 Fee Simulator`, `Catalog Diff Guard`), and added Escape key & focus management to the Table Inspector Drawer and Session Lock dialog.
- **Theme Contrast, Chart Accuracy & Multi-Store State Safety:** Fixed dark/light active sub-tab pill contrast and light-mode KPI/chart label readability, added `.badge-info` styling, raised `.thresholds-popover` above the sticky toolbar, fixed SVG chart negative horizontal bars, single-point centering, narrow 72h attribution lag labels, gap-free hover hit columns, and zero-series duplicate ticks, fixed local-calendar date presets and marketplace-local 72h attribution lag cutoffs, and cleared stale store data on failed store switches without falling back to single-store readiness in rollups.
- **SQLite Performance & Read-Only Hardening:** Added 8 composite SQLite indexes across core warehouse and state tables (`fact_finances_transactions`, `fact_sku_economics_day`, `fact_fba_inventory_snapshot`, `ingestion_queue`, `analyst_messages`, `dataset_watermarks`, `proactive_alerts`, `action_audit_log`) and enforced `PRAGMA trusted_schema=OFF` on read-only monitoring connections.
- **Desktop Sidecar, Updater & Release Pipeline Hardening:** Preserved session lock state and reloaded the WebView if a Windows update install fails, guarded updater queue pause/resume so idle queues are never unexpectedly resumed, aligned graceful sidecar shutdown timeouts with SQLite WAL checkpoints, captured sidecar crash stderr diagnostics, respected custom macOS `AMAZON_SELLER_AGENT_DATA_DIR`, sorted macOS inside-out deep-signing deepest-first, serialized multi-platform `latest.json` publishing, and added Rust unit tests and Chromium E2E coverage for `v2.40`–`v2.44` screens.

---

## [2.43.0] — 2026-12-29

### Live Amazon Ads Unified v1 & SP-API Orders v2026-01-01 Contracts, Catalog Diff Guard, SAT Decree 810 & MCP COGS Isolation
- **Amazon Ads Unified Reporting v1 & SP-API Orders v2026-01-01:** Implemented the native Unified Reporting v1 request/retrieve schema (`reports[].query.fields`, `Amazon-Ads-AccountId`, `POST /adsApi/v1/retrieve/reports`, multi-part `completedReportParts[].url`, dotted-field normalization, and 14-day hourly window) with clean Reporting v3 fallback; removed invalid `ITEMS` from Orders `v2026-01-01` `includedData`, lifted the 40-order v0 fallback cap, surfaced mid-pagination errors, accepted HTTP `207` Multi-Status on budget usage queries, queried Sponsored Brands keywords via `GET /sb/keywords`, and added `seen_tokens` + page-cap cycle guards across pagination loops.
- **Rate Limiter, Report Reuse & Lock Isolation:** Split Ads report create vs. poll rate buckets, refunded reserved tokens on cancel, refilled tokens at the prior rate before applying `x-amzn-RateLimit-Limit` header updates, fixed single-flight cache thundering herd on leader failure, enforced `dataEndTime` and `reportOptions` matching on SP-API report reuse, and moved upstream spec HTTP fetches outside the SQLite warehouse write lock.
- **China SAT Decree 810, Golden Copy & Hijacker Watch:** Split stem/suffix before filename sanitization so Chinese compliance uploads (`涉税报告.pdf`) succeed, added unique per-upload naming and orphan cleanup, prevented Saturday (`Sat,`) email headers from triggering SAT Decree 810 classification, rejected empty Golden Copy pins, enforced case-insensitive SKU matching, flagged wiped live listing fields and `MISSING_LIVE` listings, extracted `productTypes[0].productType` with `("asin",)` natural keys on Catalog Items, keyed Hijacker Watch by `(marketplace_id, asin)` with case-insensitive seller checks, and reported `UNVERIFIED_OWNER` when the store seller ID is unavailable.
- **Strict MCP COGS Isolation, Local API Hardening & Upgraded PII Scanner:** Tagged sourcing-cost valuation claims as `UNDERVALUED_SOURCING_COST` and blocked `CLM-VAL-*` when `Expose Private COGS & OpEx` is OFF, built `redacted_proposal_ids` from unfiltered proposals, redacted COGS counts in MCP readiness and supplier lead-time notes in MCP runway, rejected cross-site `Origin`/`Sec-Fetch-Site` on `GET /api/*`, kept `GET /api/fyi/feed` strictly read-only, validated `https://` on browser external links, hardened CSV DDE sanitization (`|` and Unicode whitespace) on Accounting exports, and upgraded `privacy_and_pii_audit.py` with UTF-16 BOM, compound-token, JWT/legacy-key, Linux `/home/`, and `.zip` member checks.

---

## [2.42.0] — 2026-12-29

### Financial Math, FX & Dual COGS Unification, SQP-PPC & 4-Layer Bid Accuracy, and FBA Fee-Defense Fixes
- **Unified Store, Monthly & SKU P&L COGS and Signed Fee Preservation:** Aligned Store P&L, Monthly P&L, and SKU Economics to calculate Landed COGS consistently on net sold units (`units_ordered - units_refunded`) with strict `effective_from <= sale_date` matching; removed `abs()` inversions across monthly P&L, P&L Waterfall, and the P&L Statement table so signed fee credits/reversals add back accurately and horizontal totals foot cleanly; wired explicit `exw_idr_unit_cost` overrides across CSV imports, `v1_sku_latest_landed_cogs`, and FBA reimbursement audits; and routed Data Kiosk `FBA Aged Inventory Surcharge` directly into `storage_fee_micros`.
- **Centralized FX & Multi-Currency Accuracy:** Unified FX tables (`CNY == RMB` plus HKD/KRW/CHF/TWD/NZD/SEA/European currencies), propagated live/custom FX overrides into multi-marketplace rollups, converted single-marketplace foreign-currency OpEx and Special Events into reporting currency, stopped shared-currency EUR settlement bleed in single-store YoY comparisons, and included ad-only marketplaces in the by-marketplace table.
- **Exact 4-Layer Bid Math, SP-API SQP Normalization & Dayparting Clarity:** Fixed `LEGACY_FOR_SALES` ("Down Only") so it no longer doubles Top-of-Search bids, included `PLACEMENT_REST_OF_SEARCH` and `PLACEMENT_PRODUCT_PAGE` in max effective bid math, eliminated double-FX CPC fallbacks, and enforced per-marketplace CPC ceilings in rollups; added SP-API `totalQueryImpressionCount` and `[0, 1]` share ratio handling, per-marketplace PPC lookback anchoring, same-stage price and `≤1d` shipping pairing, tightened 2-week purchase-share decay floors, full SQL Discovery Gap sums, multi-currency N-Gram deduplication with stopword preservation inside 2-/3-grams and 72h attribution maturity, and multi-timezone warnings on Hourly Dayparting.
- **FBA Fee-Defense, Cubiscan, AWD & NARF Hardening:** Fixed cubic-centimeter/millimeter volume conversion in `_norm_cuft` (eliminating 1,000,000× cm³ errors), fixed January `:PEAK` (Jan 1–14) vs. `:NONPEAK` (Jan 15–31) chronological ordering and prevented double-deducting Q4 peak surcharges on peak-to-peak fee jumps, queried real `fact_fba_ledger_month` and returned honest `INSUFFICIENT_DATA` on AWD 70% ARR when real auto-replenishment outflow data is absent, separated FBA vs. AWD 365-day aging badges, excluded `IN_TRANSIT`/`CANCELLED` shipments from AWD transfer discrepancies, expanded CA/MX/BR NARF FC prefixes with an `unknown_fc_units` bucket, and normalized prefilled SKU fees and size-tier surcharges in the 2026 Fee Simulator.

---

## [2.41.0] — 2026-12-29

### Live Ads Write & Revert Hardening, Sync Progress Clarity, Advertising v1 Churn Fix & SQLite Concurrency Safety
- **Compact Sidebar Sync Pills & Clear Timeline Refresh State:** Switched sidebar (`Data & Sync`, `Datasets`, and footer) sync badges to compact `%`-only indicators with full processed/done/failed/active/queued breakdowns on hover; aligned page-level `Syncing (finished/total · %)` numerators with `progress_pct` and reset monotonic high-water marks on retries/requeues so percentages never stick high; updated **Store Data Timeline** rows to show `Refreshing` instead of `100%` next to an active spinner; and rendered in-app release notes with clean inline bold/code formatting instead of raw `**` markers.
- **Advertising Sync Churn & Queue Integrity:** Added `400`/`422` Unified Ads v1 backoff and accurate v3 backfill-floor clamping so daily syncs stop churning 22 wasted windows when falling back to 95-day Reporting v3; fixed duplicate `running` queue rows, 24-hour smart-skip timestamp preservation, stale queue row clobbering, 500-row multi-store queue truncation, and marketplace-scoped readiness banners; partitioned `Pullable Tables` KPI counts mutually exclusively (`With Data + Empty + Not Synced + Failed = 162`).
- **Live Amazon Ads Execution, Revert & Rollup Safety:** Fixed negative-keyword deduplication to query the live synced `ext_ads_negative_target_entity` table; enforced the Rollup Read-Only Lock on Store Analyst inline cards and live Apply/Revert handlers; blocked reverting `already_existed` proposals so pre-existing live Ads rules can never be deleted; stopped blindly retrying non-idempotent 5xx Ads writes and marked HTTP `502`/`503`/`504`/disconnects as `EXECUTION_UNCERTAIN`; enforced strict pre-write `/list` verification, structured duplicate-only error checks, `matchType`/`ENABLED` matching, Promo Window Shield on downward `UPDATE_BID`/budget cuts, campaign-scoped negatives, paused-campaign filters, marketplace-local alert dates, and dismissing stale `APPROVED` cards.
- **Locale Decimal Parser & SQLite Concurrency Safety:** Fixed `normalize_locale_decimal` so comma-grouped 4–6 digit integers (`1,234`, `￥1,234`) no longer undercount 1,000× and added Indian lakh/crore, EU multi-dot, and `R$`/`CA$`/`￥` currency parsing; hardened SQLite database wipe against orphaned `-wal`/`-shm` locks on Windows, added `RLock` + read-only connections to Internal Accounting, isolated cross-process Gold rebuild staging tables, and repaired corrupted historical release notes (`v2.39.0`–`v2.40.1`).

---

## [2.40.1] — 2026-12-29

### Idempotent Duplicate-Negative Handling, Unified Sync Percentages & Action Queue Hover Tooltips
- **Idempotent Duplicate Negative Keyword / Target Execution:** When applying a negative keyword, negative ASIN target, or positive keyword live on Amazon Ads and Amazon returns `DUPLICATE_VALUE` (already exists), the app now verifies the existing active rule via paginated `/list` read-back and cleanly marks the action `Applied Live` with its verified entity ID instead of failing with a raw API error. Store Alert Check and Store Health Check also skip already-negated terms and paused/archived campaigns so redundant proposals are not re-staged.
- **Unified Sync Percentages & Exact 162 Pullable Denominator:** Standardized sync batch rounding (`floor` while running) across Overview (`Syncing (142/162 · 87%)`, `View Sync Plan (142/162)`), Data & Sync, Sidebar, and Footer so screens never disagree by 1%; excluded legacy unmatched physical tables from the Pullable Endpoints count so `Pullable Tables` matches `Sync Plan` (`162`) 1:1; aligned **Published History** directly with the Store Data Timeline domain rows; capped domains with pending `Left to Download` segments below `100%`; and added a live spinning indicator on actively syncing timeline domains.
- **Clearer Action Queue Badges & Hover Explanations:** Renamed `AMZ Only` / `AMZ + BIZ` to `Amazon Data` / `Amazon + COGS` and added descriptive mouseover tooltips on every Action Queue badge (`Amazon Data`, `Live API`, `Guided Task`, `Expires`, `Guardrails Passed`, and status pills), plus fixed the Overview 72-hour attribution-lag shaded band boundary.

---

## [2.40.0] — 2026-12-29

### SQP × PPC Funnel Diagnostics, N-Gram Bleeder Radar, Dayparting Heatmap, 2026 Fee-Defense & Catalog Diff Guard
- **SQP × PPC Funnel, 4-Layer Max Bid & Dayparting (Monitor → Advertising):** Added the unified `gold_amz_sqp_ppc_funnel` diagnostic table and view joining Brand Analytics SQP funnel shares (CTR/CVR/Cart-to-Purchase/Price indices, `≤1`-day delivery share, and 2-week purchase-share decay alerts) with 30-day Sponsored Products spend, stock-cover brakes, and Long-Tail / Rufus Discovery Gap (`SCP Total Purchases − Top-100 SQP`); added 4-layer Effective Max Bid guardrail warnings on Campaigns (`Base × ToS × Up&Down × Cohort`); added N-Gram Bleeder Radar with converting-term Blast-Radius Preview and Rufus conversational prompt spend visibility; added the 24-hour Dayparting Heatmap (`fact_ads_campaign_hour`); and added a shaded 72-hour attribution-maturing zone on daily trend charts.
- **2026 FBA Fee-Defense, AWD Shield & Dual EXW/Landed COGS:** Added FNSKU-level Low-Inventory Fee risk tracking (`<28d` HDoS with automatic `<20 units/7d` velocity exemption), AWD 70% 90-day Auto-Replenishment Ratio (ARR) waiver monitoring, AWD `>365d` 2.5× aged-storage countdown alerts, and AWD-to-FBA transfer discrepancy detection in **Monitor → Inventory**; added an interactive **2026 Fee Simulator** in **Monitor → Fees & Claims** modeling `<$10` / `$10–$50` / `>$50` price cliffs, the `0.75"` Small Standard thickness boundary, Feb 2026 Non-SIPP Bulky penalties, and the Apr 2026 3.5% Fuel Surcharge; and added optional **EXW Mfg Cost (IDR Basis)** alongside full FIFO **Landed COGS** in **Accounting**.
- **Golden Copy Catalog Diff Watchdog & COSMO 15-Relation Scorer (Monitor → Listings & Health):** Added 1-click local Golden Copy baseline pinning (`catalog_golden_copy` in `agent_state.sqlite3`) to catch unauthorized AI title/bullet rewrites, `>75`-character title truncation risks, and brand hijacks, paired with a deterministic zero-LLM 15-relation COSMO listing completeness score.

---

## [2.39.0] — 2026-12-29

### Amazon Ads Unified Reporting v1 Recovery, Hourly Dayparting Sync, Full Pagination & Orders API v2026-01-01
- **Amazon Ads Unified Reporting v1 & Hourly Dayparting:** Replaced permanent region-wide v1 lockouts with per-report-type 30-minute backoff triggered only on authorization/capability responses (never on transient `429`/`5xx` outages), and added the hourly Sponsored Products campaign surface (`ads_sp_campaign_hour` / `fact_ads_campaign_hour`, bringing pullable endpoints to 162) for hour-of-day campaign analytics.
- **Orders API v2026-01-01 & Full Multi-Page Sync:** Upgraded `sp_order_header` and `sp_order_item` to prefer SP-API `GET /orders/2026-01-01/orders` (`includedData=ITEMS,FULFILLMENT,PROCEEDS`) with full `nextToken` pagination and seamless `/orders/v0/orders` fallback; added complete multi-page pagination across Ads campaigns, portfolios, ad groups, product ads, keywords (including SB v4 `/sb/v4/keywords/list`), targets, negatives, unified budget usage (`/adsApi/v1/query/budgetUsages`), MCF orders, replenishment offers, A+ documents, Data Kiosk queries, and feeds.
- **Per-Endpoint Rate-Limit Buckets & EU Locale Decimals:** Split SP-API and Amazon Ads throttling into endpoint-specific token buckets so one rate-limited surface never stalls unrelated datasets, and added European/Brazilian decimal comma normalization (`95,00`, `1.234,56`) for monetary parsing.
- **Verified NARF vs. Local FBA Tagging & Honest Timeline Coverage:** Added fulfillment-center shipment auditing in **Monitor → Inventory** to distinguish pure NARF (US FC), Hybrid NARF + Local, and Local FBA fulfillment across CA/MX/BR; fixed monthly report timeline bars so current-month publishing lag no longer paints a false missing-data gap; stopped partial sales rows from clamping expected store history; and respected 24-hour smart-skip on custom lookback syncs when local history already covers the requested window.

---

## [2.38.0] — 2026-12-29

### Live Ads Revert Fix, Action Queue Batching, SQLite Concurrency Hardening & Financial Reconciliation
- **Live Amazon Ads Revert & Guardrail Safety:** Fixed `POST /sp/negativeKeywords/delete` payload key (`negativeKeywordIdFilter`) so 1-click reverts of ad-group negative exact keywords succeed cleanly; enforced fail-closed pre-write `/list` verification and non-empty created-ID checks; allowed defensive downward bid cuts toward your Max CPC ceiling; switched PPC Optimizer promo-window checks to marketplace-local dates; preserved inventory runway and active-campaign blackout checks when re-evaluating pending proposals; and enforced the 2-cut bleeder circuit breaker so zero-order keywords stop staging repeated cuts.
- **Action Queue Filtering, Batch Actions & Rollup Protection:** Fixed Built-In Analyst (`ai_copilot`) filtering in **Assistant → Actions**; added a **Needs Check** (`EXECUTION_UNCERTAIN`) status filter and priority section so timed-out writes never disappear; added multi-select checkboxes with a batch **Apply Live / Approve Locally / Dismiss** toolbar; and locked live execution and revert controls in multi-country rollup views.
- **Windows SQLite Stability & Query Performance:** Serialized database resets, clean purges, vacuums, and storage reloads under ordered locks with a Windows-safe in-place truncate + `VACUUM` fallback when external read-only readers hold open handles; guarded warehouse writes under locks; serialized full Gold rebuilds; and added secondary indexes across hot finances, sales, and advertising fact tables.
- **FX, P&L, Cubiscan, Recurring Charges & Claims Accuracy:** Fixed `fx_rates_daily` sorting so the static `'DEFAULT'` baseline no longer overwrites live daily FX rates; applied currency conversion across multi-country YoY, velocity, and Special Events rollups; aligned SKU-level **P&L Statement** allocated account charges with the Waterfall; removed pre-aggregation row caps on Recurring Charges, Special Events, and Customer Returns; normalized Cubiscan volume units (`m³`/`cm³`/`in³` → `cu ft`) and January half-month peak transitions; improved Refund-Without-Return net-proceeds estimation and restricted default Reimbursement Claims CSV exports strictly to actionable `CLAIM_READY` rows; and added AFN vs. MFN ODR split visibility plus multi-region hijacker matching.
- **MCP Privacy, CSV Injection Protection & Shell Resilience:** Scrubbed private COGS/business-margin events from MCP `recent_audit_events` when `Expose Private COGS` is off; added spreadsheet formula-injection sanitization to Audit Log, SQL Table, and chart CSV exports; added a root React Error Boundary; auto-resumed paused sync queues if a native update cancels or fails; preserved unsaved Sync Plan drawer edits across background polls; wired `UTC` vs. `Local` timezone preference into Audit Log and Analyst timestamps; and defined missing theme tokens with improved dark-mode contrast and popover z-index layering.

---

## [2.37.2] — 2026-12-29

### Fixed Infinite Data & Sync Retry Loop & Regional SP-API Report Gating
- **Stopped Infinite Background Sync Loop:** Fixed a scheduler bug where any dataset that had exhausted its transient auto-retry budget fell back into `remaining_backfill_count` and was re-queued every 60 seconds forever. Exhausted retries are now tracked distinctly (`paused (max retries)`), letting your Sync Plan transition cleanly to **Caught Up** while keeping manual retry and scheduled daily refreshes available.
- **Respected Official Amazon SP-API Marketplace/Region Scope:** Enforced Amazon's marketplace/region boundaries for snapshot reports (`GET_FLAT_FILE_PENDING_ORDERS_DATA` is Japan-only, `GET_PAN_EU_OFFER_STATUS` is EU-only, `GET_REMOTE_FULFILLMENT_ELIGIBILITY` is NA-only), checking for any existing `DONE` report without hammering `POST /reports` into repeated 4-minute HTTP 429 stalls on unsupported marketplaces.
- **Faster Worker Yield on Throttled `createReport` Calls:** Capped inline HTTP 429 waits on strict 1-per-minute SP-API report-creation buckets to a single refill wait so sync workers stay responsive and let polite exponential background retries handle persistent throttling.
- **Clear Sync & Schedule Visibility + Automatic Cleanup:** Surfaced paused max-retry datasets clearly in **Data & Sync** and **Schedule** status banners, and automatically cleared stale non-Japan pending-order retry rows on startup.

---

## [2.37.1] — 2026-12-29

### Sponsored Products Negative Product Target (ASIN) Actions & Live Entity ID Validation
- **Fixed Competitor ASIN Search-Term Execution Error (`PUT /sp/targets` `PATTERN_NOT_MATCHED`):** Competitor ASIN placements (`b0...`) appearing in Auto and Product-Targeting search-term reports are no longer misclassified as mis-typed text keywords or staged as `PAUSE_TARGET` with synthetic `term:b0...` IDs.
- **First-Class Negative Product Target Actions (`ASIN_SAME_AS`):** Adds **Add Negative Product Target (ASIN)** (`POST /sp/negativeTargets`) and **Add Campaign Negative ASIN** (`POST /sp/campaignNegativeTargets`) across the Action Queue, PPC Optimizer, Store Health Check, Proactive Alerts, Built-in Analyst, Local MCP, and Post-Action Outcome Tracking — complete with read-back verification, 1-click Revert (`/sp/negativeTargets/delete` & `/sp/campaignNegativeTargets/delete`), promo-window shielding, and statistical minimum click-floor guardrails.
- **Live Keyword, Manual Target & Negative Target Resolution:** Cross-checks ASIN search terms against synced live keywords (`ext_ads_keyword_entity`), manual `ASIN_SAME_AS` product targets (`ext_ads_target_entity`), and existing negative targets (`ext_ads_negative_target_entity`, now also syncing campaign-level negative product targets) so Auto-campaign ASIN placements never bypass your minimum click floor and already-blocked keywords/ASINs are skipped.
- **Pre-Flight Entity Validation & Legacy Pending Cleanup:** Validates keyword/target IDs before live pause calls (failing cleanly with an actionable message before touching Amazon Ads) and automatically removes legacy unexecutable pending `term:...` pause cards on startup while preserving all completed and dismissed history.

---

## [2.37.0] — 2026-12-29

### Overview Boxed KPI Strips, High-Contrast Fees & Claims, Interactive 1:1 Fee History Charts, Priority-Grouped Action Cards & Complete Audit Logging
- **Overview KPI Cards:** Replaces run-on metric captions with compact boxed `Label + Value` chips on every card (such as `Units` / `Sessions` / `CVR` under Ordered Sales, `ACoS` / `TACoS` inline alongside Ad Spend, `FBA` / `AWD` under Physical Stock, and `Open Claims` / `Fee Jumps` with red alert highlighting).
- **Monitor → Fees & Claims Visibility & Smart Routing:** Upgrades sub-navigation tabs into clearly separated high-contrast pills with bright red alert badges matching the sidebar, surfaces active **Fee Jumps** directly on the Monitoring Hub scorecard, and automatically lands on **FBA Fee & Cubiscan Drift** when Open Claims is `0` and fee jumps are active.
- **Interactive SKU Fee History Drawer (`1:1` Events & Severity Colors):** Fixes unreadable black SVG axis text on dark themes, switches X-axis labels to evenly spaced month ticks (`May 25`, `Aug 25`, …, `Dec 26`), adds an interactive mouse crosshair and live readout bar showing exact monthly values, deltas, and change explanations, plots numbered pins (`#1`, `#2`, …) matching the event cards below `1:1` in identical colors, and classifies justified **Seasonal Peak** / **Amazon General** transitions in amber FYI (and reductions in green) so red is reserved strictly for actionable unilateral / Cubiscan fee jumps.
- **Assistant → Actions Queue Deduplication, Schedule Clarity & Priority Cards:** Deduplicates pending proposals across campaign-scoped and legacy unscoped runs (automatically cleaning legacy pending duplicates on startup without touching applied or decided history), unifies **Store Health Check** / **Run PPC Optimizer** button styling with an explicit **Automatic vs. On-Demand** schedule strip, separates actions into **High Priority** / **Medium Priority** / **History** card sections, and adds a plain-English **"What this does"** box on every card clarifying Live Amazon Ads API edits vs. manual Seller Central tasks.
- **Assistant → Audit Log Completeness & Local Time:** Formats timestamps in local time (with UTC hover tooltip), normalizes registration-date updates into `Software & Data`, and records explicit operator entries for **PPC Optimizer**, **Store Health Check**, **Sync Start/Pause/Resume/Cancel**, **Alert Reload/Hide/Restore**, and **Settings/Schedule** updates.

---

## [2.36.1] — 2026-12-29

### Clear Downloaded (Still on Amazon) vs. Downloaded (Expired on Amazon) Distinction
- **Unified Visual Language Across `Data & Sync → Datasets`:** Replaces ambiguous "Archived" / "Saved locally" labels and fixes inverted legend colors so **Blue** consistently represents **Downloaded (Still on Amazon)** and **Emerald** consistently represents **Downloaded (Expired on Amazon · local-only)** across the Store Data Timeline, KPI cards, table legend, and progress bars.
- **Exact Row Split & Honest Filter Counts:** Splits **Local Warehouse** total rows into active-window rows vs. local-only expired rows, shows the exact local-only row count and preserved table count in **Expired Off Amazon** (with a plain-English `(i)` definition), adds per-dataset `on Amazon · local-only` row splits whenever a table spans Amazon's cutoff, and reconciles the **Expired · Saved** filter chip to count only tables that actually preserve expired rows.
- **Visible Short Local-Only Slivers & Customer Feedback Snapshot Classification:** Keeps short multi-day local-only archives visibly rendered behind Amazon's rolling cutoff on the Store Data Timeline, and classifies SP-API Customer Feedback rolling 6-month summary endpoints as live snapshots so **Catalog & Health** does not display a false 180-day gap.

---

## [2.36.0] — 2026-12-29

### Expanded Pullable API Catalog (161 Endpoints), Per-Endpoint Sync Choice & Honest Coverage Metrics
- **7 Newly Wired Pullable SP-API & Amazon Ads Endpoints (`154 → 161` pullable · `225` total cataloged):**
  - **Amazon Advertising API (existing connection, zero new credentials):** Adds **SP Keyword Recommendations** (`POST /sp/targets/keywords/recommendations` with automatic v5/v3 media-type negotiation), **SP Theme-Based Bid Recommendations** (`POST /sp/targets/bid/recommendations`), **SP Campaign Budget Recommendations & 7d Missed Opportunities** (`POST /sp/campaigns/budgetRecommendations`), and **SP Product & ASIN Targeting Recommendations** (`POST /sp/targets/products/recommendations`).
  - **SP-API Customer Feedback (`2024-06-01`):** Completes the remaining read endpoints alongside item review topics — **Item Review Topic Trends (6m)**, **Browse Node Return Topics**, and **Browse Node Return Trends (6m)**.
- **Per-Endpoint User Selection (`Data & Sync → Edit Sync Plan`):** Renames the full preset transparently to **All Supported Endpoints** and adds an expandable, searchable **Customize Individual Endpoints** selector inside the Sync Plan drawer so you can include or exclude any individual API endpoint (persisted per marketplace across restarts and automatic daily refreshes).
- **Honest Timeline Publication Lag & Reconciled Coverage Metrics (`Data & Sync → Datasets`):**
  - Adds an explicit **`Awaiting Publish`** timeline segment and legend entry for unpublished in-progress weeks/months (such as Brand Analytics Sunday–Saturday weeks during Amazon's ~3-day publish lag), eliminating unexplained dark gaps at the right edge of `100%` timeline bars and splitting publish-ready weeks (`Available`) cleanly from in-progress days (`Awaiting Publish`).
  - Reconciles the **Pullable Tables** denominator cleanly as `With Data + Empty OK + Not Synced + Failed = 161`, adds a **Not Synced** filter chip to inspect un-pulled endpoints in one click, and clarifies **Published History** coverage with plain-English `(i)` definitions.

---

## [2.35.0] — 2026-12-29

### Intraday Campaign Budget Pacing, Severe Store Alerts & Evaluation Coverage Transparency
- **Read-Only Intraday Budget Pacing (`Monitor → Advertising → Budget Pacing`):** Monitors enabled Sponsored Products campaigns in each marketplace's local IANA timezone (e.g., `America/Los_Angeles` for US), deriving the budget day and elapsed-day fraction at the exact reading instant, withholding premature projections under 29 minutes (`Too Early`), marking prior-day or >24-hour snapshots as `Stale Reading` instead of assuming zero spend, and classifying active spend pace as `Exhausted`, `At Risk` (>1.05x projected cap), or `On Pace` without ever auto-modifying campaign budgets.
- **Deterministic Severe Alerts (`Overview → Store Notifications` & System Tray):** Adds three zero-LLM operational alert rules with direct routing to their managing screens — **Ad Spend Blowout** (yesterday's spend exceeding 2.0x the trailing 14-day active daily average), **Click-Aware Data Feed Staleness** (flags stale core feeds past expected thresholds while ignoring quiet zero-click search-term stretches), and **Budget Pacing Risk** (alerts on exhausted or over-pace campaigns and auto-clears once resolved).
- **Explicit Coverage & "Zero Evaluated" Transparency:** Replaces silent "All Clear" states with explicit diagnostic headers across **Search Terms & Bleeders** (evaluated term count, 7-day immature attribution rows, promo-shield exclusions, and latest click date), **Return Defects** (`Evaluated` vs. `Insufficient Coverage (<5)` vs. `Missing Data`), and **Exclusive Brand / Hijacker Watch** (`Requested`, `Covered`, `Missing`, and `Flagged` ASIN counts with partial-coverage warnings).
- **On-Demand Store Analyst Starter Prompts (`Assistant → Chat → Prompts`):** Adds **Weekly Listing Polish Audit** and **Keyword & Bid Expansion Review** built-in starter prompts (strictly on-demand, zero scheduled LLM runs) while preserving existing user-customized or deleted prompts across upgrades.

---

## [2.34.0] — 2026-12-29

### Accounting-Style P&L Income Statement, Multi-Month P&L Table & Accurate Sync Progress %
- **Store & SKU P&L Statement (`Monitor → Profitability → SKU P&L Waterfall`):** Adds an accounting-style hierarchical Income Statement right alongside the P&L Waterfall chart, breaking down **Revenue** (`Gross Ordered Sales`, `Refunds & Returns`, `Net Sales`), **Amazon Selling & Fulfillment Fees** (`Referral Fees`, `FBA Fulfillment Fees`, `Other Amazon Fees`, `FBA & AWD Storage`, `Account-Level Recurring Charges`, `Total Amazon Fees`), **Advertising** (`Sponsored Advertising Spend` with TACoS), **Amazon Net Proceeds (Pre-COGS)**, and **Business Costs** (`Landed COGS`, `Contribution Margin`, `Off-Amazon OpEx`, and double-ruled **True Net Profit**).
- **Unit Economics & Monthly Columns:** Displays exact **Amount**, **% of Sales**, and **Per Unit** economics for both the Entire Store and any selected SKU, plus a **Monthly** toggle for multi-month P&L columns (with sticky `Line Item` headers, `Total`, and `% Sales`), **Waterfall + P&L / Chart Only / P&L Table** display switching, and one-click P&L CSV export.
- **Accurate Sync Progress & Warehouse Coverage %:** Prevents running queues from ever rounding up to `100%` while jobs are still active (capping active batch progress at `99%` until `IDLE`), switches the sidebar and footer active indicators to clear `done/total` counts (e.g. `153/154`) so queue progress never clashes with Store History Coverage %, shows active batch job counts cleanly, and uses verified backfill watermarks plus monthly/weekly Amazon publication lag so completed domains accurately reach `100%` without phantom missing periods on zero-order days or unpublished current months/weeks.

---

## [2.33.0] — 2026-12-28

### Faster Non-Stalling Syncs, Interactive P&L Waterfall Bridge & Categorized Guardrails
- **Eliminates Endless Sync Loops & Shifting Progress %:** Serializes async Amazon Ads report execution to one active job at a time (preventing multi-worker Ads API v3 `PENDING` stalls), caps live Ads report poll waits at 4 minutes instead of 18–28 minutes, automatically fast-skips Sponsored Brands and Sponsored Display reports on accounts with zero SB/SD campaigns, reuses superset cached `spCampaigns` reports across related datasets with a 10-minute timeout circuit breaker, enforces monotonic batch progress %, and spaces transient auto-retries to 45m / 3h / 12h (max 3 attempts).
- **Non-Blocking Background Refresh Readiness:** Routine Daily Refreshes, Live Stock Pulses, and Auto-Retries on already-populated stores no longer downgrade **Overview → Store Readiness** to a blocking `Syncing` warning or tell you to wait for core tables; instead they display a quiet, single-line background refresh bar with exact batch type and `done/total` counts (and show `Pulse` in the sidebar during quick live inventory pulses).
- **Interactive Store & SKU P&L Waterfall (`Monitor → Profitability → SKU P&L Waterfall`):** Clicking **P&L Waterfall →** from Overview now lands directly on a live, mathematically reconciling **P&L Waterfall** bridge chart (`Ordered Sales` → `Refunds` → `Referral Fees` → `FBA & Other` → `Storage` → `Account Charges` → `Ad Spend` → `Net Proceeds` → `Landed COGS` → `Off-Amazon OpEx` → `True Net Profit`) with dashed bridge connectors, value callouts, `% of Gross Sales` hover details, per-SKU waterfall inspection from the table or dropdown, and CSV export.
- **Categorized Guardrails Layout (`Assistant → Guardrails`):** Reorganizes Marketplace Safety Limits and the Promo Window Calendar into three clear categories (**Profitability & Spend Ceilings**, **Negation Gates & Execution Safety Locks**, and **Promo Window Calendar**) with stacked vertical controls on the left and always-visible plain-English explanations with live threshold previews on the right.

---

## [2.32.0] — 2026-12-28

### Unified Fee & Rate History Timeline + Accurate Store Data Timeline Status Dots
- **Fee & Rate History (`Monitor → Fees & Claims → Fee & Rate History`):** Tracks longitudinal monthly per-SKU changes across **Cubiscan dimensions, weight, item volume, and size tiers** (retroactively backfilled up to 18 months from FBA Monthly Storage reports and merged with daily Fee Preview snapshots), **FBA fulfillment fees and upcoming announced future fees**, **effective Referral Fee %** (`Commission / Principal`) and product category shifts, and **monthly storage base rates, Storage Utilization Surcharges (SUS), aged storage tiers, and dangerous goods reclassifications**.
- **Automatic General vs. Product-Specific Attribution & Official Amazon Fee Calendar:** Overlays official regional Amazon Fee Schedule announcements (such as US annual FBA updates, the US/Canada 3.5% Fuel & Logistics Surcharge, Q4 holiday peak dates, and EU/UK referral & parcel fee reductions) directly onto SKU timelines, automatically separating **Amazon General** and **Seasonal Peak** updates from **Product-Specific** Cubiscan, category, or storage shifts — while normalizing coarse Storage Report tiers against granular Fee Preview tiers to prevent false tier-jump alerts.
- **Interactive SKU Fee Timeline Drawer & Linked Amazon Communications:** Adds a zero-shift **SKU Fee Structure & Rate Timeline** slide-over drawer (reachable from both **Fee & Rate History** and **FBA Fee & Cubiscan Drift**) with switchable trend charts (**FBA Fee**, **Referral %**, **Volume**, **Storage Rate**), vertical Amazon announcement date markers, advance **Upcoming Announced FBA Fee** warnings, monthly structure ledger, CSV export, and automatic linking of SKU/ASIN-tagged Amazon emails and PDFs archived in the local Compliance Drop-Inbox.
- **Accurate Store Data Timeline Status Indicators:** Fixes domain status dots on **Data & Sync → Store Data Timeline** so a domain never shows a green complete dot while pending data remains downloadable, datasets have failed, or coverage is below 98%, aligns Data Kiosk lookbacks to Amazon's true 730-day retention window, and handles monthly/weekly publication lag cleanly.

---

## [2.31.0] — 2026-12-28

### Dual-Lane Restock & PO Planner + Cubiscan Dispute Packets
- **Restock & PO Planner (`Monitor → Inventory → Restock & PO Planner`):** Separates **Factory PO** planning (cash commitments using stockout-safe arrival projections, configurable 45d–180d target cover, blended 60% 30d / 40% 90d stockout-censored velocity, exact Order-By dates with overdue alerts, MOQ overstock warnings, and separate FOB Cash vs. Landed Capital totals) from **AWD → FBA Transfers** ($0 factory spend), with Supplier grouping, copy-ready PO briefs, CSV exports, case-pack & destination fields in the Supplier Drawer, and automatic NARF mirror locks to prevent double-ordering.
- **Inbound Stock & AWD Data Accuracy:** Captures full FBA inbound working/shipped/receiving and reserved FC transfer breakdowns, requests detailed AWD distributable quantities (`details=SHOW`), fixes zero-distributable AWD fallbacks and North America AWD isolation on cross-border mirrors, and adds `sp_fba_fee_preview` to default priority syncs (with UK/EU fee preview parsing).
- **Cubiscan Dispute Packets (`Monitor → Fees & Claims → FBA Fee & Cubiscan Drift`):** Adds a filterable, searchable Fee Drift table with a live **20/month** account quota meter and a zero-shift **Cubiscan Dispute Drawer** providing FC fulfillable stock & 2-in-60-day per-FNSKU cooldown checks, dimensional weight (`L×W×H / 139`) inspection, tier-aware Q4 peak surcharge subtraction, rolling per-order 90-day expiry countdowns, ready-to-paste **Step 1 (FC Re-Measurement)** and **Step 2 (Post-Approval Reimbursement)** briefs, formula-safe affected single-unit Order ID CSV exports, and one-click case logging with automatic Order ID deduplication.
- **Quick Search & Plain-English `(i)` Definitions:** Adds **Restock & PO Planner** to Command Search (`Ctrl+K`) and adds plain-English `(i)` glossary tooltips across every new restock and Cubiscan control.

---

## [2.30.0] — 2026-12-28

### Governed 7d / 14d Post-Action Impact Tracking & Outcomes Audit
- **Action Outcomes & ROI Scorecard (`Assistant → Audit Log → Outcomes & ROI`):** Evaluates every live-applied Sponsored Ads change across full 7-day and 14-day Pre vs. Post windows (excluding partial execution Day 0 in marketplace-local time) with daily-rate normalization, post-click attribution settlement lag gating, sibling campaign DiD context, and a zero-CLS detail drawer.
- **Confounding & Revert Integrity:** Separates reverted actions, overlapping Promo Windows, concurrent campaign/entity edits, advertised ASIN stockouts, and low-sample periods into explicit non-causal verdicts (`Reverted`, `Pending`, `Promo Overlap`, `Confounded`) instead of mislabeling noisy swings as wins or losses.
- **Advisory-Only Rollback Signals & Anti-Thrashing Protection:** Flags settled negative outcomes (and 7-day zero-order spend spikes) for human-approved revert review without ever auto-reverting; fixes keyword attribution re-sync deduplication, prevents reverted cuts from tripping the 2-cut pause breaker, and suppresses automatic re-escalation on pending or recently reverted keywords.
- **Store Analyst, Local MCP & Sync Plan Polish:** Exposes pure-Amazon action outcomes (`gold_amz_action_outcomes` + `get_action_outcomes` MCP tool) while keeping COGS-based net profit impact (`gold_biz_action_outcomes`) strictly gated behind the private COGS toggle, adds `(i)` definitions for outcome metrics, and prevents background status polls from resetting unsaved selections inside the Store Sync Plan drawer.

---

## [2.29.0] — 2026-12-28

### Recurring Charges & Storage Viewer + Complete P&L Integration
- **Recurring Charges Viewer (`Monitor → Profitability → Recurring Charges`):** Displays a 4-card summary strip (`Total Recurring Charges`, `Storage & AWD`, `Account Charges Deducted`, and `Latest Month vs. Prior Month`), an interactive monthly trend chart, a category breakdown translating raw Amazon billing codes (such as `STARStorageBilling` → **AWD Monthly Storage**), a per-SKU storage breakdown (FBA Base Storage, Storage Utilization Surcharge, Aged Inventory Surcharge, and AWD storage), and a filterable, CSV-exportable Charge Ledger.
- **Complete P&L Integration Without Double-Counting:** Account-level recurring charges not present in SKU Economics (such as the monthly Professional Selling Plan subscription, Deals/Vine/Coupon fees, and unallocated inbound or capacity fees) are now deducted directly from **Amazon Net Proceeds**, daily Net Proceeds trends, and **True Net Profit**, while SKU-allocated storage and AWD charges remain transparently itemized without being subtracted twice.
- **Dedicated Storage Column in SKU P&L:** Separated per-SKU **Storage** into its own sortable column in **SKU P&L Waterfall** so storage-heavy SKUs stand out immediately.
- **Quick Search & Calculated Metrics:** Added **Recurring Charges & Storage Fees** to Command Search (`Ctrl+K`) and added the recurring charges table to Calculated Metrics for SQL Explorer and Store Analyst queries.

---

## [2.28.1] — 2026-12-28

### Inline `(i)` Term Definitions Across All Screens
- **Viewport-Safe `(i)` Popovers:** Added a compact, hover-and-click `(i)` info button with keyboard Escape support and zero layout shift or clipping inside tables, metric cards, and drawers.
- **Guardrails, Advertising & Profitability:** Added plain-English definitions for Target ACoS, Max CPC Bid, Max Daily Budget, Min Clicks Before Negation, Bleeder/Pause Shield, Blended ACoS, Zero-Order Bleed, Dynamic Bids (Up & Down), CVR, Amazon Net Proceeds (Pre-COGS), Contribution Profit, and Break-Even ACoS.
- **Inventory, Fees, Listings, Accounting, Schedule & MCP:** Added plain-English definitions for Inventory Valuation (Landed/FOB), Cover & AWD Transfer thresholds, Safety Buffer, Overstock Min Units, MOQ, FBA Fee & Cubiscan Drift, Special Financial Events, Weighted Featured Offer (Buy Box), Brand Analytics SQP, ODR/LSR/VTR, Landed COGS, Off-Amazon OpEx, Effective From Date, Factory/FOB & 3PL/Prep costs, Ads/SP-API maturity windows, and Local MCP settings.

---

## [2.28.0] — 2026-12-27

### Persisted Per-Store Sync Plans & Autonomous Daily Refresh
- **Remembered Per-Store Sync Plans:** Replaced the repetitive manual scope selector with a persistent per-store **Store Sync Plan** drawer (`Recommended`, `Everything Available`, `Core Essentials`, or `Custom Domains`, plus optional history depth and refresh interval) saved permanently per storefront across restarts and updates.
- **Autonomous Daily Refresh & Polite Auto-Retry:** Upgraded the background scheduler to finish remaining historical windows for your saved Sync Plan automatically, retry temporary Amazon 429 rate-limit and slow-report timeout errors with exponential backoff (while skipping permanent 403/unconfigured endpoints), refresh every planned dataset daily using your SP-API and Ads attribution maturity windows, and keep intraday stock and Ads campaign settings updated.
- **No More Infinite Re-Backfills:** Recorded completed historical scan boundaries so sparse-activity tables never loop re-downloading empty date windows, upgraded async SP-API reports to watermark-aware incremental windowing, and handled expired oldest Data Kiosk slices cleanly without aborting newer periods.
- **Live Plan & Schedule Status:** Added clear plan status badges (`Caught Up` with next daily refresh countdown, `Auto-Retrying` countdown with inspectable details, or `Syncing`) on Data & Sync and an **Active Store Sync Plan** summary card on the Schedule tab.

---

## [2.27.2] — 2026-12-27

### Local Server Concurrency & Sync Control Reliability
- **Higher Local Request Queue Capacity & Retry:** Increased the local backend TCP listen backlog from 5 to 128 and added a single transient retry on read requests so parallel multi-panel refreshes never drop connections on Windows with `Failed to fetch`.
- **Authoritative Queue Controls:** Added monotonic ordering to background queue polls so a poll already in flight can never overwrite a Pause, Resume, or Cancel action that just completed.
- **Single-Shot Startup Update Check:** Fixed the background update check timer so it runs once on startup and every 30 minutes rather than re-triggering on preference or banner updates.

---

## [2.27.1] — 2026-12-27

### Faster Store Switching & Instant Sync Queue Controls
- **Instant Store Switching & Zero Stuck Data:** Fixed a polling race condition where switching from a smaller marketplace back to a larger primary store during an active sync could leave the smaller store's numbers stuck on screen; switching stores now cancels superseded background reads immediately and displays a clear loading state across Data & Sync, Monitor, and Accounting.
- **Responsive Pause, Resume & Cancel Controls:** Replaced heavy overlapping full-store polls during active downloads with lightweight queue-only status checks so Pause, Resume, and Cancel execute immediately without waiting behind background reads, and unlocked follow-up controls right after each action completes.
- **Faster Data & Sync Loading & Cross-Store Queue Label:** Consolidated warehouse coverage scans into single-pass queries with WAL-aware single-flight caching (cutting repeated store switches from multiple seconds to milliseconds), and labeled the Sync Queue banner with the syncing storefront when browsing another country.

---

## [2.27.0] — 2026-12-27

### Modular Architecture, Faster Bundles & Unified CSV Exports
- **Modular View & Shared Component Architecture:** Split Monitoring, Assistant, Data & Sync, and Settings screens into focused per-domain modules backed by shared badge, filter-bar, sortable-header, and action-label components.
- **Modular Stylesheets & Route Chunking:** Split CSS into 5 cascade-preserving modules, removed 23 unused legacy CSS rule blocks, and enabled Vite route-level chunking for faster app startup and zero oversized bundle warnings.
- **Standardized BOM-Safe CSV Exports:** Unified all in-app CSV exports — including Store Analyst chart and table exports — onto UTF-8 with BOM and native desktop save-file dialogs so exported spreadsheets open cleanly in Excel.

---

## [2.26.0] — 2026-12-27

### Compact Tables, Numeric Consistency & Zero-Shift Drawers
- **Compact 1–2 Line SKU/ASIN Cells:** Replaced stacked 4-line SKU cells across Inventory, Profitability, Fees & Claims, and Listings & Health with compact rows and inline Amazon product page (`↗`) and Seller Central (`SC`) shortcuts.
- **Unit-in-Header & Precision Standard:** Moved measurement units (`Units`, `Days`, `%`, `u/day`, currency, `/ unit`) into a dedicated second header line; standardized Inventory stock cover to whole days, velocities and percentages to fixed 1-decimal tabular figures, executive KPI cards to whole currency (with exact 2-decimal values on hover), and Accounting landed unit costs to 4 decimal places.
- **Zero-Layout-Shift Slide-Over Drawers & Update Toast:** Moved Bulk CSV Import, Saved Conversations, Saved Prompts, SKU Supplier details, and the Schema Catalog log into right-anchored slide-over drawers, and replaced the pushing top update bar with a floating notification toast.
- **UI & Formatting Fixes:** Corrected the default sort column on Search Terms, removed duplicate Turn Finder controls, and fixed AI usage cost display for amounts of \$0.01 and above.

---

## [2.25.0] — 2026-12-27

### Inventory Thresholds, Guardrails & Settings Consistency
- **Inventory Runway Guardrail & Unified Safety Limits:** Fixed the inventory runway safety check on live Amazon Ads proposals so low-cover SKUs are blocked from bid increases, and unified guardrail settings (Target ACoS, Max CPC, Max Daily Budget, Min Negation Clicks, Low Cover days, and protected brand terms) across PPC Optimizer, AI Analyst, Store Health Check, and local MCP.
- **Inventory Thresholds Placement & Validation:** Moved **Thresholds** directly next to the Inventory filter pills with inline validation feedback, expanded configurable ranges (Critical/Low/AWD cover up to 365 days, Overstock up to 1,095 days), added configurable Safety Buffer (0–90 days), and propagated threshold changes across stock runway, proactive stockout alerts (including automatic clearing of resolved alerts), and regional rollups.
- **Isolated Preference Saves & Live Propagation:** Scoped Display and Update Channel saves so editing one settings section no longer overwrites unrelated settings (theme, MCP, Accounting, or sync schedule); connected live FX rates to internal accounting COGS/OpEx, wired Fiscal Year Start into the `YTD` date preset, applied Reporting Currency changes immediately to regional/global rollups, scoped Promo Window edits to the active marketplace in marketplace-local time, and honored the Auto-Ingest New Schemas toggle and schedule interval updates immediately.

---

## [2.24.0] — 2026-12-27

### Sync Reliability, Coverage Accuracy & Store Readiness
- **Sync Fixes & Rate-Limit Stability:** Fixed crashes when syncing Listings Items, Listings Restrictions, and Competitive Pricing; enforced date-window matching when reusing throttled SP-API reports; aligned 12-month Brand Analytics Repeat Purchase and 760-day Data Kiosk lookbacks; limited Brand Analytics to one concurrent worker; and added early-stop streaming on large Search Terms downloads.
- **Accurate Coverage & Smart Resume:** Updated coverage calculations for event-based tables (returns, replacements, settlements, promotions, reimbursements) and monthly FBA fee bills to reflect covered date spans and billing months; anchored Store Data Timeline cutoffs to populated tables to remove false amber gaps; scoped warehouse coverage per marketplace; and updated Smart Resume so tables with incomplete historical ranges are queued instead of skipped.
- **Aligned Store Readiness & Stable Timeline Layout:** Synchronized Overview Store Readiness pills (`Syncing`, `Partial (%)`, `Ready`) with Data & Sync coverage and live queue state, ordered required onboarding actions before optional ones, defaulted **Refresh Recent** to 14 days, surfaced `Paused` and `Failed` sync states in the sidebar and footer, and reserved a fixed footer line under the Store Data Timeline so hovering never shifts layout height.

---

## [2.23.0] — 2026-12-27

### Oldest-First Backfills & Expiring-Edge Protection
- **Oldest-Date-First Backfills:** Switched multi-window historical backfills (SP-API reports, Data Kiosk, Order Metrics, FBA Ledger, FBA Reimbursements, Finances, Brand Analytics, and Amazon Ads) to download oldest dates first so historical days closest to Amazon's rolling cutoff are archived before the window moves forward.
- **Monotonic Resume & Gap Backfill:** Interrupted downloads resume without re-downloading archived months, partially synced tables automatically backfill missing older periods first, and confirmed store registration dates clamp the earliest fetch boundary.
- **Out-of-Retention & Ads v3 Handling:** Expired historical slices skip forward cleanly instead of aborting the dataset, and Ads Reporting v3 accounts jump directly to the valid 95-day/65-day boundary without wasted requests.
- **Shortest-Retention Queue Priority:** Within each sync tier, shorter-retention datasets (daily snapshots, then Ads reports, then multi-year history) sync first.
- **Open Claims CSV Export Clarity:** Moved **Export Open Claims (N) (.csv)** inside **Monitor → Fees & Claims → Open Claims** and disabled it when zero open claims exist.

---

## [2.22.2] — 2026-12-27

### Data & Sync Layout & Compact Store Data Timeline
- **Sync Status & Controls Moved to Top (`Data & Sync → Datasets`):** Live sync progress, active worker details, and `Sync Scope` controls now sit front-and-center at the very top of `Datasets`, followed by a single-row 5-card warehouse summary strip.
- **Compact Store Data Timeline & Concise Labels:** Condensed the timeline into a sleek high-density panel (~40% shorter) with inline legend (`Archived`, `Downloaded`, `Available`, `Expired`, `Live State`), short domain names (`Returns & Reimbursements`, `Advertising`, `Brand Analytics`, `Catalog & Health`), single-line `Window · Coverage` readouts, and concise hover tooltips for explanations.

### Timeline & Coverage Accuracy Fixes
- **Fixed False Green `Archived` Bar on `Finances & Settlements`:** Lingering `Open` multi-currency financial event groups (`group_end IS NULL`) that remain live on Amazon's API are no longer classified as past-cutoff archived history, and the timeline only paints green `Archived` segments across genuinely archived past-cutoff spans.
- **Fixed `Catalog & Health` Live-State Coverage:** Metadata-only control/snapshot tables (`synced_at` only) are no longer penalized as `1/90d = 1.1%`, restoring accurate `Live State` reporting across Catalog, Listings & Health.

---

## [2.22.1] — 2026-12-27

### Date Normalization & Coverage Accuracy
- **Fixed `MM/DD/YYYY` & `MM/YYYY` Date Normalization (`catalog_engine.py`):** Amazon's US FBA Ledger Detail (`ext_sp_fba_ledger_event`, `ext_sp_transfer_record`, `ext_get_ledger_detail_view_data`) and Monthly Summary (`ext_get_ledger_summary_view_data`) TSV reports format dates as `MM/DD/YYYY` and `MM/YYYY`, which previously sorted lexicographically before `YYYY-MM-DD` cutoffs and falsely classified thousands of active-window rows as "Archived Locally (Past Amazon Cutoff)". Added pure-SQLite & Python normalization across ISO, `MM/DD/YYYY`, `MM/YYYY`, `YYYY/MM/DD`, `DD.MM.YYYY`, and blank settlement dates so date spans and dual-window coverage counts are exact.

### Menus, Dropdowns & Selection Polish
- **Theme-Aware Custom `<select>` Controls App-Wide:** Replaced overlapping browser-native chevrons with crisp dark/light SVG chevrons, generous right text clearance (`32px` standard / `26px` compact), `text-overflow: ellipsis`, uniform `32px`/`28px` control heights matching adjacent inputs, and wider `.form-grid` tracks (`240px`).
- **Cleaner Single-Row Layouts & Concise Labels:** Tightened verbose option text across `Data & Sync` (`Sync Scope`, `All Categories`, `SQL Explorer`, `Schedule`), `Assistant` (`Model`, `Reasoning`, `Context Cap`, `Action Queue` filters, `Promo Shield`), `Settings` (`MCP`, `Updates`), and `Overview` (`Compare` chart selector); consolidated the 11 dataset filter pills and `Sync Scope` bar onto clean single rows; fixed rightmost x-axis date clipping on Overview/Analyst charts.

---

## [2.22.0] — 2026-12-27

### AI Context & Long-Context Surcharge Guardrails
- **Automatic Standard-Pricing Cliff Protection (ON by default):** Recognizes provider long-context pricing cliffs (`272k` on OpenAI GPT-5/6/Astra 2× input / 1.5× output; `200k` on Gemini Pro 2×/1.5×; `100k` on Claude Haiku) and automatically prunes older chat turns & compacts SQL previews to stay safely under the cliff (e.g., `245k` cap on Astra) before sending each request.
- **Interactive AI Context & Spend Guardrails Popover (`Assistant → Chat`):** Click the live context/spend pill in the composer bar to toggle standard-pricing protection, set a leaner custom context cap (`32k`, `64k`, `128k`, `180k`, `245k`), adjust your per-turn USD spend cap (`$0.05`–`$25.00`, default `$0.50`), inspect exact standard vs. long-context rates, or start a fresh `0`-token thread in one click.
- **24-Hour Fresh-Skip Window on `Download Everything Available`:** Widened the non-destructive smart-resume skip window to 24 hours so repeated full-sync clicks preserve recent downloads and never drop progress backward.

---

## [2.21.0] — 2026-12-27

### Store Data History Timeline & Registration Detection
- **Store Data History Timeline (`Data & Sync → Datasets`):** Interactive horizontal timeline spanning your store's Amazon registration/launch date through today across all 7 Amazon data domains, visualizing **Archived Locally (Past Cutoff)**, **Downloaded (Live API Window)**, **Available on Amazon**, and **Expired Off Amazon** segments with exact rolling API cutoff markers and click-to-filter navigation.
- **Automatic Registration Detection + Seller Confirmation:** Auto-detects store inception from earliest Amazon listing `open-date`, financial settlement groups, or synced records (and probes `/sellers/v1/account` for business type / selling plan), with inline date confirmation/reset and accurate expected-window clamping for newer stores.

### Sync Reliability & `GET_FBA_REIMBURSEMENTS_DATA` Fixes
- **Fixed `GET_FBA_REIMBURSEMENTS_DATA` `FATAL` Errors:** Clamps SP-API async report `dataEndTime` strictly to `<= now UTC - 5 min` (eliminating future-timestamp `FATAL` rejections), pulls full 18-month history newest-first in 60-day slices, and automatically subdivides `FATAL` slices into 30-day windows while handling empty historical slices gracefully.
- **Non-Destructive Smart Resume & Monotonic Progress `%`:** Clicking **Download Everything Available** while a batch is active or after a partial sync now preserves completed/running items and skips datasets cleanly synced within the last 12 hours instead of resetting progress back toward `0%` (with an explicit **Force re-download** toggle when a full re-pull is desired).
- **Anti-Starvation Worker Scheduling & Per-Week Brand Analytics Resume:** Limits heavy multi-week Brand Analytics streams (`10M+` rows/week) to at most 1 concurrent worker so the other 2 workers finish standard SP-API & Ads datasets without stalling, skips already-archived finalized weeks on resume, and reports live intra-item chunk progress (`[i/N]`).

---

## [2.20.0] — 2026-12-27

### Security, Safety & Cross-Platform
- **Native Windows Hello & macOS Touch ID / Password Session Lock:** Enforced end-to-end with backend HTTP `423 Locked` protection and a Rust-held per-boot `X-Amz-Lock-Token` (UI lock can no longer be bypassed from loopback).
- **Full macOS Parity (One Shared Codebase):** Native macOS Login Keychain storage paired with HMAC-SHA256-CTR Encrypt-then-MAC (`vault.py`), standard `~/Library/Application Support/Amazon Seller Agent/data/` storage path, and pinned SHA-256 macOS Python 3.13.3 bundling.
- **Live Amazon Ads Execution Hardening:** Added configurable `Max Daily Budget` guardrail ceiling, `EXECUTION_UNCERTAIN` recovery state for in-flight HTTP timeouts (preventing accidental duplicate writes), read-back verification across all live `PUT` & revert paths, marketplace-local Promo Window evaluation, and word-boundary protected-brand matching.
- **Strict Loopback & Feed Hardening:** Added strict `Content-Security-Policy` headers, hardened Ed25519 torsion & canonical base64 checks, strict official-URL allowlist validation, XML `<!DOCTYPE`/`<!ENTITY` rejection, and 35 MiB cap for local compliance PDF/EML uploads.
- **Clean Child-Process Lifecycle:** Windows Kill-on-Close Job Object ensures zero orphan Python processes on unexpected termination, paired with graceful SQLite WAL checkpoint shutdown.

### Analytics, Calculated Metrics & Financial Accuracy
- **Renamed "Gold Metrics" → "Calculated Metrics"** throughout the UI for immediate clarity, with clean domain separation between `gold_amz_sku_economics_day` (pure Amazon economics) and `gold_biz_sku_profitability_day` (with pro-rata `allocated_opex` and `net_profit`), backed by a zero-duplication `gold_sku_profitability_day` SQLite `VIEW`.
- **More Accurate Inventory & Fee Audits:** Continuous calendar-day sales velocity (preventing sparse-SKU velocity inflation), US-hub NA AWD anchoring, RWR FBM/stale-sync filtering, foreign-currency COGS FX conversion on reimbursement valuation, unit-normalized Cubiscan dimension drift, and FX-converted cross-currency Overview rollups.

### UI & Public Storefront Polish
- **Reserved `Sign in with Amazon` Slot:** Clean visibly disabled/greyed-out card (`Coming Soon · Pending Amazon Appstore Approval`) in **Settings → Connections**.
- **Command Search (`Ctrl+K`), Accessibility & Charts:** Visual-order keyboard navigation, focus trap, WCAG AA contrast refinements, calendar-aligned `Prior Period` dashed series comparison, and Compliance Inbox drag-and-drop uploads.

---

## [2.19.0] — 2026-12-26
- **Signed Amazon Changes & Policy Feed (`Seller FYI`):** Daily Ed25519-signed CDN feed aggregating official SP-API Changelog, Amazon Ads API Release Notes, SP-API Schema Models, and curated 3P policy alerts with local store relevance filtering.
- **Global Command & Settings Search (`Ctrl+K`):** Instant search across navigation tabs, monitoring hubs, settings cards, and datasets.
- **Simplified Sidebar Nomenclature** across Overview, Monitor, Assistant, Data, and Settings.

## [2.18.0] — 2026-12-26
- **Clean Amazon vs. Business Domain Split (`AMZ Only` vs `AMZ + BIZ`):** Separated pure Amazon economics from private COGS/OpEx profitability across the Monitoring Hub, Action Queue, and Audit Log.
- **FBA Fee & Cubiscan Drift Monitor:** Tracks per-unit fulfillment fee jumps and dimension/weight re-measurements across `fact_fba_fee_preview_snapshot` and shipment breakdowns.
- **Special Events & Compliance Inbox:** Surfaces damaged/reimbursed inventory events and stores expiring tax/compliance notices (e.g., 7-day tax report PDFs/emails) locally.

## [2.17.0] — 2026-12-26
- **9-State Inventory Runway FSM:** Eliminated misleading "Healthy" badges on zero-stock/idle SKUs; added local Supplier Lead Time & MOQ tracking plus configurable cover-day thresholds.
- **Page-View-Weighted Featured Offer (Buy Box) Tracking** & **Exclusive Brand / Hijacker Watch**.
- **Campaign-Level PPC Monitoring** & **Interactive Multi-Metric Overview Chart** with CSV export.

## [2.16.0] — 2026-12-26
- **5-Screen Monitoring Hub:** Sales & Profitability, Inventory & Cover, Advertising & PPC, Fees & Claims, and Listings & Health.
- **Unmetered CDN-First Auto-Updater:** Zero GitHub API rate-limit (`HTTP 403`) errors when checking for signed releases.

## [2.15.0] — 2026-12-26
- **Store Readiness Gate (`S0–S6`) & 4 Bundled Amazon Domain Skills:** Prevents built-in and MCP AI agents from diagnosing unconnected or half-synced stores.
- **Local MCP Server v2:** Added resources, prompts, COGS privacy toggle (`mcp_expose_cogs`), and SHA-256 skill digest tracking.

## [2.14.0] — 2026-12-25
- **Per-ASIN Return Defect Attribution & 4-DB Medallion Architecture:** Isolated immutable raw Bronze data (`warehouse.sqlite3`) from offline-rebuilt Calculated Metrics (`analytics.sqlite3`), private accounting (`internal_accounting.sqlite3`), and app state (`agent_state.sqlite3`).
- **Interactive Analyst Charts, Persistent Chats, Editable Prompts & Turn Telemetry.**

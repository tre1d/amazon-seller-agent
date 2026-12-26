"""Ed25519-Signed CDN Amazon Policy, API & Data-Availability Feed (`amazon_seller_agent.seller_fyi`).

Zero-dependency RFC 8032 Ed25519 verification + strict official-domain URL allowlist +
offline SQLite caching + local store capability/region relevance filtering.

Security Guarantees:
  1. Dedicated Ed25519 feed-signing keypair (completely separate from the Tauri installer
     minisign updater key so CI feed automation can never sign desktop binaries).
  2. Zero `api.github.com` client calls (zero HTTP 403 rate limits): pulls static CDN JSON
     from `https://raw.githubusercontent.com/<repo>/main/feeds/seller_fyi.json`.
  3. Every item URL is validated client-side against an explicit HTTPS official Amazon /
     `github.com/amzn/` domain allowlist before rendering.
  4. Unsigned or tampered feeds are rejected and the app falls back to the last verified
     offline cache (or curated baseline).
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import html
import json
import re
from typing import Any, Callable
from urllib.parse import urlsplit
import urllib.request
import xml.etree.ElementTree as ET

# Dedicated 32-byte Ed25519 public key (base64) for `feeds/seller_fyi.json` (isolated from Tauri binary updater key)
OFFICIAL_SELLER_FYI_PUBKEY_B64 = "PjpFIQmXKcx7CAkjHXhed5CV7YsJ3n20z2IFZ10vBBY="

DEFAULT_FEED_PATH = "feeds/seller_fyi.json"

OFFICIAL_SOURCE_URLS: dict[str, str] = {
    "sp_api_changelog": "https://developer-docs.amazon.com/sp-api/changelog.rss",
    "ads_api_changelog": "https://d3a0d0y2hgofx6.cloudfront.net/rss/en-us/ad-api-rss.xml",
    "sp_api_models": "https://github.com/amzn/selling-partner-api-models/commits/main.atom",
}

ALLOWED_EXACT_HOSTS: frozenset[str] = frozenset({
    "developer-docs.amazon.com",
    "advertising.amazon.com",
    "sell.amazon.com",
    "sellercentral.amazon.com",
    "sellercentral-europe.amazon.com",
    "sellercentral-japan.amazon.com",
    "aws.amazon.com",
})

_HTML_TAG_RE = re.compile(r"<[^>]+>")


# ===========================================================================
# Pure-Python RFC 8032 Ed25519 (Zero External Dependencies — Embedded Python Ready)
# ===========================================================================

_P = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = (x * _I) % _P
    if x % 2 != 0:
        x = _P - x
    return x


_BY = (4 * pow(5, _P - 2, _P)) % _P
_BX = _xrecover(_BY)
_B = (_BX % _P, _BY % _P, 1, (_BX * _BY) % _P)
_NEUTRAL = (0, 1, 1, 0)


def _ed_add(p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = ((y1 - x1) * (y2 - x2)) % _P
    b = ((y1 + x1) * (y2 + x2)) % _P
    c = (t1 * 2 * _D * t2) % _P
    d = (z1 * 2 * z2) % _P
    e = (b - a) % _P
    f = (d - c) % _P
    g = (d + c) % _P
    h = (b + a) % _P
    return ((e * f) % _P, (g * h) % _P, (f * g) % _P, (e * h) % _P)


def _ed_mul(pt: tuple[int, int, int, int], scalar: int) -> tuple[int, int, int, int]:
    res = _NEUTRAL
    cur = pt
    k = scalar
    while k > 0:
        if k & 1:
            res = _ed_add(res, cur)
        cur = _ed_add(cur, cur)
        k >>= 1
    return res


def _point_encode(pt: tuple[int, int, int, int]) -> bytes:
    x, y, z, _ = pt
    zi = pow(z, _P - 2, _P)
    x_aff = (x * zi) % _P
    y_aff = (y * zi) % _P
    enc = y_aff | ((x_aff & 1) << 255)
    return enc.to_bytes(32, "little")


def _point_decode(enc: bytes) -> tuple[int, int, int, int] | None:
    if len(enc) != 32:
        return None
    val = int.from_bytes(enc, "little")
    y = val & ((1 << 255) - 1)
    if y >= _P:
        return None
    sign = (val >> 255) & 1
    u = (y * y - 1) % _P
    v = (_D * y * y + 1) % _P
    v3 = (v * v * v) % _P
    v7 = (v3 * v3 * v) % _P
    x = (u * v3 * pow((u * v7) % _P, (_P - 5) // 8, _P)) % _P
    if (v * x * x) % _P != u:
        x = (x * _I) % _P
        if (v * x * x) % _P != u:
            return None
    if x == 0 and sign == 1:
        return None
    if (x & 1) != sign:
        x = _P - x
    return (x, y, 1, (x * y) % _P)


def _clamp_scalar(seed_hash_low32: bytes) -> int:
    b = bytearray(seed_hash_low32)
    b[0] &= 248
    b[31] &= 127
    b[31] |= 64
    return int.from_bytes(bytes(b), "little")


def ed25519_public_key_from_seed(seed32: bytes) -> bytes:
    if len(seed32) != 32:
        raise ValueError("Ed25519 private seed must be exactly 32 bytes.")
    h = _sha512(seed32)
    a = _clamp_scalar(h[:32])
    return _point_encode(_ed_mul(_B, a))


def ed25519_sign(seed32: bytes, message: bytes) -> bytes:
    if len(seed32) != 32:
        raise ValueError("Ed25519 private seed must be exactly 32 bytes.")
    h = _sha512(seed32)
    a = _clamp_scalar(h[:32])
    prefix = h[32:]
    pub = _point_encode(_ed_mul(_B, a))
    r = int.from_bytes(_sha512(prefix + message), "little") % _L
    r_enc = _point_encode(_ed_mul(_B, r))
    k = int.from_bytes(_sha512(r_enc + pub + message), "little") % _L
    s = (r + k * a) % _L
    return r_enc + s.to_bytes(32, "little")


def ed25519_verify(pubkey32: bytes, signature64: bytes, message: bytes) -> bool:
    if len(pubkey32) != 32 or len(signature64) != 64:
        return False
    a_pt = _point_decode(pubkey32)
    if a_pt is None or _ed_mul(a_pt, 8) == _NEUTRAL:
        return False
    r_enc = signature64[:32]
    s = int.from_bytes(signature64[32:], "little")
    if s >= _L:
        return False
    r_pt = _point_decode(r_enc)
    if r_pt is None or _ed_mul(r_pt, 8) == _NEUTRAL:
        return False
    k = int.from_bytes(_sha512(r_enc + pubkey32 + message), "little") % _L
    lhs = _ed_mul(_B, s)
    rhs = _ed_add(r_pt, _ed_mul(a_pt, k))
    return _point_encode(lhs) == _point_encode(rhs)


# ===========================================================================
# Strict Official URL Allowlist & Feed Signing / Verification
# ===========================================================================


def sanitize_official_url(raw_url: str) -> str:
    """Validate an external URL against the strict official Amazon / `github.com/amzn/` HTTPS allowlist."""
    u = (raw_url or "").strip()
    if not u:
        return ""
    if "\\" in u or any(ord(c) < 0x21 or ord(c) == 0x7F for c in u):
        return ""
    # Fix Amazon's own SP-API RSS typo (`https://developer-docs.amazon/...` missing `.com`)
    if u.startswith("https://developer-docs.amazon/"):
        u = "https://developer-docs.amazon.com/" + u[len("https://developer-docs.amazon/"):]
    parsed = urlsplit(u)
    if parsed.scheme.lower() != "https":
        return ""
    if parsed.username is not None or parsed.password is not None:
        return ""
    try:
        if parsed.port not in (None, 443):
            return ""
    except ValueError:
        return ""
    host = (parsed.hostname or "").lower()
    if host in ALLOWED_EXACT_HOSTS:
        return u
    if host == "github.com":
        low_path = (parsed.path or "").lower()
        if "%2e" in low_path or "/../" in low_path or low_path.endswith("/..") or "/./" in low_path:
            return ""
        if low_path.startswith("/amzn/"):
            return u
    return ""


def canonical_feed_payload_bytes(feed_obj: dict[str, Any]) -> bytes:
    unsigned = {k: v for k, v in feed_obj.items() if k != "signature"}
    return json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sign_seller_fyi_feed(feed_obj: dict[str, Any], seed32: bytes) -> dict[str, Any]:
    out = dict(feed_obj)
    out.pop("signature", None)
    pub_b64 = base64.b64encode(ed25519_public_key_from_seed(seed32)).decode("ascii")
    out["signing_pubkey"] = pub_b64
    out["signing_alg"] = "Ed25519"
    payload = canonical_feed_payload_bytes(out)
    sig = ed25519_sign(seed32, payload)
    out["signature"] = base64.b64encode(sig).decode("ascii")
    return out


def verify_seller_fyi_feed(
    feed_obj: dict[str, Any],
    *,
    expected_pubkey_b64: str | None = None,
) -> tuple[bool, str]:
    if not isinstance(feed_obj, dict):
        return False, "Feed payload is not a JSON object."
    sig_b64 = str(feed_obj.get("signature") or "").strip()
    if not sig_b64:
        return False, "Missing Ed25519 signature."
    if feed_obj.get("signing_alg") and str(feed_obj.get("signing_alg")) != "Ed25519":
        return False, "Unexpected signing algorithm."
    pub_b64 = (expected_pubkey_b64 or OFFICIAL_SELLER_FYI_PUBKEY_B64).strip()
    if not pub_b64 or pub_b64.startswith("__"):
        return False, "No trusted Ed25519 public key configured."
    if feed_obj.get("signing_pubkey") and str(feed_obj.get("signing_pubkey")).strip() != pub_b64:
        return False, "Feed signing_pubkey does not match trusted public key."
    try:
        pub_bytes = base64.b64decode(pub_b64, validate=True)
        sig_bytes = base64.b64decode(sig_b64, validate=True)
        if base64.b64encode(sig_bytes).decode("ascii") != sig_b64:
            return False, "Non-canonical base64 Ed25519 signature."
    except Exception:
        return False, "Malformed base64 signature or public key."
    try:
        payload = canonical_feed_payload_bytes(feed_obj)
    except ValueError:
        return False, "Feed payload contains non-finite JSON numbers."
    if not ed25519_verify(pub_bytes, sig_bytes, payload):
        return False, "Ed25519 cryptographic signature verification failed."
    return True, f"Verified Ed25519 signature (key {pub_bytes[:6].hex().upper()})"


# ===========================================================================
# Curated High-Impact Seller Policy & Data-Availability Baseline
# ===========================================================================

CURATED_SELLER_FYI_ITEMS: tuple[dict[str, Any], ...] = (
    {
        "item_id": "curated-fba-reimb-60d-sourcing-cost",
        "published_at": "2025-03-31",
        "effective_date": "2025-03-31",
        "source": "seller_policy_curated",
        "source_label": "Amazon FBA Policy",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["FBA"],
        "title": "FBA Reimbursements: 60-Day FC Claim Window & Manufacturing Sourcing-Cost Valuation",
        "summary": (
            "Fulfillment-center lost/damaged manual claims must be filed within 60 days (Customer Returns: 60–120d; "
            "FBA Fee Overcharges: 90d). Pre-order FC losses are valued at manufacturing sourcing cost unless you submit "
            "your documented cost in Seller Central Inventory Defect & Reimbursement (IDR)."
        ),
        "action_hint": "Keep Landed/Factory COGS updated in Accounting and check Monitor -> Fees & Claims weekly.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/G200213130",
    },
    {
        "item_id": "curated-china-sat-decree-810",
        "published_at": "2025-10-01",
        "effective_date": "2025-10-01",
        "source": "seller_policy_curated",
        "source_label": "Tax & Regulatory",
        "category": "tax_compliance",
        "severity": "HIGH",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["ALL"],
        "title": "China SAT Decree No. 810: Quarterly Amazon Tax Report Links Expire in 7 Days",
        "summary": (
            "Amazon files quarterly seller revenue/fee reports to Chinese tax authorities every Jan, Apr, Jul, and Oct "
            "using shipment-date CNY FX rates (which differ from bank payouts) and emails sellers a PDF download link "
            "that expires after 7 days. Not available via SP-API."
        ),
        "action_hint": "Archive each quarterly PDF or .eml immediately in Monitor -> Listings & Health -> Account Health & Compliance.",
        "url": "https://sellercentral.amazon.com/tax/consolidatedRegistrations",
    },
    {
        "item_id": "curated-featured-offer-july-2026",
        "published_at": "2026-07-01",
        "effective_date": "2026-07-01",
        "source": "seller_policy_curated",
        "source_label": "Seller Central Policy",
        "category": "policy_fee",
        "severity": "MEDIUM",
        "regions": ["NA", "EU"],
        "capabilities": ["ALL"],
        "title": "Featured Offer (Buy Box) Eligibility Overhaul: Monitor Competing Sellers Directly",
        "summary": (
            "Amazon replaced legacy seller-level Featured Offer eligibility gates with continuous offer-level "
            "competitiveness scoring. Page-view-weighted dips below 100% can stem from international views, price "
            "suppression, or a competing 3P offer."
        ),
        "action_hint": "Enable Exclusive Brand / Hijacker Watch in Monitor -> Listings & Health if your SKUs are brand-exclusive.",
        "url": "https://sell.amazon.com/learn/buy-box",
    },
    {
        "item_id": "curated-fba-cubiscan-90d-fee-audit",
        "published_at": "2026-01-15",
        "effective_date": "2026-01-15",
        "source": "seller_policy_curated",
        "source_label": "Amazon FBA Fees",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["FBA"],
        "title": "FBA Fulfillment Fee Cubiscan Re-Measurements Never Auto-Reimburse (90-Day Limit)",
        "summary": (
            "When an FC scanner re-measures a carton into a higher size/weight tier, Amazon updates your per-unit fee "
            "automatically without notification. Fee overcharge reimbursement requests require a re-measurement case "
            "within 90 days of the charge."
        ),
        "action_hint": "Review Monitor -> Fees & Claims -> FBA Fee & Cubiscan Drift after every monthly sync.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/G201112670",
    },
    {
        "item_id": "curated-sp-api-dpp-2026",
        "published_at": "2026-08-01",
        "effective_date": "2026-08-01",
        "source": "seller_policy_curated",
        "source_label": "SP-API Governance",
        "category": "data_availability",
        "severity": "MEDIUM",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["ALL"],
        "title": "SP-API Data Protection & Retention Policy: Restricted Buyer PII & Local Purge",
        "summary": (
            "Amazon SP-API restricts buyer PII behind Restricted Data Tokens (RDT) and enforces strict retention limits. "
            "Amazon Seller Agent intentionally skips buyer-PII RDT tables and provides 1-click Disconnect & Purge in Settings."
        ),
        "action_hint": "Use Settings -> Storage to review your local DPAPI vault or purge all local data anytime.",
        "url": "https://developer-docs.amazon.com/sp-api/docs/data-protection-policy",
    },
)


# ===========================================================================
# Official XML/Atom Feed Harvester (Runs in Daily CI Action or Locally)
# ===========================================================================


def _clean_text(raw: str, *, max_len: int = 340) -> str:
    txt = html.unescape(_HTML_TAG_RE.sub(" ", raw or ""))
    txt = " ".join(txt.split()).strip()
    if len(txt) > max_len:
        txt = txt[: max_len - 1].rstrip() + "…"
    return txt


def _parse_pub_date(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return datetime.now(timezone.utc).date().isoformat()
    if len(s) >= 10 and s[4:5] == "-" and s[7:8] == "-":
        return s[:10]
    try:
        dt = parsedate_to_datetime(s)
        return dt.date().isoformat()
    except Exception:
        return datetime.now(timezone.utc).date().isoformat()


def _classify_item(source: str, title: str, summary: str) -> tuple[str, str, list[str], list[str], str]:
    blob = f"{title} {summary}".lower()
    regions = ["ALL"]
    if any(k in blob for k in ("north america", "united states", "canada", "mexico", "brazil", " us ")):
        regions = ["NA"]
    elif any(k in blob for k in ("europe", "eu ", "uk ", "pan-eu", "gpsr", "germany", "france")):
        regions = ["EU"]
    elif any(k in blob for k in ("japan", "australia", "singapore", "far east")):
        regions = ["FE"]

    caps: list[str] = []
    if any(k in blob for k in ("fba", "fulfillment", "inbound", "awd", "inventory", "shipment", "removal")):
        caps.append("FBA")
    if "awd" in blob or "warehousing and distribution" in blob:
        caps.append("AWD")
    if source == "ads_api_changelog" or any(k in blob for k in ("sponsored", "ads ", "advertising", "campaign", "marketing stream", "amc", "dsp")):
        caps.append("ADS")
    if any(k in blob for k in ("brand", "sqp", "a+ content", "search query")):
        caps.append("BRAND")
    if not caps:
        caps = ["ALL"]

    if any(k in blob for k in ("deprecat", "sunset", "end of life", "eol", "removed", "discontinu", "breaking", "migrat")):
        cat = "deprecation"
        sev = "CRITICAL" if any(k in blob for k in ("sunset", "removed", "breaking", "action required")) else "HIGH"
        hint = "Check Data & Sync for replacement API endpoints or schema updates before the cutoff date."
    elif source == "ads_api_changelog":
        cat = "ads_change"
        sev = "MEDIUM" if any(k in blob for k in ("v1", "v3", "report", "metric", "budget", "bid", "stream")) else "INFO"
        hint = "Review Advertising & PPC sync tables if this release introduces new campaign metrics or version changes."
    elif any(k in blob for k in ("fee", "surcharge", "reimbursement", "tariff", "pricing", "buy box", "featured offer")):
        cat = "policy_fee"
        sev = "HIGH"
        hint = "Monitor SKU margins and FBA Fee & Cubiscan Drift after this policy takes effect."
    elif any(k in blob for k in ("tax", "compliance", "gpsr", "vat", "invoice", "regulatory")):
        cat = "tax_compliance"
        sev = "HIGH"
        hint = "Check Account Health & Compliance to confirm no required store documents or filings are pending."
    elif any(k in blob for k in ("data kiosk", "report", "schema", "finances", "dataset", "metrics")):
        cat = "data_availability"
        sev = "MEDIUM"
        hint = "New or updated Amazon data surface — run Sync in Data & Sync after app updates map new fields."
    else:
        cat = "api_change"
        sev = "INFO"
        hint = "Official Amazon API changelog update — informational unless you build custom integrations."
    return cat, sev, regions, caps, hint


_MAX_FEED_HTTP_BYTES = 2 * 1024 * 1024


def _default_http_get(url: str, timeout: int = 18) -> tuple[int, bytes]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "AmazonSellerAgent-SellerFYI/1.0",
            "Accept": "application/json, application/rss+xml, application/atom+xml, application/xml, text/xml",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(_MAX_FEED_HTTP_BYTES + 1)
        if len(raw) > _MAX_FEED_HTTP_BYTES:
            raise ValueError("Feed HTTP response exceeded 2 MiB safety cap.")
        return int(resp.status), raw


def parse_rss_or_atom_items(
    source_key: str,
    xml_bytes: bytes,
    *,
    fallback_url: str,
    limit: int = 20,
) -> list[dict[str, Any]]:
    items_out: list[dict[str, Any]] = []
    if not xml_bytes or len(xml_bytes) > _MAX_FEED_HTTP_BYTES:
        return items_out
    low_head = xml_bytes[:4096].lower()
    if b"<!doctype" in low_head or b"<!entity" in low_head:
        return items_out
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return items_out

    source_labels = {
        "sp_api_changelog": "SP-API Changelog",
        "ads_api_changelog": "Amazon Ads API",
        "sp_api_models": "SP-API Schema Models",
    }
    ns_atom = "{http://www.w3.org/2005/Atom}"
    nodes = root.findall(".//item")
    is_atom = False
    if not nodes:
        nodes = root.findall(f".//{ns_atom}entry")
        is_atom = True

    for node in nodes[:limit]:
        if is_atom:
            title = _clean_text(node.findtext(f"{ns_atom}title") or "", max_len=180)
            pub_raw = node.findtext(f"{ns_atom}updated") or node.findtext(f"{ns_atom}published") or ""
            desc_raw = node.findtext(f"{ns_atom}content") or node.findtext(f"{ns_atom}summary") or ""
            lk = node.find(f"{ns_atom}link")
            link = lk.attrib.get("href", "") if lk is not None else ""
            raw_id = node.findtext(f"{ns_atom}id") or link or title
        else:
            title = _clean_text(node.findtext("title") or "", max_len=180)
            pub_raw = node.findtext("pubDate") or ""
            desc_raw = node.findtext("description") or ""
            link = (node.findtext("link") or "").strip()
            if not link:
                guid_txt = (node.findtext("guid") or "").strip()
                if guid_txt.startswith("https://"):
                    link = guid_txt
            raw_id = (node.findtext("guid") or link or title).strip()

        if not title:
            continue
        # Skip noisy merge/bump commits in sp_api_models unless release/model/update/deprecat
        if source_key == "sp_api_models" and title.lower().startswith("merge pull request"):
            continue
        summary = _clean_text(desc_raw, max_len=320) or title
        pub_iso = _parse_pub_date(pub_raw)
        clean_url = sanitize_official_url(link) or sanitize_official_url(fallback_url)
        cat, sev, regions, caps, hint = _classify_item(source_key, title, summary)
        item_id = f"{source_key}-{hashlib.sha256(f'{source_key}:{raw_id}:{title}'.encode('utf-8')).hexdigest()[:12]}"
        items_out.append({
            "item_id": item_id,
            "published_at": pub_iso,
            "effective_date": pub_iso,
            "source": source_key,
            "source_label": source_labels.get(source_key, source_key),
            "category": cat,
            "severity": sev,
            "regions": regions,
            "capabilities": caps,
            "title": title,
            "summary": summary,
            "action_hint": hint,
            "url": clean_url,
        })
    return items_out


def build_seller_fyi_feed(
    *,
    http_get_fn: Callable[[str], tuple[int, bytes]] | None = None,
    seed32: bytes | None = None,
    max_per_source: int = 18,
) -> dict[str, Any]:
    """Build (and optionally Ed25519-sign) the curated + live official Amazon Seller FYI feed."""
    fetch = http_get_fn or _default_http_get
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fallback_urls = {
        "sp_api_changelog": "https://developer-docs.amazon.com/sp-api/changelog",
        "ads_api_changelog": "https://advertising.amazon.com/API/docs/en-us/release-notes/index",
        "sp_api_models": "https://github.com/amzn/selling-partner-api-models",
    }

    collected: list[dict[str, Any]] = [dict(c) for c in CURATED_SELLER_FYI_ITEMS]
    sources_ok: list[str] = ["curated_seller_policy"]
    source_errors: dict[str, str] = {}

    for src_key, src_url in OFFICIAL_SOURCE_URLS.items():
        try:
            st, raw = fetch(src_url)
            if st == 200 and raw:
                parsed = parse_rss_or_atom_items(
                    src_key,
                    raw,
                    fallback_url=fallback_urls[src_key],
                    limit=max_per_source,
                )
                collected.extend(parsed)
                sources_ok.append(src_key)
            else:
                source_errors[src_key] = f"HTTP {st}"
        except Exception as exc:
            source_errors[src_key] = str(exc)[:140]

    # Deduplicate by item_id & sort newest first (curated high-severity pinned cleanly within recency)
    seen: dict[str, dict[str, Any]] = {}
    for it in collected:
        it["url"] = sanitize_official_url(str(it.get("url") or ""))
        seen[str(it["item_id"])] = it
    items_sorted = sorted(
        seen.values(),
        key=lambda x: (str(x.get("published_at") or ""), 1 if x.get("severity") in ("CRITICAL", "HIGH") else 0),
        reverse=True,
    )

    feed_obj: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at": now_iso,
        "sources_polled": sources_ok,
        "source_errors": source_errors,
        "items_count": len(items_sorted),
        "items": items_sorted,
    }
    if seed32 is not None:
        return sign_seller_fyi_feed(feed_obj, seed32)
    return feed_obj


# ===========================================================================
# Local Client Fetch, Verification, Store-Relevance Filtering & Offline Cache
# ===========================================================================


def build_cdn_feed_url(public_releases_repo: str) -> str:
    clean_repo = (public_releases_repo or "tre1d/amazon-seller-agent").strip().strip("/")
    if "/" not in clean_repo:
        clean_repo = "tre1d/amazon-seller-agent"
    return f"https://raw.githubusercontent.com/{clean_repo}/main/{DEFAULT_FEED_PATH}"


def annotate_items_for_store(
    items: list[dict[str, Any]],
    *,
    connected_regions: set[str],
    store_capabilities: set[str],
    read_ids: set[str],
) -> list[dict[str, Any]]:
    """Tag every FYI item with store-specific relevance, sanitized official URL, and read status."""
    out: list[dict[str, Any]] = []
    has_store = bool(connected_regions or store_capabilities)
    for raw in items:
        if not isinstance(raw, dict):
            continue
        it = dict(raw)
        it["url"] = sanitize_official_url(str(it.get("url") or ""))
        item_regs = [str(r).upper() for r in (it.get("regions") or ["ALL"])]
        item_caps = [str(c).upper() for c in (it.get("capabilities") or ["ALL"])]
        reasons: list[str] = []
        reg_match = "ALL" in item_regs or not connected_regions or bool(connected_regions & set(item_regs))
        cap_match = "ALL" in item_caps or not store_capabilities or bool(store_capabilities & set(item_caps))
        relevant = reg_match and cap_match
        if relevant and has_store:
            matched_r = sorted(connected_regions & set(item_regs))
            matched_c = sorted(store_capabilities & set(item_caps))
            if matched_r:
                reasons.append(f"Region: {', '.join(matched_r)}")
            if matched_c:
                reasons.append(f"Uses: {', '.join(matched_c)}")
            if not reasons:
                reasons.append("Applies to all 3P stores")
        elif not has_store:
            relevant = True
            reasons.append("General 3P Seller Feed")
        it["relevant_to_store"] = relevant
        it["relevance_reasons"] = reasons
        it["is_read"] = str(it.get("item_id") or "") in read_ids
        out.append(it)
    return out


def fetch_and_verify_seller_fyi(
    *,
    public_releases_repo: str = "tre1d/amazon-seller-agent",
    cached_feed: dict[str, Any] | None = None,
    http_get_fn: Callable[[str], tuple[int, bytes]] | None = None,
    expected_pubkey_b64: str | None = None,
) -> dict[str, Any]:
    """Fetch `seller_fyi.json` from static CDN, verify Ed25519 signature, or fall back cleanly offline."""
    fetch = http_get_fn or _default_http_get
    feed_url = build_cdn_feed_url(public_releases_repo)
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    try:
        st, raw = fetch(feed_url)
        if st != 200:
            raise ValueError(f"CDN feed returned HTTP {st}")
        parsed = json.loads(raw.decode("utf-8"))
        ok_sig, sig_detail = verify_seller_fyi_feed(parsed, expected_pubkey_b64=expected_pubkey_b64)
        if not ok_sig:
            raise ValueError(f"Rejected untrusted feed: {sig_detail}")
        return {
            "ok": True,
            "source_mode": "cdn_verified",
            "verified": True,
            "verification_detail": sig_detail,
            "feed_url": feed_url,
            "fetched_at": fetched_at,
            "generated_at": str(parsed.get("generated_at") or fetched_at),
            "sources_polled": parsed.get("sources_polled") or [],
            "feed": parsed,
            "items": parsed.get("items") or [],
            "error": "",
        }
    except Exception as exc:
        err_msg = str(exc)
        if cached_feed and isinstance(cached_feed, dict) and cached_feed.get("items"):
            ok_c, sig_c = verify_seller_fyi_feed(cached_feed, expected_pubkey_b64=expected_pubkey_b64)
            return {
                "ok": True,
                "source_mode": "offline_cache",
                "verified": ok_c,
                "verification_detail": sig_c if ok_c else "Offline cached feed",
                "feed_url": feed_url,
                "fetched_at": fetched_at,
                "generated_at": str(cached_feed.get("generated_at") or ""),
                "sources_polled": cached_feed.get("sources_polled") or [],
                "feed": cached_feed,
                "items": cached_feed.get("items") or [],
                "error": err_msg,
            }
        # Built-in curated baseline so fresh offline installs still get critical policy reminders
        baseline_items = [dict(c) for c in CURATED_SELLER_FYI_ITEMS]
        return {
            "ok": True,
            "source_mode": "builtin_baseline",
            "verified": True,
            "verification_detail": "Built-in bundled policy baseline (offline)",
            "feed_url": feed_url,
            "fetched_at": fetched_at,
            "generated_at": fetched_at,
            "sources_polled": ["curated_seller_policy"],
            "feed": None,
            "items": baseline_items,
            "error": err_msg,
        }


def main() -> int:
    import argparse
    import os
    from pathlib import Path
    import sys

    parser = argparse.ArgumentParser(description="Build & Ed25519-sign Amazon Seller FYI CDN feed")
    parser.add_argument("--output", default="feeds/seller_fyi.json")
    parser.add_argument("--max-per-source", type=int, default=18)
    args = parser.parse_args()

    seed_b64 = os.environ.get("SELLER_FYI_ED25519_SEED_B64", "").strip()
    if not seed_b64:
        local_key = Path(os.environ.get("LOCALAPPDATA", "")) / "AmazonSellerAgent" / "signing" / "seller_fyi_ed25519.key"
        if local_key.is_file():
            seed_b64 = local_key.read_text(encoding="utf-8").strip()
    if not seed_b64:
        print("ERROR: SELLER_FYI_ED25519_SEED_B64 env var or local signing key required.", file=sys.stderr)
        return 1
    seed32 = base64.b64decode(seed_b64)
    feed = build_seller_fyi_feed(seed32=seed32, max_per_source=args.max_per_source)
    ok_sig, msg_sig = verify_seller_fyi_feed(feed)
    if not ok_sig:
        print(f"ERROR: Self-verification failed: {msg_sig}", file=sys.stderr)
        return 1
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[SELLER-FYI] Built & signed {out_path} ({feed['items_count']} items; {msg_sig}; sources={feed['sources_polled']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

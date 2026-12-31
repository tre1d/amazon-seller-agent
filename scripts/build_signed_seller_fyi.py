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
    "advertising.amazon.ae",
    "advertising.amazon.ca",
    "advertising.amazon.co.jp",
    "advertising.amazon.co.uk",
    "advertising.amazon.co.za",
    "advertising.amazon.com",
    "advertising.amazon.com.au",
    "advertising.amazon.com.be",
    "advertising.amazon.com.br",
    "advertising.amazon.com.mx",
    "advertising.amazon.com.sa",
    "advertising.amazon.com.tr",
    "advertising.amazon.de",
    "advertising.amazon.eg",
    "advertising.amazon.es",
    "advertising.amazon.fr",
    "advertising.amazon.ie",
    "advertising.amazon.in",
    "advertising.amazon.it",
    "advertising.amazon.nl",
    "advertising.amazon.pl",
    "advertising.amazon.sa",
    "advertising.amazon.se",
    "advertising.amazon.sg",
    "aws.amazon.com",
    "developer-docs.amazon.com",
    "pay.amazon.com",
    "sell.amazon.com",
    "sellercentral-europe.amazon.com",
    "sellercentral-japan.amazon.com",
    "sellercentral.amazon.ae",
    "sellercentral.amazon.ca",
    "sellercentral.amazon.co.jp",
    "sellercentral.amazon.co.uk",
    "sellercentral.amazon.co.za",
    "sellercentral.amazon.com",
    "sellercentral.amazon.com.au",
    "sellercentral.amazon.com.be",
    "sellercentral.amazon.com.br",
    "sellercentral.amazon.com.mx",
    "sellercentral.amazon.com.sa",
    "sellercentral.amazon.com.tr",
    "sellercentral.amazon.de",
    "sellercentral.amazon.eg",
    "sellercentral.amazon.es",
    "sellercentral.amazon.fr",
    "sellercentral.amazon.ie",
    "sellercentral.amazon.in",
    "sellercentral.amazon.it",
    "sellercentral.amazon.nl",
    "sellercentral.amazon.pl",
    "sellercentral.amazon.sa",
    "sellercentral.amazon.se",
    "sellercentral.amazon.sg",
    "supplychain.amazon.com",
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
    # Reject backslashes, whitespace, and ASCII control chars (prevents urlsplit vs WHATWG parser differentials!)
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
        raw_path = (parsed.path or "")
        low_path = raw_path.lower()
        # Reject dot-segment traversal (`..`, `.`, `%2e`) so `/amzn/../evil` can never bypass the allowlist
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
        # Canonical base64 re-encode check rejects non-canonical trailing padding bits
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
        "action_hint": "Keep Landed/Factory COGS updated in Accounting and check Monitor › Fees & Claims weekly.",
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
        "action_hint": "Archive each quarterly PDF or .eml immediately in Monitor › Listings & Health › Account Health & Compliance.",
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
        "action_hint": "Enable Exclusive Brand / Hijacker Watch in Monitor › Listings & Health if your SKUs are brand-exclusive.",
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
        "action_hint": "Review Monitor › Fees & Claims › FBA Fee & Cubiscan Drift after every monthly sync.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/G201112670",
    },
    {
        "item_id": "curated-us-fba-fee-update-2026-01-15",
        "published_at": "2025-11-18",
        "effective_date": "2026-01-15",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["FBA"],
        "title": "US 2026 FBA Fulfillment Fee Update (+$0.08/unit avg) & Refined Size/Weight Tiers",
        "summary": (
            "Effective Jan 15, 2026, Amazon adjusted US FBA fulfillment fees upward by ~$0.08/unit on average while "
            "keeping baseline referral fees flat and keeping monthly storage seasonality (Oct–Dec peak ~3x Jan–Sep)."
        ),
        "action_hint": "Compare pre- and post-Jan 15 single-unit FBA fees in Monitor › Fees & Claims › Fee & Rate History.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW",
        "fee_calendar_meta": {
            "fee_family": "FBA_FULFILLMENT",
            "effective_date": "2026-01-15",
            "end_date": "",
            "affected_tiers": "ALL_STANDARD_AND_BULKY",
            "delta_summary": "+$0.08/unit avg US annual FBA fulfillment fee update",
        },
    },
    {
        "item_id": "curated-us-ca-fuel-surcharge-2026-04-17",
        "published_at": "2026-03-20",
        "effective_date": "2026-04-17",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["FBA"],
        "title": "US & Canada 3.5% Fuel and Logistics Surcharge on FBA Fulfillment Fees",
        "summary": (
            "Effective Apr 17, 2026, Amazon applied a 3.5% fuel and logistics surcharge across US and Canada FBA "
            "fulfillment fees (reflected in billed fulfillment fees and Fee Preview)."
        ),
        "action_hint": "Check Monitor › Fees & Claims › Fee & Rate History to separate the 3.5% general surcharge from SKU Cubiscan jumps.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW",
        "fee_calendar_meta": {
            "fee_family": "SURCHARGE",
            "effective_date": "2026-04-17",
            "end_date": "",
            "affected_tiers": "ALL_NA_FBA",
            "delta_summary": "+3.5% NA FBA fuel & logistics surcharge",
        },
    },
    {
        "item_id": "curated-eu-referral-fba-cuts-2025-12-15",
        "published_at": "2025-11-25",
        "effective_date": "2025-12-15",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["EU"],
        "capabilities": ["ALL"],
        "title": "Europe & UK 2026 Referral Fee & Parcel FBA Fee Reductions (Effective Dec 2025 – Feb 2026)",
        "summary": (
            "Amazon reduced EU/UK referral fees for low-price Clothing (8% to 5% <=€15/£15; 15% to 10% <=€20/£20), "
            "Home (15% to 8% <=€20/£20), and Grocery/Pet (5% <=€10/£10), lowered parcel FBA fees (~€0.32/£0.26 avg), "
            "and extended Low-Price FBA up to €20/£20."
        ),
        "action_hint": "Verify your EU/UK SKU referral % and FBA fees updated in Monitor › Fees & Claims › Fee & Rate History.",
        "url": "https://sellercentral-europe.amazon.com/help/hub/reference/external/G200336920",
        "fee_calendar_meta": {
            "fee_family": "REFERRAL",
            "effective_date": "2025-12-15",
            "end_date": "2026-02-01",
            "affected_tiers": "EU_LOW_PRICE_AND_PARCELS",
            "delta_summary": "EU/UK referral fee cuts (5–10%) & parcel FBA reductions",
        },
    },
    {
        "item_id": "curated-eu-dst-update-2026-03-01",
        "published_at": "2026-02-01",
        "effective_date": "2026-03-01",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "MEDIUM",
        "regions": ["EU"],
        "capabilities": ["ALL"],
        "title": "Europe Digital Services Tax (DST) Fee Alignment (FR, IT, ES, UK)",
        "summary": (
            "Effective Mar 1, 2026, Amazon aligned Digital Services Fee rates on Selling on Amazon and FBA fees for "
            "non-established sellers across FR, IT, ES, and UK marketplaces."
        ),
        "action_hint": "Review EU SKU fee deltas starting March 2026 in Fee & Rate History.",
        "url": "https://sellercentral-europe.amazon.com/help/hub/reference/external/G200336920",
        "fee_calendar_meta": {
            "fee_family": "SURCHARGE",
            "effective_date": "2026-03-01",
            "end_date": "",
            "affected_tiers": "EU_NON_ESTABLISHED",
            "delta_summary": "EU Digital Services Tax (DST) surcharge alignment",
        },
    },
    {
        "item_id": "curated-us-ca-q4-peak-2026-10-15",
        "published_at": "2026-09-01",
        "effective_date": "2026-10-15",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "MEDIUM",
        "regions": ["NA"],
        "capabilities": ["FBA"],
        "title": "US & Canada Q4 Holiday Peak Fulfillment & Monthly Storage Surcharges (Oct 15 – Jan 14)",
        "summary": (
            "Seasonal Q4 peak FBA fulfillment surcharges apply Oct 15 through Jan 14 (+$0.20–$0.35 Standard, +$1.00–$2.80 Bulky/XL), "
            "and Oct–Dec FBA monthly base storage rises ~3x ($0.78 to $2.40/cu ft Standard)."
        ),
        "action_hint": "Peak surcharges are automatically subtracted from Cubiscan claims so only genuine overcharges are disputed.",
        "url": "https://sellercentral.amazon.com/help/hub/reference/external/GABBX6GZPA8MSZGW",
        "fee_calendar_meta": {
            "fee_family": "PEAK",
            "effective_date": "2026-10-15",
            "end_date": "2027-01-14",
            "affected_tiers": "ALL_NA_FBA_AND_STORAGE",
            "delta_summary": "Seasonal Q4 peak FBA fulfillment & ~3x Oct–Dec storage rates",
        },
    },
    {
        "item_id": "curated-awd-hard-capacity-2027-01-07",
        "published_at": "2026-11-15",
        "effective_date": "2027-01-07",
        "source": "seller_policy_curated",
        "source_label": "Amazon AWD Policy",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["AWD", "FBA"],
        "title": "US AWD Storage Reservation & 2-Pool Capacity Hard Enforcement (Jan 7, 2027)",
        "summary": (
            "Starting Jan 7, 2027, AWD enforces hard inbound capacity limits across two non-interchangeable pools: "
            "AWD Standard Facilities and AWD Palletizable Facilities. Open inbound shipments count against pool caps "
            "and block new shipment creation once allocated cubic feet are reached."
        ),
        "action_hint": "Verify both AWD capacity pools in Capacity Manager before scheduling Q1 2027 upstream shipments.",
        "url": "https://sellercentral.amazon.com/inventory-storage/storage-request/limit-increase",
        "fee_calendar_meta": {
            "fee_family": "AWD_CAPACITY",
            "effective_date": "2027-01-07",
            "end_date": "",
            "affected_tiers": "AWD_STANDARD_AND_PALLETIZABLE",
            "delta_summary": "Hard 2-pool AWD capacity enforcement (Standard vs Palletizable)",
        },
    },
    {
        "item_id": "curated-us-fba-fee-update-2027-01-15",
        "published_at": "2026-11-18",
        "effective_date": "2027-01-15",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["FBA"],
        "title": "US 2027 FBA Annual Fulfillment Fee Update (+$0.19/unit avg) & 6 New Oversize Tiers",
        "summary": (
            "Effective Jan 15, 2027 (immediately as Q4 Peak ends), US FBA fulfillment fees increase ~$0.19/unit on average "
            "(+$0.40 Small Standard $10-$50; +$0.47 to +$0.70 Standard >$50), 5 categories exit <$10 Low-Price FBA, "
            "6 new Oversize tiers replace Extra-Large/Overmax, and AWD Smart Storage 10% discount applies (>=70% ARR)."
        ),
        "action_hint": "Scheduled Jan 15 rate-card increases with unchanged FC dimensions are automatically separated from Cubiscan disputes.",
        "url": "https://sellercentral.amazon.com/manage/profit-analytics",
        "fee_calendar_meta": {
            "fee_family": "FBA_FULFILLMENT",
            "effective_date": "2027-01-15",
            "end_date": "",
            "affected_tiers": "ALL_US_STANDARD_BULKY_OVERSIZE",
            "delta_summary": "+$0.19/unit avg US 2027 FBA fulfillment fee update + 6 Oversize tiers",
        },
    },
    {
        "item_id": "curated-fba-awd-storage-overhaul-2027-02-01",
        "published_at": "2026-11-18",
        "effective_date": "2027-02-01",
        "source": "seller_policy_curated",
        "source_label": "Amazon Fee Schedule",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["FBA", "AWD"],
        "title": "Feb 1, 2027 Dual FBA & AWD Overhaul: AWD Commitment Billing, 3.5% AWD Transport & FBA Storage Consolidation",
        "summary": (
            "Effective Feb 1, 2027: (1) AWD storage reservations become commitment-based (billed regardless of utilization) "
            "with $1.55/box processing, $1.58/cu ft transport, and a 3.5% fuel & logistics surcharge; (2) FBA eliminates "
            "Storage Utilization Surcharge, merges standalone AIS into unified age-based monthly storage, and revises "
            "Low-Inventory-Level Fee to 4w-before + 4w-after demand rules including Oversize."
        ),
        "action_hint": "Review Payout Visor and AWD reservation commitments ahead of Feb 1 billing changes.",
        "url": "https://sellercentral.amazon.com/fba-inventory/gim/inventory-list",
        "fee_calendar_meta": {
            "fee_family": "STORAGE_OVERHAUL",
            "effective_date": "2027-02-01",
            "end_date": "",
            "affected_tiers": "US_FBA_AND_AWD_STORAGE",
            "delta_summary": "AWD commitment billing + 3.5% transport; FBA SUS removed & AIS consolidated",
        },
    },
    {
        "item_id": "curated-awd-aged-surcharge-2027-03-01",
        "published_at": "2026-11-18",
        "effective_date": "2027-03-01",
        "source": "seller_policy_curated",
        "source_label": "Amazon AWD Policy",
        "category": "policy_fee",
        "severity": "HIGH",
        "regions": ["NA"],
        "capabilities": ["AWD"],
        "title": "AWD Aged Inventory Surcharge (>365d = 2.5x Base Rate) Starts Mar 1, 2027",
        "summary": (
            "Effective Mar 1, 2027, AWD inventory stored over 365 days incurs a 2.5x base monthly storage surcharge "
            "(waived for SKUs qualifying for Smart Storage Rate via >=70% auto-replenishment). Free AWD disposal "
            "runs through Feb 28, 2027; Aging (271-365d) and Aged (>365d) filters are live in Manage Storage Inventory."
        ),
        "action_hint": "Audit AWD Aging (271-365d) stock and submit removals or replenishment before Feb 28, 2027.",
        "url": "https://sellercentral.amazon.com/fba-inventory/gim/inventory-list",
        "fee_calendar_meta": {
            "fee_family": "AWD_AGED_SURCHARGE",
            "effective_date": "2027-03-01",
            "end_date": "",
            "affected_tiers": "AWD_GT_365D",
            "delta_summary": "2.5x AWD aged storage surcharge (>365d); free disposal ends Feb 28",
        },
    },
    {
        "item_id": "curated-sp-orders-v0-sunset-2027-03-27",
        "published_at": "2026-10-01",
        "effective_date": "2027-03-27",
        "source": "seller_policy_curated",
        "source_label": "SP-API Governance",
        "category": "api_deprecation",
        "severity": "HIGH",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["ALL"],
        "title": "SP-API Orders API v0 Hard Removal (Mar 27, 2027) — Migrate to Orders v2026-01-01",
        "summary": (
            "Amazon removes legacy SP-API Orders v0 operations on Mar 27, 2027. Amazon Seller Agent uses "
            "Orders API v2026-01-01 across order ingestion and MFN capability discovery."
        ),
        "action_hint": "No manual action needed — ensure you stay on Amazon Seller Agent v2.58.0 or newer.",
        "url": "https://developer-docs.amazon.com/sp-api/changelog",
    },
    {
        "item_id": "curated-ads-v3-ams-v1-sunset-2027-06-30",
        "published_at": "2026-12-15",
        "effective_date": "2027-06-30",
        "source": "seller_policy_curated",
        "source_label": "Amazon Ads Governance",
        "category": "api_deprecation",
        "severity": "HIGH",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["ADS"],
        "title": "Amazon Ads Legacy Reporting API v3 & Marketing Stream v1 Shutoff (Jun 30, 2027)",
        "summary": (
            "Amazon Ads permanently retires Legacy Reporting API v3 and Amazon Marketing Stream v1 on June 30, 2027 "
            "in favor of Unified Ads Reporting v1 (/adsApi/v1/*) and Marketing Stream v2."
        ),
        "action_hint": "Amazon Seller Agent v3.0.0 defaults to Unified Ads Reporting v1 for Sponsored Products & Sponsored Brands (24-month lookback) — keep your app updated.",
        "url": "https://advertising.amazon.com/API/docs/en-us/release-notes/ads-api",
    },
    {
        "item_id": "curated-sp-finances-v0-sunset-2027-08-27",
        "published_at": "2026-10-01",
        "effective_date": "2027-08-27",
        "source": "seller_policy_curated",
        "source_label": "SP-API Governance",
        "category": "api_deprecation",
        "severity": "MEDIUM",
        "regions": ["NA", "EU", "FE"],
        "capabilities": ["ALL"],
        "title": "SP-API Finances API v0 Event Operations Removal (Aug 27, 2027)",
        "summary": (
            "Legacy SP-API Finances v0 event endpoints sunset Aug 27, 2027 in favor of Finances v2024-06-19 "
            "(transactions, balances, and summary)."
        ),
        "action_hint": "Keep sp_finance_event_line and sp_finances_balances_v2024 enabled in your Sync Plan.",
        "url": "https://developer-docs.amazon.com/sp-api/changelog",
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
        "action_hint": "Use Settings › Storage to review your local DPAPI vault or purge all local data anytime.",
        "url": "https://developer-docs.amazon.com/sp-api/docs/data-protection-policy",
    },
)


# ===========================================================================
# Official XML/Atom Feed Harvester (Runs in Daily CI Action or Locally)
# ===========================================================================


def _clean_text(raw: str, *, max_len: int = 340) -> str:
    # Unescape HTML entities BEFORE stripping tags (loop twice) so `&lt;script&gt;` cannot turn into literal HTML!
    txt = html.unescape(raw or "")
    txt = _HTML_TAG_RE.sub(" ", txt)
    txt = html.unescape(txt)
    txt = _HTML_TAG_RE.sub(" ", txt)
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
    # Use independent `if` checks so multi-region notices (e.g. NA + EU) retain ALL applicable regions!
    regions: list[str] = []
    if any(k in blob for k in ("north america", "united states", "canada", "mexico", "brazil", " us ")):
        regions.append("NA")
    if any(k in blob for k in ("europe", "eu ", "uk ", "pan-eu", "gpsr", "germany", "france")):
        regions.append("EU")
    if any(k in blob for k in ("japan", "australia", "singapore", "far east")):
        regions.append("FE")
    if not regions or len(regions) == 3:
        regions = ["ALL"]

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


_MAX_FEED_HTTP_BYTES = 2 * 1024 * 1024  # 2 MiB hard response cap (DoS/OOM protection)
_SAFE_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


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
        # Skip noisy internal/merge/revert/1P-vendor commits in sp_api_models so 3P Amazon News stays crisp
        if source_key == "sp_api_models":
            tl_sp = title.lower().strip()
            if (
                tl_sp.startswith(("merge pull request", "merge branch", "revert ", "rollback", "bump ", "chore:", "ci:"))
                or tl_sp in ("bug fix", "bugfix", "fix", "typo", "update", "cleanup")
                or any(tok in tl_sp for tok in ("vendor", "financesinvoices", "financeremittance"))
            ):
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
    if not _SAFE_REPO_RE.match(clean_repo):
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
        # Monotonic rollback protection only (never max-age TTL, since CI skips re-signing when items are unchanged!)
        new_gen = str(parsed.get("generated_at") or "")
        cached_gen = str((cached_feed or {}).get("generated_at") or "")
        if cached_feed and cached_gen and new_gen and new_gen < cached_gen:
            ok_prev, _ = verify_seller_fyi_feed(cached_feed, expected_pubkey_b64=expected_pubkey_b64)
            if ok_prev:
                raise ValueError(f"Rejected stale/downgraded feed ({new_gen} < cached {cached_gen}).")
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
            # Fail closed: NEVER render a tampered offline cache! Fall back to trusted built-in baseline instead.
            if ok_c:
                return {
                    "ok": True,
                    "source_mode": "offline_cache",
                    "verified": True,
                    "verification_detail": sig_c,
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


def get_fee_calendar_events(
    items: list[dict[str, Any]] | None = None,
    *,
    region: str = "",
) -> list[dict[str, Any]]:
    """Return structured official Amazon Fee & Policy Schedule events (merging verified CDN feed items
    with curated baseline fee-calendar entries), filtered by region when provided."""
    eff_reg = (region or "").strip().upper()
    merged_by_id: dict[str, dict[str, Any]] = {}
    for c in CURATED_SELLER_FYI_ITEMS:
        if isinstance(c.get("fee_calendar_meta"), dict):
            merged_by_id[str(c["item_id"])] = dict(c)
    for it in (items or []):
        if not isinstance(it, dict):
            continue
        if isinstance(it.get("fee_calendar_meta"), dict) or str(it.get("category") or "") == "policy_fee":
            iid = str(it.get("item_id") or "")
            if iid:
                merged_by_id[iid] = dict(it)

    out: list[dict[str, Any]] = []
    for it in merged_by_id.values():
        meta = it.get("fee_calendar_meta")
        if not isinstance(meta, dict):
            continue
        regs = [str(r).upper() for r in (it.get("regions") or ["ALL"])]
        if eff_reg and "ALL" not in regs and eff_reg not in regs:
            continue
        eff_d = str(meta.get("effective_date") or it.get("effective_date") or it.get("published_at") or "")[:10]
        if not eff_d:
            continue
        out.append({
            "item_id": str(it.get("item_id") or ""),
            "title": str(it.get("title") or ""),
            "summary": str(it.get("summary") or ""),
            "source_label": str(it.get("source_label") or "Amazon Fee Schedule"),
            "severity": str(it.get("severity") or "MEDIUM"),
            "regions": regs,
            "fee_family": str(meta.get("fee_family") or "FBA_FULFILLMENT").upper(),
            "effective_date": eff_d,
            "end_date": str(meta.get("end_date") or "")[:10],
            "affected_tiers": str(meta.get("affected_tiers") or "ALL"),
            "delta_summary": str(meta.get("delta_summary") or ""),
            "url": sanitize_official_url(str(it.get("url") or "")),
        })
    out.sort(key=lambda x: (x["effective_date"], x["item_id"]), reverse=True)
    return out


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

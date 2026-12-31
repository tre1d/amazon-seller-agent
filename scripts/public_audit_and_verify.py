"""Public Repository CI, PII/Secret Guard, Docs Link Checker & Ed25519 Signed Release Verifier.

Runs automatically on `tre1d/amazon-seller-agent` for every push, pull request, published
release, and scheduled audit to verify:
  1. Zero leaked API keys, tokens, private keys, personal user paths, non-synthetic emails,
     or forbidden database/vault files across all tracked files AND all GitHub Release notes.
  2. Optional salted SHA-256 forbidden-token check via encrypted CI secret `PRIVACY_AUDIT_HASHES`
     (newline/comma-separated 20-char SHA-256 digests; zero sensitive tokens stored in public repo).
  3. Markdown documentation link integrity across `README.md`, `SECURITY.md`, and `docs/*.md`.
  4. Live GitHub Latest Release verification: fetches `latest.json`, verifies manifest schema,
     confirms HTTP 200 downloadability of the signed installer, and cryptographically verifies
     the Tauri v2 minisign Ed25519 signature against the official public key `A664F0F430167A29`.
"""
from __future__ import annotations

import argparse
import base64
from hashlib import blake2b, sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request

REPO_ROOT = Path(__file__).resolve().parent.parent
HASH_SALT_PREFIX = "amz-repo-guard-v1:"
OFFICIAL_TAURI_PUBKEY_B64 = (
    "dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEE2NjRGMEY0MzAxNjdBMjkK"
    "UldRcGVoWXc5UEJrcHVZWGpITjlWS0pkYlllRlBSdVpEZ09Nek9qY3pHOE11Q05MaHJkblJpKzAK"
)
OFFICIAL_SELLER_FYI_PUBKEY_B64 = "PjpFIQmXKcx7CAkjHXhed5CV7YsJ3n20z2IFZ10vBBY="

FORBIDDEN_SUFFIXES = (
    ".sqlite", ".sqlite3", ".sqlite3-wal", ".sqlite3-shm",
    ".db", ".sql", ".bak", ".dpapi", ".key", ".pem", ".pfx", ".p12",
    ".eml", ".mbox", ".msg",
)
FORBIDDEN_FILENAMES = frozenset({
    ".env", ".env.local", ".env.production", "agent_boot.json", "tauri_updater.key",
})
BINARY_SUFFIXES = frozenset({
    ".png", ".ico", ".icns", ".jpg", ".jpeg", ".webp", ".woff", ".woff2", ".exe", ".dll", ".zip",
})

TOKEN_RE = re.compile(r"[A-Za-z0-9]{5,32}")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Amazon LWA Client Secret", re.compile(r"amzn1\.oa2-cs\.v1\.[0-9a-fA-F]{32,}")),
    ("Amazon LWA Refresh/Access Token", re.compile(r"Atz[ra]\|[A-Za-z0-9\-_+|=%]{40,}")),
    ("AWS IAM Access Key", re.compile(r"\b(?:AKIA|ASIA)(?![0-9A-Z]*EXAMPLE)[0-9A-Z]{16}\b")),
    ("OpenAI / Anthropic Secret Key", re.compile(r"\bsk-(?:proj|live|ant)-[A-Za-z0-9_\-]{24,}\b")),
    ("Google Gemini API Key", re.compile(r"\bAIzaSy[A-Za-z0-9_\-]{33}\b")),
    ("GitHub Personal Access Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("GitHub Fine-Grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("PEM / OpenSSH Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")),
    ("Tauri Minisign Secret Key", re.compile(r"untrusted comment:\s*minisign (?:encrypted )?secret key", re.IGNORECASE)),
)

PERSONAL_PATH_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "Windows Personal User Path",
        re.compile(r"\b[A-Za-z]:(?:\\+|/+)(?:Users)(?:\\+|/+)(?!Public\b|Default\b|All Users\b|<)[A-Za-z0-9._\-]+", re.IGNORECASE),
    ),
    (
        "macOS Personal User Path",
        re.compile(r"(?<![A-Za-z0-9])/Users/(?!Shared\b|<)[A-Za-z0-9._\-]+/"),
    ),
)

EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+\-]+)@([A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b")
ALLOWED_EMAIL_DOMAINS = frozenset({
    "example.com", "example.org", "example.net", "test.local", "localhost",
    "users.noreply.github.com", "amazon.com", "amazon.co.uk", "amazon.de", "tauri.app",
})

DEV_TOOL_AND_PROCESS_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "Internal Dev Tool / Harness Trace",
        re.compile(
            r"\b(?:windsurf|vibe[- ]?cod(?:e|ed|ing)|subagent)\b|\.gemini[/\\]",
            re.IGNORECASE,
        ),
    ),
    (
        "Internal Review / Process Trace",
        re.compile(
            r"\b(?:adversarial\s+(?:audit|pass|review|hardening|p0)|cross-lab\s+adversarial|(?:4|6)-way\s+(?:adversarial|cross-lab)|(?:12|36|46)-(?:reviewer|pass)|am-d\d{2,4})\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Internal Development Milestone Label",
        re.compile(
            r"\b(?:Track\s+[1-4]\s*(?:\(v2|outcomes)|Wave\s+[1-4]\s*(?:\(v2|creates|auto-adds|fixes|backend)|Phase\s+[1-5]\s*\(v2|Phase\s+3:\s+Compact\s+Tabular)",
            re.IGNORECASE,
        ),
    ),
)


def load_forbidden_hashes() -> frozenset[str]:
    raw = os.environ.get("PRIVACY_AUDIT_HASHES", "")
    if not raw.strip():
        return frozenset()
    items = [t.strip().lower() for t in re.split(r"[\s,;]+", raw) if t.strip()]
    return frozenset(h for h in items if re.fullmatch(r"[0-9a-f]{20}", h))


def hash_token(token: str) -> str:
    return sha256((HASH_SALT_PREFIX + token.lower()).encode("utf-8")).hexdigest()[:20]


def audit_text(
    label: str,
    text: str,
    forbidden_hashes: frozenset[str],
    *,
    check_personal_paths: bool = True,
    check_dev_traces: bool = True,
) -> list[str]:
    violations: list[str] = []
    if forbidden_hashes:
        for match in TOKEN_RE.finditer(text):
            digest = hash_token(match.group(0))
            if digest in forbidden_hashes:
                violations.append(f"{label}: Forbidden private business/account identifier detected (hash={digest})")
                break
    for pat_name, pat in SECRET_PATTERNS:
        if pat.search(text):
            violations.append(f"{label}: {pat_name} detected")
    if check_personal_paths:
        for pat_name, pat in PERSONAL_PATH_PATTERNS:
            m = pat.search(text)
            if m:
                violations.append(f"{label}: {pat_name} detected ({m.group(0)})")
    if check_dev_traces:
        for pat_name, pat in DEV_TOOL_AND_PROCESS_PATTERNS:
            m = pat.search(text)
            if m:
                violations.append(f"{label}: {pat_name} detected ({m.group(0)})")
    for m in EMAIL_RE.finditer(text):
        local_part, domain = m.group(1).lower(), m.group(2).lower()
        if local_part in ("git", "noreply", "support", "security"):
            continue
        if domain in ALLOWED_EMAIL_DOMAINS or domain.endswith(".example.com"):
            continue
        if domain.endswith((".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico", ".icns")):
            continue
        violations.append(f"{label}: Non-synthetic email detected ({local_part}@{domain})")
    return violations


def audit_tracked_files(repo_root: Path, forbidden_hashes: frozenset[str]) -> tuple[int, list[str]]:
    out = subprocess.check_output(["git", "ls-files"], cwd=repo_root, text=True)
    scanned = 0
    violations: list[str] = []
    for rel in out.splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel:
            continue
        fpath = repo_root / rel
        if not fpath.is_file():
            continue
        scanned += 1
        fname = fpath.name
        lower_rel = rel.lower()
        if fname in FORBIDDEN_FILENAMES or any(lower_rel.endswith(s) for s in FORBIDDEN_SUFFIXES):
            violations.append(f"{rel}: Forbidden sensitive/database/key file")
            continue
        raw = fpath.read_bytes()
        if raw.startswith(b"SQLite format 3\x00"):
            violations.append(f"{rel}: Raw SQLite binary header detected")
            continue
        if fpath.suffix.lower() in BINARY_SUFFIXES:
            continue
        text = raw.decode("utf-8", errors="ignore")
        violations.extend(
            audit_text(
                rel,
                text,
                forbidden_hashes,
                check_personal_paths=(rel != "scripts/public_audit_and_verify.py"),
                check_dev_traces=(rel != "scripts/public_audit_and_verify.py"),
            )
        )
    return scanned, violations


def check_markdown_links(repo_root: Path) -> list[str]:
    violations: list[str] = []
    md_files = sorted(
        p for p in repo_root.rglob("*.md")
        if ".git" not in p.parts
    )
    for md in md_files:
        text = md.read_text(encoding="utf-8", errors="ignore")
        rel_md = str(md.relative_to(repo_root)).replace("\\", "/")
        for match in MD_LINK_RE.finditer(text):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0].strip()
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                violations.append(f"{rel_md}: Broken local Markdown link -> {target}")
    return violations


def _http_get(url: str, *, headers: dict[str, str] | None = None, timeout: int = 30) -> tuple[int, bytes]:
    req_headers = {"User-Agent": "amazon-seller-agent-public-ci/1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(resp.status), resp.read()


def verify_minisign_ed25519(pubkey_b64: str, sig_b64: str, payload_bytes: bytes) -> tuple[bool, str]:
    """Cryptographically verify a Tauri v2 minisign Ed25519 signature."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        return False, "Python `cryptography` package is required for Ed25519 signature verification."

    pub_lines = base64.b64decode(pubkey_b64).decode("utf-8").strip().splitlines()
    if len(pub_lines) < 2:
        return False, "Malformed minisign public key."
    pub_raw = base64.b64decode(pub_lines[1].strip())
    if len(pub_raw) != 42 or pub_raw[:2] != b"Ed":
        return False, f"Unexpected minisign public key header ({len(pub_raw)} bytes, alg={pub_raw[:2]!r})."
    pub_key_id = pub_raw[2:10]
    pub_ed = Ed25519PublicKey.from_public_bytes(pub_raw[10:42])

    sig_text = base64.b64decode(sig_b64).decode("utf-8").strip()
    sig_lines = sig_text.splitlines()
    if len(sig_lines) < 4:
        return False, "Malformed minisign signature payload (expected 4 lines)."
    sig_raw = base64.b64decode(sig_lines[1].strip())
    if len(sig_raw) != 74:
        return False, f"Unexpected minisign signature length ({len(sig_raw)} bytes)."
    sig_alg = sig_raw[:2]
    sig_key_id = sig_raw[2:10]
    sig_bytes = sig_raw[10:74]
    if sig_key_id != pub_key_id:
        return False, f"Signature key ID mismatch (expected {pub_key_id.hex()}, got {sig_key_id.hex()})."

    if sig_alg == b"ED":
        digest = blake2b(payload_bytes, digest_size=64).digest()
        pub_ed.verify(sig_bytes, digest)
    elif sig_alg == b"Ed":
        pub_ed.verify(sig_bytes, payload_bytes)
    else:
        return False, f"Unsupported minisign algorithm tag: {sig_alg!r}"

    trusted_line = sig_lines[2]
    if not trusted_line.startswith("trusted comment: "):
        return False, "Missing minisign trusted comment line."
    trusted_body = trusted_line[len("trusted comment: "):].encode("utf-8")
    global_sig = base64.b64decode(sig_lines[3].strip())
    pub_ed.verify(global_sig, sig_bytes + trusted_body)
    return True, f"Verified Ed25519 minisign signature (key {pub_key_id[::-1].hex().upper()}, alg={sig_alg.decode()})"


def verify_github_releases(repo: str, forbidden_hashes: frozenset[str], *, verify_binary_sig: bool = True) -> list[str]:
    violations: list[str] = []
    headers = {"Accept": "application/vnd.github+json"}
    gh_tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if gh_tok:
        headers["Authorization"] = f"Bearer {gh_tok}"

    # 1. Audit all recent GitHub Releases metadata & release notes for PII/secrets
    status, raw = _http_get(f"https://api.github.com/repos/{repo}/releases?per_page=30", headers=headers)
    if status != 200:
        return [f"GitHub Releases API returned HTTP {status} for {repo}"]
    releases = json.loads(raw.decode("utf-8"))
    if not releases:
        print(f"[RELEASE-AUDIT] No published releases found yet on {repo}.")
        return []

    for rel in releases:
        tag = str(rel.get("tag_name") or "unknown")
        combined = f"{rel.get('name') or ''}\n{rel.get('body') or ''}"
        violations.extend(audit_text(f"release:{tag}", combined, forbidden_hashes))

    # 2. Verify latest.json manifest & live Ed25519 cryptographic signature of the latest installer
    latest_url = f"https://github.com/{repo}/releases/latest/download/latest.json"
    st_m, manifest_raw = _http_get(latest_url)
    if st_m != 200:
        violations.append(f"Failed to download {latest_url} (HTTP {st_m})")
        return violations
    manifest_text = manifest_raw.decode("utf-8")
    violations.extend(audit_text("latest.json", manifest_text, forbidden_hashes))

    try:
        manifest = json.loads(manifest_text)
    except ValueError as exc:
        violations.append(f"latest.json is not valid JSON: {exc}")
        return violations

    ver = str(manifest.get("version") or "").strip()
    platforms = manifest.get("platforms") or {}
    if not ver or not isinstance(platforms, dict) or not platforms:
        violations.append("latest.json missing required `version` or `platforms` entries.")
        return violations

    print(f"[RELEASE-AUDIT] Latest release manifest verified: v{ver} ({', '.join(platforms.keys())})")
    for plat_key, entry in platforms.items():
        dl_url = str((entry or {}).get("url") or "").strip()
        sig_b64 = str((entry or {}).get("signature") or "").strip()
        if not dl_url.startswith("https://github.com/"):
            violations.append(f"latest.json[{plat_key}]: download URL must be https://github.com/... (got {dl_url})")
            continue
        if not sig_b64:
            violations.append(f"latest.json[{plat_key}]: missing Ed25519 signature")
            continue
        if verify_binary_sig:
            st_bin, bin_bytes = _http_get(dl_url, timeout=120)
            if st_bin != 200 or len(bin_bytes) < 1024:
                violations.append(f"latest.json[{plat_key}]: installer download failed (HTTP {st_bin}, {len(bin_bytes)} bytes)")
                continue
            ok, msg = verify_minisign_ed25519(OFFICIAL_TAURI_PUBKEY_B64, sig_b64, bin_bytes)
            if not ok:
                violations.append(f"latest.json[{plat_key}]: Ed25519 signature verification FAILED: {msg}")
            else:
                sha = sha256(bin_bytes).hexdigest()[:16]
                print(f"[RELEASE-AUDIT] {plat_key}: {msg} · {len(bin_bytes):,} bytes · sha256={sha}…")

    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Public Amazon Seller Agent CI, Privacy & Release Signature Verifier")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "tre1d/amazon-seller-agent"))
    parser.add_argument("--skip-releases", action="store_true", help="Skip live GitHub Releases & binary signature verification")
    parser.add_argument("--skip-binary-sig", action="store_true", help="Check latest.json schema without downloading installer binary")
    args = parser.parse_args(argv)

    forbidden_hashes = load_forbidden_hashes()
    print(f"[PUBLIC-CI] Loaded {len(forbidden_hashes)} encrypted private-identifier hash guard(s).")

    scanned, violations = audit_tracked_files(REPO_ROOT, forbidden_hashes)
    print(f"[PUBLIC-CI] Scanned {scanned} tracked file(s) for secrets, PII, paths, and leaks.")

    link_issues = check_markdown_links(REPO_ROOT)
    violations.extend(link_issues)
    print(f"[PUBLIC-CI] Checked Markdown documentation links ({len(link_issues)} issue(s)).")

    for req_file in ("LICENSE", "SECURITY.md", "README.md", "CHANGELOG.md"):
        if not (REPO_ROOT / req_file).is_file():
            violations.append(f"Missing required public repository file: {req_file}")

    fyi_path = REPO_ROOT / "feeds" / "seller_fyi.json"
    if not fyi_path.is_file():
        violations.append("Missing required signed feed file: feeds/seller_fyi.json")
    else:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import build_signed_seller_fyi as _fyi_mod

        try:
            fyi_obj = json.loads(fyi_path.read_text(encoding="utf-8"))
            ok_fyi, msg_fyi = _fyi_mod.verify_seller_fyi_feed(
                fyi_obj, expected_pubkey_b64=OFFICIAL_SELLER_FYI_PUBKEY_B64
            )
            if not ok_fyi:
                violations.append(f"feeds/seller_fyi.json: {msg_fyi}")
            else:
                bad_urls = [
                    it.get("url")
                    for it in (fyi_obj.get("items") or [])
                    if it.get("url") and not _fyi_mod.sanitize_official_url(str(it.get("url")))
                ]
                if bad_urls:
                    violations.append(f"feeds/seller_fyi.json: Disallowed non-official URL(s): {bad_urls[:3]}")
                else:
                    print(f"[PUBLIC-CI] feeds/seller_fyi.json: {msg_fyi} · {len(fyi_obj.get('items') or [])} verified items.")
        except Exception as exc:
            violations.append(f"feeds/seller_fyi.json: Could not parse/verify ({exc})")

    flows_path = REPO_ROOT / "feeds" / "seller_central_flows.json"
    if not flows_path.is_file():
        violations.append("Missing required signed feed file: feeds/seller_central_flows.json")
    else:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import build_signed_seller_fyi as _fyi_mod

        try:
            flows_obj = json.loads(flows_path.read_text(encoding="utf-8"))
            ok_fl, msg_fl = _fyi_mod.verify_seller_fyi_feed(
                flows_obj, expected_pubkey_b64=OFFICIAL_SELLER_FYI_PUBKEY_B64
            )
            if not ok_fl:
                violations.append(f"feeds/seller_central_flows.json: {msg_fl}")
            else:
                urls_map = flows_obj.get("urls") or {}
                bad_paths = []
                for uk, uv in urls_map.items():
                    ps = str(uv or "").strip()
                    low_p = ps.lower()
                    if (
                        not ps.startswith("/")
                        or ps.startswith("//")
                        or "\\" in ps
                        or "@" in ps
                        or ".." in low_p
                        or "%2e" in low_p
                        or low_p.startswith(("/sellercoupons", "/fba/fulfillmentinventory/removal"))
                    ):
                        bad_paths.append(f"{uk}={ps}")
                if bad_paths or not urls_map or not isinstance(flows_obj.get("flows"), dict) or not flows_obj["flows"]:
                    violations.append(f"feeds/seller_central_flows.json: Invalid or retired path(s): {bad_paths[:5]}")
                else:
                    print(
                        f"[PUBLIC-CI] feeds/seller_central_flows.json: {msg_fl} · "
                        f"{len(flows_obj['flows'])} verified flows (verified_at={flows_obj.get('verified_at')})."
                    )
        except Exception as exc:
            violations.append(f"feeds/seller_central_flows.json: Could not parse/verify ({exc})")

    if not args.skip_releases:
        try:
            rel_issues = verify_github_releases(
                args.repo,
                forbidden_hashes,
                verify_binary_sig=(not args.skip_binary_sig),
            )
            violations.extend(rel_issues)
        except urllib.error.URLError as exc:
            violations.append(f"Network error verifying GitHub releases for {args.repo}: {exc}")

    if violations:
        print(f"[PUBLIC-CI] FAILED with {len(violations)} violation(s):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1

    print("[PUBLIC-CI] ALL CHECKS PASSED — 0 PII/secret leaks, valid documentation links, and verified Ed25519 signed release.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

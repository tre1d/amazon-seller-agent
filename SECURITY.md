# Security Policy

## Supported Versions

Security fixes are shipped via cryptographically signed (Ed25519) releases to the latest `2.x` series of **Amazon Seller Agent**:

| Version | Supported |
|---|---|
| Latest (`2.x`) | Yes |
| Earlier versions | Please update via **Settings → Updates** |

---

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities, credential-handling flaws, authentication bypasses, or privacy concerns.

**GitHub Private Vulnerability Reporting is enabled on this repository:**
- Go to **Security → Advisories → [Report a vulnerability](https://github.com/tre1d/amazon-seller-agent/security/advisories/new)**.

Please include:
- Installed version and OS (`Settings → Updates`, Windows 10/11 or macOS)
- Affected surface (Desktop shell, Local HTTP API, Local MCP Server, SQLite sandbox, Seller Inbox Quarantine, Credential Vault, or Updater)
- Clear reproduction steps and sanitized logs (**never** include real API keys, LWA refresh tokens, IMAP/OAuth tokens, Seller IDs, ASINs, SKUs, or store financials)

---

## Cryptographic Verification Keys

Amazon Seller Agent uses **two isolated Ed25519 keypairs** so automated daily feed publishing can never sign desktop installers:

1. **Tauri v2 Desktop Updater Key (minisign Ed25519 — Key ID `A664F0F430167A29`):**
   ```text
   dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEE2NjRGMEY0MzAxNjdBMjkKUldRcGVoWXc5UEJrcHVZWGpITjlWS0pkYlllRlBSdVpEZ09Nek9qY3pHOE11Q05MaHJkblJpKzAK
   ```
2. **Signed Amazon News Feed Key (`feeds/seller_fyi.json`, raw 32-byte RFC 8032 Ed25519):**
   ```text
   PjpFIQmXKcx7CAkjHXhed5CV7YsJ3n20z2IFZ10vBBY=
   ```

> **Note on OS Code Signing vs. Updater Signing:** Every in-app update and manual installer verification inside **Settings → Updates** checks the Tauri Ed25519 signature before installation. Initial browser downloads are not yet signed with a paid Windows Authenticode EV or Apple Developer ID certificate, so Windows SmartScreen or macOS Gatekeeper may show a first-run warning. See [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md) for verification instructions and full security architecture details.

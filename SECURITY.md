# Security Policy

## Supported Versions

Security fixes are shipped via signed Ed25519 updates to the latest release series of **Amazon Seller Agent**:

| Version | Supported |
|---|---|
| Latest (`2.x`) | Yes |
| Earlier versions | Please update via **Settings → Updates & Startup** |

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities, credential handling flaws, or privacy concerns.

Instead, use **GitHub Private Vulnerability Reporting** under the **Security → Advisories → Report a vulnerability** tab of this repository so we can triage, fix, and ship a signed release before public disclosure.

Please include:
- Installed app version (`Settings → Updates & Startup`)
- Steps to reproduce or affected surface (Desktop UI, Local HTTP API, Local MCP Server, SQLite sandbox, or Updater)
- Any sanitized logs (never include real API keys, tokens, Seller IDs, or private store data)

## Cryptographic Release Verification

All official installers are signed with Tauri v2 Ed25519 (`minisign` public key ID `A664F0F430167A29`). See [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md) for the full public key and verification architecture.

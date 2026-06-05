# Security Policy

CRXRAY is a security tool, and we hold it to the standard we'd expect of one.

## Scope & threat model

CRXRAY is **local, offline, and read-only by design**:

- It never modifies a browser profile, extension, or preference file.
- It makes **no network connections**. Nothing is uploaded, telemetered, or phoned home.
- It parses untrusted on-disk input (extension manifests, browser preference files,
  `extensions.json`). Parsing of attacker-controlled files is the primary attack
  surface — a malicious extension could craft its manifest to target the scanner.

Reports we especially want to hear about:

- Crafted manifest / `Preferences` / `extensions.json` content that crashes CRXRAY,
  causes resource exhaustion, or escapes into code execution
- HTML/script injection into the exported HTML report via attacker-controlled
  extension names, descriptions, or URLs
- Path traversal during profile discovery or `.crxray` file load
- Any detection-evasion technique that lets a sideloaded or unsigned extension
  systematically avoid being flagged

## Reporting a vulnerability

Please **do not open a public issue** for security vulnerabilities.

- Use GitHub's **[private vulnerability reporting](../../security/advisories/new)**
  on this repository, or
- Email the maintainer (contact in the repository profile) with subject line
  `CRXRAY SECURITY`.

Include reproduction steps and, where relevant, the crafted fixture file. You can
expect an acknowledgment within **72 hours** and a fix or mitigation plan within
**14 days** for confirmed issues. We'll credit reporters in the release notes
unless you prefer otherwise.

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.x     | ✅        |

## What CRXRAY is not

CRXRAY performs **static, permission- and metadata-based triage**. It does not
execute or dynamically analyze extension code, and a low score is not a guarantee
of safety. Treat results as a prioritized starting point for review, not a verdict.

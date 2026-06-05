# Changelog

All notable changes to CRXRAY are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [SemVer](https://semver.org/).

## [1.0.0] — 2026-06-05

Initial open-source release.

### Added
- Cross-OS profile discovery for Chrome, Edge, Brave, Chromium, Vivaldi, Opera, and Firefox (Windows / macOS / Linux)
- Chromium parser: `manifest.json` with `__MSG__` locale resolution, merged with profile `Preferences` for install time, enabled state, and web-store provenance
- Firefox parser: `extensions.json` including signing state
- Plain-English permission catalog with Critical → Info severity ratings
- Risk analysis engine: over-permissioning, sideloaded, unsigned, MV2, recent-update, and broad-host-access findings with remediation guidance
- Per-extension risk score (0–100) and overall browser-hygiene grade (A–F)
- `.crxray` scan save/load and standalone HTML report export
- CustomTkinter desktop GUI: scan, dashboard, extension detail, report export, built-in help
- Bundled demo profiles (`Load demo`) — also serve as the headless test fixture
- Pytest suite and CI across Linux/macOS/Windows, Python 3.10 & 3.12

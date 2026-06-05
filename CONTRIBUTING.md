# Contributing to CRXRAY

Thanks for your interest in improving CRXRAY. Contributions of all sizes are
welcome — new detections, browser support, parser hardening, docs, and bug reports.

## Ground rules

CRXRAY has three invariants. PRs that break them won't be merged:

1. **Read-only.** CRXRAY never writes to, repairs, or modifies a browser profile.
2. **Offline.** The core package makes no network calls — no store lookups, no
   update checks, no telemetry.
3. **Stdlib core.** Everything under `crxray/` is pure Python standard library.
   The only third-party dependency (`customtkinter`) lives in `gui/`.

## Dev setup

```bash
git clone https://github.com/neatlabs-ai/crxray.git
cd crxray
pip install -r requirements.txt   # GUI dependency
pip install pytest ruff           # dev tools
```

Run the app against the bundled demo profiles (no real browser data needed):
launch `python main.py` and click **Load demo**.

## Where things live

```
crxray/
  models.py       # Severity, Finding, Extension, ScanResult, grading
  permissions.py  # permission → severity + plain-English catalog
  discover.py     # cross-OS profile discovery
  chromium.py     # Chromium-family parser (manifest + _locales + Preferences)
  firefox.py      # Firefox parser (extensions.json)
  analyze.py      # risk checks → findings + remediation
  scanner.py      # orchestration; .crxray save/load
  report.py       # standalone HTML report
  demo.py         # realistic sample profiles — also the test fixture
gui/              # CustomTkinter app
tests/            # pytest suite (core only, runs headless)
```

**Adding a permission?** Extend the catalog in `permissions.py` with a severity
and a plain-English explanation a non-technical user can act on.

**Adding a detection?** Add the check in `analyze.py`, return a `Finding` with a
concrete `remediation`, and extend `demo.py` so the fixture exercises it.

**Adding a browser?** Chromium forks usually only need a discovery path in
`discover.py`. New engines need their own parser module.

## Before you open a PR

```bash
ruff check crxray/ tests/ main.py
pytest tests/ -v
```

Both are enforced by CI on Linux, macOS, and Windows (Python 3.10 and 3.12).
New behavior needs a test, and tests must run headless — exercise the core
package via `demo.py`, never the GUI and never the contributor's real profiles.

Keep PRs focused (one feature or fix per PR) and describe the *user-visible*
effect in the description: what gets flagged now that wasn't, or what parses
now that didn't.

## Reporting bugs

Use the issue templates. For parser bugs, attach a **sanitized** copy of the
offending manifest or preferences fragment — strip anything identifying first.
For security issues, see [SECURITY.md](SECURITY.md) — don't open a public issue.

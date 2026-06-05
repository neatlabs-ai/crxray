# CRXRAY — Quick Start

**Browser Extension Auditor.** See what every extension on your machine can actually do, and which ones to worry about — all local and offline.

---

## 1. Install

Needs **Python 3.10+** and one dependency.

```bash
cd crxray            # the folder containing main.py, crxray/ and gui/
pip install -r requirements.txt
```

**Linux** may also need Tk: `sudo apt install python3-tk`. macOS/Windows python.org builds include it.

---

## 2. Run

```bash
python main.py
```

> ⚠️ **Run from the project folder.** `main.py` imports the `crxray/` and `gui/` folders next to it. If you get `ModuleNotFoundError: No module named 'gui'`, `cd` into the folder containing `main.py` and run there.

---

## 3. Use it

- **🧪 Load demo** — see a realistic sample audit immediately (no data of your own needed): a clean theme, a powerful ad blocker, an over-permissioned coupon extension, a **sideloaded** dev tool, and an **unsigned** Firefox VPN.
- **⌖ Scan my browsers** — audits the extensions installed in your real Chrome, Edge, Brave, Chromium, Vivaldi, Opera and Firefox profiles.
- Click any extension to see, in plain English, **what it can do** and the **findings** (with how to fix each).
- **⤓ Export HTML report** — a clean file for an audit, ticket, or compliance record.

The grade (A–F) summarizes your overall browser hygiene; each extension also gets a 0–100 risk score.

---

## How to read the results

**In-app:** click **❓ Help** (or press **F1**) any time for this guide inside the app.

**The grade (A–F)** is your overall browser hygiene — and it reflects the *riskiest* things present, not an average. One dangerous extension matters more than ten clean ones. A = nothing risky · B = some medium-risk, review when convenient · C = a high-risk extension, review soon · D = critical risk present, review now · F = multiple criticals, act today.

**Severities:** *Critical* = capability that amounts to control of your browsing or machine (debugger, proxy) or strong hijack signals — investigate immediately. *High* = broad access to sensitive data (all sites, cookies, traffic, history) or arrived outside the store/unsigned — justify or remove. *Medium* = notable hygiene issue (MV2, non-store updates, all-site scripts). *Low/Info* = common permissions and context.

**The key idea:** a high score means **"look closer," not "malware."** Powerful isn't the same as malicious — an ad blocker legitimately needs all-site access. The question is always whether the power matches the job.

**A simple triage workflow:** start at the top (riskiest first) → ask *do I recognize this / did I install it on purpose?* → ask *does its power match its job?* (a calculator doesn't need every website) → if no to either, remove it via your browser's Manage Extensions page, or restrict it (Chromium: extension details → Site access → "On click") → re-scan, and export the report if you need a record.

## What the flags mean

- **sideloaded** — installed outside the official web store; store-based scanners can't vet it (a common path for hijacked extensions).
- **unsigned** — a Firefox add-on not signed by Mozilla.
- **MV2** — uses the deprecated Manifest V2, whose permission model is more permissive.
- **Critical / High** findings — broad "read & change all sites" access, dangerous permissions (debugger, proxy, native messaging), ability to manage your other extensions, etc.

---

## Notes

CRXRAY is **100% local, offline and read-only** — no account, no upload, and it never modifies a browser profile. It reports what an extension is *allowed* to do; a high score means "look at this," not "this is malware." Adding a permission to the catalog or a new check is a few lines — PRs welcome.

*An open-source NEATLABS tool · MIT License.*

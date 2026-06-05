"""
CRXRAY — risk analysis.

Turns a parsed Extension into Findings. Checks:
  EXT001  Reads/changes data on all sites (broad host access)   Critical
  EXT002  Sideloaded — not from the official store              High
  EXT003  Unsigned add-on (Firefox)                             High
  EXT004  Dangerous permissions                                 High/Critical
  EXT005  Manifest V2 (deprecated permission model)             Medium
  EXT006  Recently installed/updated                            Info
  EXT007  Content scripts on all sites at page load             High
  EXT008  Self-updates from a non-store URL                     Medium
  EXT009  Can manage your other extensions                      High
"""
from __future__ import annotations

import time

from . import permissions as P
from .models import Extension, Finding, Severity

_RECENT_DAYS = 14


def _F(cid, title, sev, detail="", fix=""):
    return Finding(cid, title, sev, detail, fix)


def analyze(ext: Extension) -> list[Finding]:
    out: list[Finding] = []
    all_hosts = ext.host_permissions
    all_perms = ext.permissions + ext.optional_permissions

    # EXT001 broad host access
    broad = [h for h in all_hosts if P.is_broad_host(h)]
    if broad:
        out.append(_F("EXT001", "Can read and change data on all websites", Severity.HIGH,
                      f"requests broad host access: {', '.join(sorted(set(broad))[:4])}",
                      "Only keep this if the extension genuinely needs every site (e.g. an ad "
                      "blocker). Otherwise remove it or restrict site access in your browser."))

    # EXT002 sideloaded
    if ext.sideloaded:
        out.append(_F("EXT002", "Installed from outside the official store", Severity.HIGH,
                      "this extension did not come from the web store, so store-based scanners "
                      "can't vet it — a common path for hijacked or malicious extensions",
                      "Confirm you installed this deliberately from a source you trust; if not, remove it."))

    # EXT003 unsigned (firefox)
    if ext.unsigned:
        out.append(_F("EXT003", "Unsigned add-on", Severity.HIGH,
                      "this add-on is not signed by Mozilla",
                      "Unsigned add-ons bypass review. Remove it unless you built/trust it."))

    # EXT004 dangerous permissions
    risky = P.high_risk(all_perms + all_hosts)
    # de-dupe by permission name, drop broad-host (covered by EXT001)
    risky = [(p, s, t) for (p, s, t) in risky if not P.is_broad_host(p)]
    if risky:
        sev = max((s for _, s, _ in risky), key=lambda x: x.rank)
        names = ", ".join(p for p, _, _ in risky[:6])
        out.append(_F("EXT004", "Holds high-risk permissions", sev,
                      f"can: {names}",
                      "Check each capability is justified by what the extension does."))

    # EXT009 management
    if "management" in all_perms:
        out.append(_F("EXT009", "Can manage your other extensions", Severity.HIGH,
                      "the 'management' permission lets it enable, disable or remove your other extensions",
                      "Rarely needed. Treat as suspicious unless it's an extension manager you trust."))

    # EXT007 content scripts on all sites at document_start
    broad_cs = [m for m in ext.content_script_matches if P.is_broad_host(m)]
    if broad_cs and ext.content_script_run_at == "document_start":
        out.append(_F("EXT007", "Injects scripts into every page as it loads", Severity.HIGH,
                      "runs content scripts on all sites at document_start (before page code runs)",
                      "This is powerful and a common abuse vector; confirm it's expected."))
    elif broad_cs:
        out.append(_F("EXT007", "Injects scripts into every page", Severity.MEDIUM,
                      "content scripts match all sites",
                      "Confirm the extension needs to run on every site."))

    # EXT005 manifest v2
    if ext.manifest_version == 2:
        out.append(_F("EXT005", "Uses the deprecated Manifest V2", Severity.MEDIUM,
                      "Manifest V2's permission model is more permissive and is being phased out",
                      "Prefer a Manifest V3 alternative; put V2 extensions on your review list."))

    # EXT008 self-update from non-store url
    if ext.update_url and "google.com" not in ext.update_url and "mozilla.org" not in ext.update_url:
        out.append(_F("EXT008", "Self-updates from a non-store URL", Severity.MEDIUM,
                      f"updates come from {ext.update_url}",
                      "Updates bypassing the store can silently change behavior; verify the source."))

    # EXT006 recently installed/updated
    newest = max([t for t in (ext.install_time, ext.update_time) if t], default=None)
    if newest and (time.time() - newest) < _RECENT_DAYS * 86400:
        days = max(0, int((time.time() - newest) / 86400))
        out.append(_F("EXT006", "Recently installed or updated", Severity.INFO,
                      f"changed ~{days} day(s) ago — hijacked extensions often arrive via a silent update",
                      "If you didn't update it yourself, review what changed."))

    return sorted(out, key=lambda f: f.severity.rank, reverse=True)

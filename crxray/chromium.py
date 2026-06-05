"""
CRXRAY — Chromium-family extension parser.

Reads the extensions actually installed in a Chromium profile: each extension's
manifest.json (resolving __MSG__ names via _locales), merged with metadata from
the profile's Preferences / Secure Preferences (install time, enabled state,
whether it came from the web store, i.e. sideload detection).
"""
from __future__ import annotations

import json
from pathlib import Path

from .models import BrowserProfile, Extension
from .permissions import is_broad_host

_WEBKIT_DIFF = 11644473600  # seconds 1601 -> 1970


def _read_json(path: str | Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return {}


def _resolve_name(name: str, ext_root: Path, default_locale: str) -> str:
    if not (name.startswith("__MSG_") and name.endswith("__")):
        return name
    key = name[6:-2]
    locales = [default_locale] if default_locale else []
    locales += ["en", "en_US"]
    for loc in locales:
        msgs = _read_json(ext_root / "_locales" / loc / "messages.json")
        if key in msgs and isinstance(msgs[key], dict):
            return msgs[key].get("message", name)
        # case-insensitive
        for k, v in msgs.items():
            if k.lower() == key.lower() and isinstance(v, dict):
                return v.get("message", name)
    return name


def _split_perms(perms: list) -> tuple[list[str], list[str]]:
    """Separate API permissions from host match patterns (MV2 mixes them)."""
    api, hosts = [], []
    for p in perms or []:
        if not isinstance(p, str):
            continue
        if "://" in p or is_broad_host(p) or p.startswith("*.") or p.endswith("/*"):
            hosts.append(p)
        else:
            api.append(p)
    return api, hosts


def _webkit_to_unix(val) -> float | None:
    try:
        n = int(val)
    except (TypeError, ValueError):
        return None
    if n <= 0:
        return None
    # Chrome stores microseconds since 1601
    return n / 1_000_000 - _WEBKIT_DIFF


def read_prefs(profile: BrowserProfile) -> dict:
    """Merge extensions.settings from Preferences and Secure Preferences."""
    settings = {}
    for p in (profile.prefs_path, profile.secure_prefs_path):
        if not p:
            continue
        data = _read_json(p)
        ext = (data.get("extensions") or {}).get("settings") or {}
        if isinstance(ext, dict):
            settings.update(ext)
    return settings


def parse_profile(profile: BrowserProfile) -> list[Extension]:
    out: list[Extension] = []
    ext_dir = Path(profile.ext_dir)
    if not ext_dir.exists():
        return out
    prefs = read_prefs(profile)
    for id_dir in sorted(ext_dir.iterdir()):
        if not id_dir.is_dir() or id_dir.name in ("Temp", "temp"):
            continue
        ext_id = id_dir.name
        # pick the newest version subdirectory that has a manifest
        version_dirs = [d for d in id_dir.iterdir() if d.is_dir() and (d / "manifest.json").exists()]
        if not version_dirs:
            continue
        vdir = sorted(version_dirs, key=lambda d: d.name)[-1]
        man = _read_json(vdir / "manifest.json")
        if not man:
            continue
        meta = prefs.get(ext_id, {})
        ext = _build(ext_id, man, vdir, profile, meta)
        out.append(ext)
    return out


def _build(ext_id, man, vdir, profile, meta) -> Extension:
    default_locale = man.get("default_locale", "")
    name = _resolve_name(str(man.get("name", ext_id)), vdir, default_locale)
    api_perms, host_from_perms = _split_perms(man.get("permissions", []))
    host_perms = [h for h in man.get("host_permissions", []) if isinstance(h, str)] + host_from_perms
    opt_api, opt_hosts = _split_perms(man.get("optional_permissions", []))
    host_perms += opt_hosts

    cs_matches, run_at = [], ""
    for cs in man.get("content_scripts", []) or []:
        if isinstance(cs, dict):
            cs_matches += [m for m in cs.get("matches", []) if isinstance(m, str)]
            run_at = run_at or cs.get("run_at", "")

    # metadata from Preferences
    from_webstore = meta.get("from_webstore")
    location = meta.get("location")
    state = meta.get("state")
    enabled = (state == 1) if state is not None else True
    install_time = _webkit_to_unix(meta.get("install_time") or meta.get("first_install_time"))
    update_time = _webkit_to_unix(meta.get("last_update_time"))
    update_url = man.get("update_url", "")

    # sideload heuristic: explicit from_webstore wins, else location / update_url
    if from_webstore is False:
        sideloaded = True
    elif from_webstore is True:
        sideloaded = False
    else:
        sideloaded = (location not in (None, 1)) or (
            bool(update_url) and "google.com" not in update_url)

    return Extension(
        ext_id=ext_id, name=name, version=str(man.get("version", "")),
        description=str(man.get("description", ""))[:300],
        browser=profile.browser, family="chromium", profile=profile.profile,
        manifest_version=int(man.get("manifest_version", 2) or 2),
        permissions=api_perms, optional_permissions=opt_api, host_permissions=host_perms,
        content_script_matches=cs_matches, content_script_run_at=run_at,
        enabled=enabled, from_webstore=from_webstore, sideloaded=sideloaded,
        update_url=update_url, install_time=install_time, update_time=update_time,
        path=str(vdir),
    )

"""
CRXRAY — Firefox extension parser.

Reads add-ons from a Firefox profile's extensions.json, including the signing
state (unsigned add-ons are a real risk) and requested permissions/origins.
"""
from __future__ import annotations

import json
from pathlib import Path

from .models import BrowserProfile, Extension

# Firefox AddonManager signedState: -1 unknown, 0 missing/unsigned, 1 preliminary,
# 2 signed, 3 system, 4 privileged
_SIGNED_OK = {2, 3, 4}


def parse_profile(profile: BrowserProfile) -> list[Extension]:
    out: list[Extension] = []
    path = Path(profile.ff_extensions_json)
    if not path.exists():
        return out
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return out
    for addon in data.get("addons", []):
        if not isinstance(addon, dict):
            continue
        if addon.get("type") not in (None, "extension", "webextension"):
            continue
        loc = addon.get("defaultLocale") or {}
        up = addon.get("userPermissions") or {}
        signed = addon.get("signedState", -1)
        active = bool(addon.get("active", True))
        user_disabled = bool(addon.get("userDisabled", False))
        out.append(Extension(
            ext_id=str(addon.get("id", "")),
            name=str(loc.get("name", addon.get("id", ""))),
            version=str(addon.get("version", "")),
            description=str(loc.get("description", "") or "")[:300],
            browser=profile.browser, family="firefox", profile=profile.profile,
            manifest_version=int(addon.get("manifestVersion", 2) or 2),
            permissions=[p for p in up.get("permissions", []) if isinstance(p, str)],
            host_permissions=[o for o in up.get("origins", []) if isinstance(o, str)],
            enabled=active and not user_disabled,
            from_webstore=not bool(addon.get("foreignInstall", False)),
            sideloaded=bool(addon.get("foreignInstall", False)),
            unsigned=signed not in _SIGNED_OK,
            update_url=str(addon.get("updateURL", "") or ""),
            install_time=_ms(addon.get("installDate")),
            update_time=_ms(addon.get("updateDate")),
            path=str(addon.get("path", "")),
        ))
    return out


def _ms(val) -> float | None:
    try:
        n = int(val)
        return n / 1000 if n > 0 else None
    except (TypeError, ValueError):
        return None

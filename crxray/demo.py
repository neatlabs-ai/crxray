"""
CRXRAY — demo fixture.

Writes a realistic, harmless set of Chrome and Firefox profiles to a temp folder
— following the real on-disk layout (manifest.json, _locales, Preferences,
extensions.json) — so CRXRAY can be evaluated before scanning your real browsers,
and so the parsers are exercised against true-to-life structures.

Everything here is invented. The "extensions" are fictional.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .models import BrowserProfile

_WEBKIT_DIFF = 11644473600


def _webkit(unix: float) -> str:
    return str(int((unix + _WEBKIT_DIFF) * 1_000_000))


def _chrome_ext(ext_root: Path, ext_id: str, version: str, manifest: dict) -> None:
    vdir = ext_root / ext_id / version
    vdir.mkdir(parents=True, exist_ok=True)
    (vdir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def build_demo(root: str | None = None) -> str:
    base = Path(root) if root else Path.home() / ".crxray_demo"
    if base.exists():
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    now = time.time()

    # ---- Chrome profile ----
    chrome = base / "chrome" / "Default"
    ext_root = chrome / "Extensions"
    chrome.mkdir(parents=True, exist_ok=True)

    chrome_exts = {
        # 1. legit-but-broad ad blocker
        "aaaadblockerpkkdmojfegbadddiimkbm": ("4.2.0", {
            "name": "Shield Ad Blocker", "version": "4.2.0", "manifest_version": 3,
            "description": "Blocks ads and trackers.",
            "host_permissions": ["<all_urls>"],
            "permissions": ["storage", "scripting", "declarativeNetRequest"]}),
        # 2. over-permissioned, sketchy, recently updated, MV2
        "bbbcouponhelperdeadbeefcafebabe01": ("1.9.3", {
            "name": "Coupon & Deal Helper", "version": "1.9.3", "manifest_version": 2,
            "description": "Finds coupon codes while you shop.",
            "permissions": ["tabs", "cookies", "webRequest", "webRequestBlocking", "history",
                            "management", "<all_urls>"],
            "content_scripts": [{"matches": ["<all_urls>"], "run_at": "document_start", "js": ["cs.js"]}]}),
        # 3. sideloaded dev tool with debugger + native messaging
        "cccdevtoolshelperloaderunpacked0x": ("0.7.1", {
            "name": "DevTools Helper", "version": "0.7.1", "manifest_version": 3,
            "description": "Developer utilities.",
            "host_permissions": ["<all_urls>"],
            "permissions": ["debugger", "nativeMessaging", "tabs"],
            "update_url": "https://updates.devhelper.example/upd.xml"}),
        # 4. clean simple theme
        "dddarkthememinimalcleanextension1": ("2.0.0", {
            "name": "Minimal Dark Theme", "version": "2.0.0", "manifest_version": 3,
            "description": "A simple dark theme.", "permissions": ["storage"]}),
    }
    for eid, (ver, man) in chrome_exts.items():
        _chrome_ext(ext_root, eid, ver, man)

    settings = {
        "aaaadblockerpkkdmojfegbadddiimkbm": {"from_webstore": True, "location": 1, "state": 1,
            "install_time": _webkit(now - 200 * 86400), "last_update_time": _webkit(now - 30 * 86400)},
        "bbbcouponhelperdeadbeefcafebabe01": {"from_webstore": True, "location": 1, "state": 1,
            "install_time": _webkit(now - 90 * 86400), "last_update_time": _webkit(now - 3 * 86400)},
        "cccdevtoolshelperloaderunpacked0x": {"from_webstore": False, "location": 4, "state": 1,
            "install_time": _webkit(now - 10 * 86400), "last_update_time": _webkit(now - 10 * 86400)},
        "dddarkthememinimalcleanextension1": {"from_webstore": True, "location": 1, "state": 1,
            "install_time": _webkit(now - 400 * 86400), "last_update_time": _webkit(now - 400 * 86400)},
    }
    (chrome / "Preferences").write_text(
        json.dumps({"extensions": {"settings": settings}}), encoding="utf-8")

    # ---- Firefox profile ----
    ff = base / "firefox" / "Profiles" / "a1b2c3d4.default-release"
    ff.mkdir(parents=True, exist_ok=True)
    addons = [
        {"id": "privacy-guard@example", "version": "3.1.0", "type": "extension", "active": True,
         "userDisabled": False, "signedState": 2, "foreignInstall": False,
         "installDate": int((now - 150 * 86400) * 1000), "updateDate": int((now - 20 * 86400) * 1000),
         "defaultLocale": {"name": "Privacy Guard", "description": "Blocks trackers."},
         "userPermissions": {"origins": ["<all_urls>"], "permissions": ["webRequest", "storage"]}},
        {"id": "free-vpn-unsigned@xyz", "version": "1.0.2", "type": "extension", "active": True,
         "userDisabled": False, "signedState": 0, "foreignInstall": True,
         "installDate": int((now - 5 * 86400) * 1000), "updateDate": int((now - 5 * 86400) * 1000),
         "defaultLocale": {"name": "Free VPN Unlimited", "description": "Free unlimited VPN."},
         "userPermissions": {"origins": ["<all_urls>"], "permissions": ["proxy", "webRequest", "cookies", "tabs"]}},
    ]
    (ff / "extensions.json").write_text(json.dumps({"addons": addons}), encoding="utf-8")

    return str(base)


def demo_profiles(root: str | None = None) -> list[BrowserProfile]:
    base = Path(build_demo(root))
    chrome = base / "chrome" / "Default"
    ff = base / "firefox" / "Profiles" / "a1b2c3d4.default-release"
    return [
        BrowserProfile(browser="Google Chrome", family="chromium", profile="Default",
                       path=str(chrome), ext_dir=str(chrome / "Extensions"),
                       prefs_path=str(chrome / "Preferences"),
                       secure_prefs_path=str(chrome / "Secure Preferences")),
        BrowserProfile(browser="Firefox", family="firefox", profile="default-release",
                       path=str(ff), ff_extensions_json=str(ff / "extensions.json")),
    ]

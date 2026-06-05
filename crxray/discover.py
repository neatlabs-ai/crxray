"""
CRXRAY — browser profile discovery.

Locates installed browser profiles for the common Chromium-family browsers
(Chrome, Edge, Brave, Chromium, Vivaldi, Opera) and Firefox, across Windows,
macOS and Linux. Read-only.
"""
from __future__ import annotations

import os
import platform as _platform
from pathlib import Path

from .models import BrowserProfile


def current_platform() -> str:
    s = _platform.system().lower()
    return "windows" if s.startswith("win") else "macos" if s == "darwin" else "linux"


def _chromium_roots(plat: str, home: Path) -> list[tuple[str, Path]]:
    """(display name, User Data root) for each Chromium-family browser."""
    if plat == "macos":
        base = home / "Library" / "Application Support"
        cand = {"Google Chrome": base / "Google/Chrome", "Microsoft Edge": base / "Microsoft Edge",
                "Brave": base / "BraveSoftware/Brave-Browser", "Chromium": base / "Chromium",
                "Vivaldi": base / "Vivaldi", "Opera": base / "com.operasoftware.Opera"}
    elif plat == "windows":
        local = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
        roaming = Path(os.environ.get("APPDATA", home / "AppData/Roaming"))
        cand = {"Google Chrome": local / "Google/Chrome/User Data",
                "Microsoft Edge": local / "Microsoft/Edge/User Data",
                "Brave": local / "BraveSoftware/Brave-Browser/User Data",
                "Chromium": local / "Chromium/User Data", "Vivaldi": local / "Vivaldi/User Data",
                "Opera": roaming / "Opera Software/Opera Stable"}
    else:
        base = home / ".config"
        cand = {"Google Chrome": base / "google-chrome", "Microsoft Edge": base / "microsoft-edge",
                "Brave": base / "BraveSoftware/Brave-Browser", "Chromium": base / "chromium",
                "Vivaldi": base / "vivaldi", "Opera": base / "opera"}
    return [(name, root) for name, root in cand.items() if root.exists()]


def _profiles_in(user_data: Path) -> list[str]:
    """Profile subdirs (Default, Profile 1, …) that contain a Preferences file."""
    out = []
    for d in sorted(user_data.iterdir()) if user_data.exists() else []:
        if d.is_dir() and (d / "Preferences").exists() and (d / "Extensions").exists():
            out.append(d.name)
    # some installs keep Extensions without Preferences yet
    if not out:
        for d in sorted(user_data.iterdir()) if user_data.exists() else []:
            if d.is_dir() and (d / "Extensions").exists():
                out.append(d.name)
    return out


def discover_chromium(plat: str, home: Path) -> list[BrowserProfile]:
    profs: list[BrowserProfile] = []
    for browser, root in _chromium_roots(plat, home):
        for prof in _profiles_in(root):
            pdir = root / prof
            profs.append(BrowserProfile(
                browser=browser, family="chromium", profile=prof, path=str(pdir),
                ext_dir=str(pdir / "Extensions"), prefs_path=str(pdir / "Preferences"),
                secure_prefs_path=str(pdir / "Secure Preferences")))
    return profs


def discover_firefox(plat: str, home: Path) -> list[BrowserProfile]:
    if plat == "macos":
        root = home / "Library/Application Support/Firefox/Profiles"
    elif plat == "windows":
        root = Path(os.environ.get("APPDATA", home / "AppData/Roaming")) / "Mozilla/Firefox/Profiles"
    else:
        root = home / ".mozilla/firefox"
    profs: list[BrowserProfile] = []
    if not root.exists():
        return profs
    for d in sorted(root.iterdir()):
        ejson = d / "extensions.json"
        if d.is_dir() and ejson.exists():
            profs.append(BrowserProfile(browser="Firefox", family="firefox", profile=d.name,
                                        path=str(d), ff_extensions_json=str(ejson)))
    return profs


def discover(plat: str | None = None, home: str | None = None) -> list[BrowserProfile]:
    plat = plat or current_platform()
    h = Path(home).expanduser() if home else Path.home()
    return discover_chromium(plat, h) + discover_firefox(plat, h)

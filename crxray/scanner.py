"""CRXRAY — scan orchestration & persistence."""
from __future__ import annotations

import json
import platform as _platform
import socket
import uuid
from pathlib import Path

from . import analyze as _analyze
from . import chromium, firefox
from .discover import discover
from .models import BrowserProfile, Extension, ScanMeta, ScanResult


def _meta(name: str, target: str) -> ScanMeta:
    return ScanMeta(scan_id=uuid.uuid4().hex[:8].upper(), name=name, target=target,
                    host_os=f"{_platform.system()} {_platform.release()}",
                    hostname=socket.gethostname())


def scan_profiles(profiles: list[BrowserProfile]) -> tuple[list[Extension], list[str]]:
    exts: list[Extension] = []
    browsers: list[str] = []
    for prof in profiles:
        if prof.family == "firefox":
            found = firefox.parse_profile(prof)
        else:
            found = chromium.parse_profile(prof)
        if found and prof.browser not in browsers:
            browsers.append(prof.browser)
        for e in found:
            e.findings = _analyze.analyze(e)
            exts.append(e)
    exts.sort(key=lambda e: (e.risk_level().rank, e.risk_score()), reverse=True)
    return exts, browsers


def run_scan(plat: str | None = None, home: str | None = None,
             name: str = "Extension Audit") -> ScanResult:
    profiles = discover(plat=plat, home=home)
    exts, browsers = scan_profiles(profiles)
    target = home or str(Path.home())
    return ScanResult(meta=_meta(name, target), extensions=exts, browsers_scanned=browsers)


def scan_from_profiles(profiles: list[BrowserProfile], name: str = "Extension Audit",
                       target: str = "") -> ScanResult:
    exts, browsers = scan_profiles(profiles)
    return ScanResult(meta=_meta(name, target), extensions=exts, browsers_scanned=browsers)


def save_scan(result: ScanResult, path: str) -> None:
    p = Path(path)
    if p.suffix != ".crxray":
        p = p.with_suffix(".crxray")
    p.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")


def load_scan(path: str) -> ScanResult:
    return ScanResult.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

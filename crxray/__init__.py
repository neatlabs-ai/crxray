"""
CRXRAY — Browser Extension Auditor.

Scans the browser extensions actually installed on this machine (Chromium-family
browsers and Firefox), explains in plain English what each one can do, and flags
the dangerous, sideloaded, unsigned or recently-changed ones — with a risk score
and an overall browser-hygiene grade.

Unlike store-based scanners, CRXRAY reads your real profiles, so it can see
sideloaded and hijacked extensions that never appeared in a web store. Local,
offline, read-only. A NEATLABS tool.

Public API:
    from crxray import run_scan, scan_from_profiles, save_scan, load_scan
    from crxray import build_report, ScanResult, CRXRAY_VERSION
    from crxray import demo_profiles, build_demo, discover
"""
from .models import (
    BrowserProfile, CRXRAY_VERSION, Extension, Finding, ScanMeta, ScanResult, Severity,
)
from .scanner import run_scan, scan_from_profiles, scan_profiles, save_scan, load_scan
from .discover import discover, current_platform
from .analyze import analyze
from .report import build_report
from . import permissions
from .demo import demo_profiles, build_demo

__all__ = [
    "BrowserProfile", "CRXRAY_VERSION", "Extension", "Finding", "ScanMeta", "ScanResult",
    "Severity", "run_scan", "scan_from_profiles", "scan_profiles", "save_scan", "load_scan",
    "discover", "current_platform", "analyze", "build_report", "permissions",
    "demo_profiles", "build_demo",
]
__version__ = CRXRAY_VERSION

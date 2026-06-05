"""
CRXRAY — core data model.

CRXRAY audits the browser extensions actually installed on a machine (not a store
listing) across Chromium-family browsers and Firefox, scores their risk, and
flags the dangerous, sideloaded, unsigned, or recently-changed ones.

    Severity        - Critical / High / Medium / Low / Info
    Finding         - one issue on one extension (severity + plain-English + fix)
    Extension       - one installed extension, normalized across browsers
    BrowserProfile  - a discovered browser profile to scan
    ScanResult      - all extensions + an overall browser-hygiene grade

Plain dataclasses, JSON-serializable, standard library only.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any

CRXRAY_VERSION = "1.0.0"


class Severity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFO = "Info"

    @property
    def rank(self) -> int:
        return {"Info": 0, "Low": 1, "Medium": 2, "High": 3, "Critical": 4}[self.value]

    @property
    def weight(self) -> int:
        return {"Info": 0, "Low": 2, "Medium": 6, "High": 16, "Critical": 40}[self.value]


@dataclass
class Finding:
    check_id: str
    title: str
    severity: Severity
    detail: str = ""
    remediation: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["severity"] = self.severity.value
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Finding":
        return cls(d.get("check_id", ""), d.get("title", ""), Severity(d.get("severity", "Info")),
                   d.get("detail", ""), d.get("remediation", ""))


@dataclass
class Extension:
    ext_id: str
    name: str = ""
    version: str = ""
    description: str = ""
    browser: str = ""              # display, e.g. "Google Chrome"
    family: str = "chromium"       # chromium | firefox
    profile: str = ""              # profile name
    manifest_version: int = 0
    permissions: list[str] = field(default_factory=list)
    optional_permissions: list[str] = field(default_factory=list)
    host_permissions: list[str] = field(default_factory=list)
    content_script_matches: list[str] = field(default_factory=list)
    content_script_run_at: str = ""
    enabled: bool = True
    from_webstore: bool | None = None
    sideloaded: bool = False
    unsigned: bool = False         # Firefox: not signed
    update_url: str = ""
    install_time: float | None = None   # unix epoch seconds
    update_time: float | None = None
    path: str = ""
    findings: list[Finding] = field(default_factory=list)

    @property
    def store_url(self) -> str:
        if self.family == "firefox":
            return f"https://addons.mozilla.org/firefox/addon/{self.ext_id}/"
        return f"https://chromewebstore.google.com/detail/{self.ext_id}"

    def risk_score(self) -> int:
        """0–100, higher = riskier. Driven by findings, capped."""
        from collections import Counter
        c = Counter(f.severity for f in self.findings)
        score = sum(sev.weight * min(n, 2) + (sev.weight // 3) * max(0, n - 2) for sev, n in c.items())
        return min(100, score)

    def risk_level(self) -> Severity:
        return max((f.severity for f in self.findings), key=lambda s: s.rank) if self.findings else Severity.INFO

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["findings"] = [f.to_dict() for f in self.findings]
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Extension":
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d and k != "findings"}
        ext = cls(**known)
        ext.findings = [Finding.from_dict(f) for f in d.get("findings", [])]
        return ext


@dataclass
class BrowserProfile:
    browser: str
    family: str                    # chromium | firefox
    profile: str
    path: str = ""
    ext_dir: str = ""              # chromium Extensions dir
    prefs_path: str = ""           # chromium Preferences
    secure_prefs_path: str = ""    # chromium Secure Preferences
    ff_extensions_json: str = ""   # firefox extensions.json


@dataclass
class ScanMeta:
    scan_id: str
    name: str = "Extension Audit"
    host_os: str = ""
    hostname: str = ""
    target: str = ""
    created_at: float = field(default_factory=time.time)
    version: str = CRXRAY_VERSION

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})


@dataclass
class ScanResult:
    meta: ScanMeta
    extensions: list[Extension] = field(default_factory=list)
    browsers_scanned: list[str] = field(default_factory=list)

    def severity_counts(self) -> dict[str, int]:
        counts = {s.value: 0 for s in Severity}
        for e in self.extensions:
            counts[e.risk_level().value] += 1
        return counts

    def grade(self) -> str:
        c = self.severity_counts()
        if c["Critical"] >= 2:
            return "F"
        if c["Critical"] == 1:
            return "D"
        if c["High"] >= 3:
            return "D"
        if c["High"] >= 1:
            return "C"
        if c["Medium"] >= 1:
            return "B"
        return "A"

    def by_browser(self) -> dict[str, list[Extension]]:
        out: dict[str, list[Extension]] = {}
        for e in self.extensions:
            out.setdefault(e.browser, []).append(e)
        return out

    def to_dict(self):
        return {"meta": self.meta.to_dict(),
                "extensions": [e.to_dict() for e in self.extensions],
                "browsers_scanned": self.browsers_scanned}

    @classmethod
    def from_dict(cls, d):
        return cls(ScanMeta.from_dict(d["meta"]),
                   [Extension.from_dict(e) for e in d.get("extensions", [])],
                   d.get("browsers_scanned", []))

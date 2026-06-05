"""CRXRAY core test suite — runs entirely against the bundled demo fixture (no GUI)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crxray import (  # noqa: E402
    CRXRAY_VERSION,
    Severity,
    build_demo,
    build_report,
    demo_profiles,
    load_scan,
    save_scan,
    scan_from_profiles,
)


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    root = tmp_path_factory.mktemp("demo")
    profiles = demo_profiles(str(root))
    return scan_from_profiles(profiles, name="Test Scan", target=str(root))


def test_demo_builds_on_disk(tmp_path):
    base = Path(build_demo(str(tmp_path / "fixture")))
    assert (base / "chrome" / "Default" / "Preferences").exists()
    assert (base / "firefox" / "Profiles").exists()


def test_scan_finds_both_browser_families(result):
    assert "Google Chrome" in result.browsers_scanned
    assert "Firefox" in result.browsers_scanned
    assert len(result.extensions) == 6


def test_extensions_sorted_riskiest_first(result):
    scores = [(e.risk_level().rank, e.risk_score()) for e in result.extensions]
    assert scores == sorted(scores, reverse=True)


def test_risk_scores_bounded(result):
    for e in result.extensions:
        assert 0 <= e.risk_score() <= 100


def test_sideloaded_unsigned_flagged_critical(result):
    vpn = next(e for e in result.extensions if "VPN" in e.name)
    assert vpn.risk_level() is Severity.CRITICAL
    titles = " ".join(f.title.lower() for f in vpn.findings)
    assert "unsigned" in titles or "sideload" in titles or "high-risk" in titles


def test_benign_theme_scores_clean(result):
    theme = next(e for e in result.extensions if "Theme" in e.name)
    assert theme.risk_score() == 0


def test_hygiene_grade_reflects_critical_findings(result):
    assert result.grade() in {"D", "F"}


def test_save_load_roundtrip(result, tmp_path):
    out = tmp_path / "scan.crxray"
    save_scan(result, str(out))
    loaded = load_scan(str(out))
    assert loaded.meta.scan_id == result.meta.scan_id
    assert len(loaded.extensions) == len(result.extensions)
    a = result.extensions[0]
    b = loaded.extensions[0]
    assert (a.name, a.risk_score(), len(a.findings)) == (b.name, b.risk_score(), len(b.findings))


def test_save_appends_extension(result, tmp_path):
    out = tmp_path / "noext"
    save_scan(result, str(out))
    assert (tmp_path / "noext.crxray").exists()


def test_html_report_renders(result):
    import html as _html

    report = build_report(result)
    assert "<html" in report.lower()
    assert CRXRAY_VERSION in report
    for e in result.extensions:
        assert _html.escape(e.name) in report


def test_localized_chromium_name_resolved(result):
    # The demo fixture includes a __MSG__-localized extension name.
    names = [e.name for e in result.extensions]
    assert not any(n.startswith("__MSG_") for n in names)

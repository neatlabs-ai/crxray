"""CRXRAY — HTML report."""
from __future__ import annotations

import html
from datetime import datetime

from . import permissions as P
from .models import ScanResult, Severity, CRXRAY_VERSION

_ACCENT = "#0E8FB0"
_INK = "#15233b"
_MUTED = "#5b6577"
_SEV = {Severity.CRITICAL: "#c4123f", Severity.HIGH: "#e0671b", Severity.MEDIUM: "#b8860b",
        Severity.LOW: "#3a7bd5", Severity.INFO: "#5b6577"}
_GRADE = {"A": "#1f9d57", "B": "#5aa02c", "C": "#b8860b", "D": "#e0671b", "F": "#c4123f"}


def _esc(s) -> str:
    return html.escape(str(s), quote=True)


def _chip(sev: Severity) -> str:
    c = _SEV[sev]
    return (f'<span style="background:{c}14;color:{c};border:1px solid {c}55;border-radius:999px;'
            f'padding:1px 9px;font-size:11px;font-weight:600;white-space:nowrap">{sev.value}</span>')


def build_report(result: ScanResult) -> str:
    m = result.meta
    grade = result.grade()
    counts = result.severity_counts()
    gcolor = _GRADE[grade]
    exts = sorted(result.extensions, key=lambda e: (e.risk_level().rank, e.risk_score()), reverse=True)

    cards = "".join(
        f'<div class="card"><div class="n" style="color:{_SEV[s]}">{counts[s.value]}</div>'
        f'<div class="l">{s.value}</div></div>'
        for s in (Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO))

    blocks = []
    for e in exts:
        badges = []
        if e.sideloaded:
            badges.append('<span class="badge bad">sideloaded</span>')
        if e.unsigned:
            badges.append('<span class="badge bad">unsigned</span>')
        if e.manifest_version == 2:
            badges.append('<span class="badge warn">MV2</span>')
        if not e.enabled:
            badges.append('<span class="badge off">disabled</span>')
        badge_html = " ".join(badges)
        findings = "".join(
            f"<li>{_chip(f.severity)} <b>{_esc(f.title)}</b> "
            f"<span class='muted small'>({_esc(f.check_id)})</span><br>"
            f"<span class='small'>{_esc(f.detail)}</span><br>"
            f"<span class='small fix'>↳ {_esc(f.remediation)}</span></li>"
            for f in e.findings) or "<li class='muted'>No issues.</li>"
        # plain-English permissions
        perm_rows = ""
        seen = set()
        for p in e.host_permissions + e.permissions + e.optional_permissions:
            if p in seen:
                continue
            seen.add(p)
            sev, text = P.permission_info(p)
            perm_rows += (f"<tr><td>{_chip(sev)}</td><td class='mono small'>{_esc(p)}</td>"
                          f"<td class='small'>{_esc(text)}</td></tr>")
        perm_table = (f"<table class='perms'><tbody>{perm_rows}</tbody></table>"
                      if perm_rows else "<p class='muted small'>No special permissions.</p>")
        blocks.append(
            f"<div class='ext'><div class='exthead'>{_chip(e.risk_level())} <b>{_esc(e.name)}</b> "
            f"<span class='muted small'>v{_esc(e.version)} · {_esc(e.browser)}</span> {badge_html}</div>"
            f"<div class='tiny muted mono'>{_esc(e.ext_id)}</div>"
            f"<div class='small' style='margin:4px 0 8px'>{_esc(e.description)}</div>"
            f"<div class='lbl'>What it can do</div>{perm_table}"
            f"<div class='lbl'>Findings</div><ul>{findings}</ul></div>")
    exts_html = "".join(blocks) or "<p class='muted'>No extensions found.</p>"

    gen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>CRXRAY Report</title><style>
 *{{box-sizing:border-box}} body{{font:14px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Arial,sans-serif;color:{_INK};margin:0;background:#f4f6f8}}
 .page{{max-width:980px;margin:0 auto;background:#fff;padding:42px 52px 60px;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
 h1{{font-size:23px;margin:0;letter-spacing:.3px}} h2{{font-size:14px;text-transform:uppercase;letter-spacing:1.1px;color:{_MUTED};border-bottom:2px solid #edf0f3;padding-bottom:7px;margin:32px 0 14px}}
 .brand{{display:flex;align-items:center;gap:12px;border-bottom:3px solid {_ACCENT};padding-bottom:16px}}
 .logo{{width:26px;height:26px;background:{_ACCENT};border-radius:7px;flex:none}}
 .sub{{color:{_MUTED};font-size:12px;letter-spacing:.5px;margin-top:2px}}
 .gradewrap{{display:flex;align-items:center;gap:24px;margin-top:18px;background:#fafbfc;border:1px solid #eef1f4;border-radius:14px;padding:22px 26px}}
 .grade{{font-size:60px;font-weight:800;line-height:1;color:{gcolor};border:4px solid {gcolor};border-radius:16px;padding:6px 20px}}
 .cards{{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}}
 .card{{flex:1;min-width:90px;background:#fafbfc;border:1px solid #eef1f4;border-radius:12px;padding:14px 16px;text-align:center}}
 .card .n{{font-size:26px;font-weight:700}} .card .l{{font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:{_MUTED};margin-top:2px}}
 .mono{{font-family:ui-monospace,Menlo,Consolas,monospace}} .small{{font-size:12px}} .tiny{{font-size:11px}} .muted{{color:{_MUTED}}}
 .ext{{border:1px solid #eef1f4;border-radius:12px;padding:14px 18px;margin:10px 0}} .exthead{{font-size:15px}}
 .ext ul{{margin:6px 0 0;padding-left:0;list-style:none}} .ext li{{padding:7px 0;border-top:1px dashed #eef1f4}}
 .lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:{_MUTED};margin:12px 0 4px}}
 .fix{{color:{_ACCENT}}}
 .perms{{width:100%;border-collapse:collapse}} .perms td{{padding:4px 8px;border-bottom:1px solid #f3f5f7;vertical-align:top}}
 .badge{{font-size:10px;padding:1px 7px;border-radius:6px;font-weight:600}} .badge.bad{{background:#fde7ec;color:#c4123f}} .badge.warn{{background:#fdf3e0;color:#b8860b}} .badge.off{{background:#eef1f4;color:#5b6577}}
 .meta{{display:grid;grid-template-columns:repeat(2,1fr);gap:5px 28px;background:#fafbff;border:1px solid #eef1f4;border-radius:10px;padding:16px 20px;font-size:13px}}
 .meta b{{color:{_MUTED};text-transform:uppercase;font-size:11px;letter-spacing:.5px;min-width:110px;display:inline-block}}
 footer{{margin-top:36px;border-top:1px solid #edf0f3;padding-top:14px;color:{_MUTED};font-size:11px}}
</style></head><body><div class="page">
 <div class="brand"><div class="logo"></div><div><h1>CRXRAY</h1>
   <div class="sub">BROWSER EXTENSION AUDIT · {_esc(", ".join(result.browsers_scanned) or "no browsers")}</div></div></div>
 <div class="gradewrap"><div class="grade">{grade}</div>
   <div><b style="font-size:15px">{len(result.extensions)} extensions audited</b><br>
   <span class="small muted">{counts['Critical']} critical · {counts['High']} high-risk · across {len(result.browsers_scanned)} browser(s)</span></div></div>
 <h2>Scan details</h2>
 <div class="meta"><div><b>Scan ID</b>{_esc(m.scan_id)}</div><div><b>Generated</b>{_esc(gen)}</div>
   <div><b>Host OS</b>{_esc(m.host_os)}</div><div><b>Hostname</b>{_esc(m.hostname)}</div>
   <div><b>Browsers</b>{_esc(", ".join(result.browsers_scanned))}</div><div><b>CRXRAY</b>{_esc(CRXRAY_VERSION)}</div></div>
 <h2>Severity breakdown</h2><div class="cards">{cards}</div>
 <h2>Extensions (riskiest first)</h2>{exts_html}
 <footer>Generated by CRXRAY {_esc(CRXRAY_VERSION)} — Browser Extension Auditor · A NEATLABS tool ·
   Local, offline, read-only · Scans installed extensions, including sideloaded ones store scanners can't see.</footer>
</div></body></html>"""

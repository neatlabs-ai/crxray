"""
CRXRAY — in-app Help: quick start + how to interpret results.

Opened from the sidebar Help button or F1. Written for people who have never
read a security finding: what the grade means, what the severities and flags
mean, what each check is, and a simple triage workflow.
"""
from __future__ import annotations

import customtkinter as ctk

from crxray.models import Severity
from . import theme as T

_QUICK_START = [
    ("1", "Load demo", "See a realistic sample audit instantly — nothing of yours is touched."),
    ("2", "Scan my browsers", "Audits the extensions installed in your real profiles. Read-only — "
        "CRXRAY never changes anything."),
    ("3", "Click any extension", "The right pane shows what it can do, in plain English, plus the "
        "findings and how to fix each."),
    ("4", "Export HTML report", "A clean file for a ticket, an audit, or whoever manages your machines."),
]

_GRADES = [
    ("A", "No risky extensions found. You're in good shape."),
    ("B", "Some medium-risk items. Review when convenient."),
    ("C", "At least one high-risk extension. Review soon."),
    ("D", "A critical-risk extension (or several high). Review now."),
    ("F", "Multiple critical-risk extensions. Act today."),
]

_SEVERITIES = [
    (Severity.CRITICAL, "Capability that amounts to control of your browsing or machine (debugger, "
        "proxy), or strong hijack signals. Investigate immediately."),
    (Severity.HIGH, "Broad access to sensitive data (all sites, cookies, traffic, history) — or the "
        "extension arrived outside the store / unsigned. Justify it or remove it."),
    (Severity.MEDIUM, "A notable capability or hygiene issue (deprecated Manifest V2, non-store "
        "updates, all-site scripts)."),
    (Severity.LOW, "Limited, common permissions. Generally fine."),
    (Severity.INFO, "Context only — for example, a recent install or update."),
]

_FLAGS = [
    ("sideloaded", "Installed outside the official web store, so store-based scanners never vetted "
        "it. This is a common path for hijacked or bundled extensions — confirm you installed it "
        "deliberately, from a source you trust."),
    ("unsigned", "A Firefox add-on not signed by Mozilla. It bypassed review entirely; remove it "
        "unless you built it or trust the source completely."),
    ("MV2", "Uses the older Manifest V2, whose permission model is more permissive. Being phased "
        "out — prefer a Manifest V3 alternative."),
    ("disabled", "Installed but switched off. Still worth removing if you don't recognize it."),
]

_CHECKS = [
    ("EXT001", "Can read and change data on all websites",
     "Broad host access. Legitimate for ad blockers and password managers — for anything else, ask why."),
    ("EXT002", "Installed from outside the official store",
     "Verify the source, or remove it. Store scanners structurally can't see these."),
    ("EXT003", "Unsigned add-on (Firefox)",
     "Bypassed Mozilla review. Remove unless you built or fully trust it."),
    ("EXT004", "Holds high-risk permissions",
     "Cookies, network traffic, history, debugger, proxy, native apps… Check each capability "
     "matches what the extension is for."),
    ("EXT005", "Uses deprecated Manifest V2",
     "More permissive model, being phased out. Put it on your review list."),
    ("EXT006", "Recently installed or updated",
     "Hijacked extensions usually arrive via a silent update. If you didn't update it, look closer."),
    ("EXT007", "Injects scripts into every page",
     "Content scripts on all sites (worse if at page load). Confirm it's expected."),
    ("EXT008", "Self-updates from a non-store URL",
     "Its updates bypass store review and can silently change behavior. Verify the source."),
    ("EXT009", "Can manage your other extensions",
     "Can disable your security extensions. Rarely needed — suspicious unless it IS an extension manager."),
]

_TRIAGE = [
    "Start at the top — the list is sorted riskiest-first.",
    "Ask: do I recognize this? Did I install it on purpose?",
    "Ask: does its power match its job? A calculator doesn't need access to every website.",
    "If the answer to either is no: remove it (your browser's Manage Extensions page), or restrict "
    "it — in Chromium browsers, extension details → Site access → \"On click\".",
    "Re-scan after cleanup, and export the report if you need a record of what you found.",
]

_SCOPE = ("CRXRAY is read-only, 100% local and offline — it never modifies a profile and nothing "
          "leaves your machine. It reports what extensions are ALLOWED to do (static analysis), not "
          "what they are doing at runtime. A high score means \"look closer\" — not \"malware\". "
          "Powerful isn't the same as malicious: the question is whether the power matches the job.")


class HelpDialog(ctk.CTkToplevel):
    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.title("CRXRAY — Help & How to Read Results")
        self.geometry("720x720")
        self.configure(fg_color=T.BG)
        self.transient(parent)
        self.f = T.fonts()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Help — how to read your results", font=self.f["h1"],
                     text_color=T.TEXT).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 6))
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 16))
        body.grid_columnconfigure(0, weight=1)
        self.body = body
        self.row = 0
        self._build()

    # ---- layout helpers ----
    def _section(self, title: str) -> None:
        ctk.CTkLabel(self.body, text=title.upper(), font=self.f["tiny"], text_color=T.ACCENT,
                     anchor="w").grid(row=self.row, column=0, sticky="w", padx=12, pady=(16, 4))
        self.row += 1

    def _card(self) -> ctk.CTkFrame:
        c = ctk.CTkFrame(self.body, fg_color=T.PANEL, corner_radius=12)
        c.grid(row=self.row, column=0, sticky="ew", padx=8, pady=2)
        c.grid_columnconfigure(1, weight=1)
        self.row += 1
        return c

    def _build(self) -> None:
        self._section("Quick start")
        for num, title, text in _QUICK_START:
            c = self._card()
            ctk.CTkLabel(c, text=num, font=self.f["h2"], text_color=T.ACCENT, width=34
                         ).grid(row=0, column=0, sticky="n", padx=(12, 4), pady=10)
            ctk.CTkLabel(c, text=title, font=self.f["title"], text_color=T.TEXT, anchor="w"
                         ).grid(row=0, column=1, sticky="w", pady=(10, 0))
            ctk.CTkLabel(c, text=text, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=560).grid(row=1, column=1, sticky="w", pady=(0, 10))

        self._section("The grade (A–F): your overall browser hygiene")
        c = self._card()
        for i, (g, text) in enumerate(_GRADES):
            ctk.CTkLabel(c, text=g, font=self.f["h2"], text_color=T.GRADE_COLORS[g], width=34
                         ).grid(row=i, column=0, padx=(12, 4), pady=4)
            ctk.CTkLabel(c, text=text, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=560).grid(row=i, column=1, sticky="w", pady=4)
        ctk.CTkLabel(self.body, text="The grade reflects the riskiest things present — not an average. "
                     "One dangerous extension matters more than ten clean ones.",
                     font=self.f["tiny"], text_color=T.TEXT_FAINT, anchor="w", justify="left",
                     wraplength=620).grid(row=self.row, column=0, sticky="w", padx=16, pady=(2, 0))
        self.row += 1

        self._section("Severity levels")
        c = self._card()
        for i, (sev, text) in enumerate(_SEVERITIES):
            col = T.SEV_COLORS[sev]
            ctk.CTkLabel(c, text=sev.value, font=self.f["tiny"], text_color=col, fg_color=T.ACCENT_SOFT,
                         corner_radius=8, width=66, height=20).grid(row=i, column=0, padx=(12, 8), pady=5)
            ctk.CTkLabel(c, text=text, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=540).grid(row=i, column=1, sticky="w", pady=5)

        self._section("The flags on an extension")
        c = self._card()
        for i, (flag, text) in enumerate(_FLAGS):
            ctk.CTkLabel(c, text=flag, font=self.f["tiny"], text_color=T.SEV_COLORS[Severity.HIGH]
                         if flag in ("sideloaded", "unsigned") else T.TEXT_DIM, fg_color=T.PANEL_2,
                         corner_radius=6, width=78, height=20).grid(row=i, column=0, padx=(12, 8), pady=5)
            ctk.CTkLabel(c, text=text, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=540).grid(row=i, column=1, sticky="w", pady=5)

        self._section("What each check means")
        c = self._card()
        for i, (cid, title, text) in enumerate(_CHECKS):
            ctk.CTkLabel(c, text=cid, font=self.f["mono"], text_color=T.TEXT_FAINT, width=64
                         ).grid(row=i, column=0, sticky="n", padx=(12, 6), pady=5)
            ctk.CTkLabel(c, text=f"{title} — {text}", font=self.f["small"], text_color=T.TEXT_DIM,
                         anchor="w", justify="left", wraplength=540
                         ).grid(row=i, column=1, sticky="w", pady=5)

        self._section("A simple triage workflow")
        c = self._card()
        for i, step in enumerate(_TRIAGE):
            ctk.CTkLabel(c, text=f"{i+1}.", font=self.f["title"], text_color=T.ACCENT, width=30
                         ).grid(row=i, column=0, sticky="n", padx=(12, 2), pady=5)
            ctk.CTkLabel(c, text=step, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=560).grid(row=i, column=1, sticky="w", pady=5)

        self._section("Scope & privacy")
        c = self._card()
        ctk.CTkLabel(c, text=_SCOPE, font=self.f["small"], text_color=T.TEXT_DIM, anchor="w",
                     justify="left", wraplength=600).grid(row=0, column=0, columnspan=2,
                                                          sticky="w", padx=14, pady=12)

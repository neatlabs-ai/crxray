"""
CRXRAY — desktop app (CustomTkinter).

Sidebar (scan / load demo / browser filter) · Dashboard (browser-hygiene grade +
severity counts) · Extension list (riskiest first) · Detail pane (plain-English
permissions + findings + remediation) · HTML report export.

Scans run in a background thread so the UI stays responsive.
"""
from __future__ import annotations

import threading
import webbrowser
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

import crxray as C
from crxray.models import Severity
from . import theme as T
from .help import HelpDialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class CrxrayApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("CRXRAY — Browser Extension Auditor")
        self.geometry("1320x850")
        self.minsize(1120, 700)
        self.configure(fg_color=T.BG)
        self.f = T.fonts()
        self.result: C.ScanResult | None = None
        self.filter_browser = "All browsers"
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()
        self._show_welcome()
        self._help_win = None
        self.bind('<F1>', lambda _e: self.open_help())

    # ===================== sidebar =====================
    def _build_sidebar(self) -> None:
        bar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=T.SIDEBAR)
        bar.grid(row=0, column=0, sticky="nsw"); bar.grid_propagate(False)
        bar.grid_rowconfigure(8, weight=1)

        brand = ctk.CTkFrame(bar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=20, pady=(22, 0))
        ctk.CTkLabel(brand, text="⌖", font=ctk.CTkFont(size=24), text_color=T.ACCENT, width=26
                     ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(brand, text="CRXRAY", font=self.f["brand"], text_color=T.TEXT
                     ).grid(row=0, column=1, sticky="w", padx=(6, 0))
        ctk.CTkLabel(bar, text="BROWSER EXTENSION AUDITOR", font=self.f["tiny"], text_color=T.TEXT_FAINT
                     ).grid(row=1, column=0, sticky="w", padx=22, pady=(0, 14))

        self.scan_btn = ctk.CTkButton(bar, text="⌖  Scan my browsers", command=self.run_scan, height=44,
                                      font=self.f["title"], fg_color=T.ACCENT, hover_color=T.ACCENT_DIM,
                                      text_color="#06222A", corner_radius=10)
        self.scan_btn.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 6))
        self.demo_btn = ctk.CTkButton(bar, text="🧪  Load demo", command=self.load_demo, height=36,
                                      font=self.f["small"], fg_color=T.PANEL, hover_color=T.PANEL_2,
                                      text_color=T.TEXT, border_width=1, border_color=T.STROKE, corner_radius=10)
        self.demo_btn.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 12))

        ctk.CTkLabel(bar, text="BROWSER", font=self.f["tiny"], text_color=T.TEXT_FAINT, anchor="w"
                     ).grid(row=4, column=0, sticky="w", padx=22, pady=(2, 2))
        self.browser_menu = ctk.CTkOptionMenu(bar, values=["All browsers"], command=self._on_filter,
                                              height=32, font=self.f["small"], fg_color=T.PANEL,
                                              button_color=T.STROKE, button_hover_color=T.ACCENT_DIM,
                                              dropdown_fg_color=T.PANEL_2)
        self.browser_menu.grid(row=5, column=0, sticky="ew", padx=16, pady=(0, 10))
        self.browser_menu.configure(state="disabled")

        self.report_btn = ctk.CTkButton(bar, text="⤓  Export HTML report", command=self._export, height=34,
                                        font=self.f["small"], fg_color=T.PANEL, hover_color=T.PANEL_2,
                                        text_color=T.ACCENT, border_width=1, border_color=T.STROKE)
        self.report_btn.grid(row=6, column=0, sticky="ew", padx=16, pady=(0, 6))
        self.report_btn.configure(state="disabled")

        ctk.CTkButton(bar, text="❓  Help & how to read results", command=self.open_help, height=34,
                      font=self.f["small"], fg_color=T.PANEL, hover_color=T.PANEL_2,
                      text_color=T.TEXT, border_width=1, border_color=T.STROKE
                      ).grid(row=7, column=0, sticky="ew", padx=16, pady=(0, 6))

        ctk.CTkLabel(bar, text="Local · offline · read-only.\nScans the extensions actually installed\n"
                     "on this machine — including sideloaded\nones store scanners can't see.",
                     font=self.f["tiny"], text_color=T.TEXT_FAINT, justify="left", anchor="w"
                     ).grid(row=9, column=0, sticky="sw", padx=22, pady=(0, 8))
        ctk.CTkLabel(bar, text=f"v{C.CRXRAY_VERSION}  ·  NEATLABS", font=self.f["tiny"],
                     text_color=T.TEXT_FAINT).grid(row=10, column=0, sticky="w", padx=22, pady=(0, 14))

    def open_help(self) -> None:
        if self._help_win is not None and self._help_win.winfo_exists():
            self._help_win.lift(); self._help_win.focus()
            return
        self._help_win = HelpDialog(self)

    # ===================== main =====================
    def _build_main(self) -> None:
        self.main = ctk.CTkFrame(self, fg_color="transparent")
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        self.dash = ctk.CTkFrame(self.main, fg_color=T.PANEL, corner_radius=14,
                                 border_width=1, border_color=T.STROKE, height=120)
        self.dash.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 8)); self.dash.grid_propagate(False)

        self.body = ctk.CTkFrame(self.main, fg_color="transparent")
        self.body.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 18))
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=2, uniform="b")
        self.body.grid_columnconfigure(1, weight=3, uniform="b")

        self.list_frame = ctk.CTkScrollableFrame(self.body, fg_color="transparent",
                                                 label_text="EXTENSIONS  ·  riskiest first",
                                                 label_font=self.f["tiny"], label_fg_color=T.BG,
                                                 label_text_color=T.TEXT_FAINT)
        self.list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.list_frame.grid_columnconfigure(0, weight=1)

        self.detail = ctk.CTkScrollableFrame(self.body, fg_color=T.PANEL, corner_radius=14)
        self.detail.grid(row=0, column=1, sticky="nsew")
        self.detail.grid_columnconfigure(0, weight=1)

    # ===================== states =====================
    def _clear(self, frame) -> None:
        for w in frame.winfo_children():
            w.destroy()

    def _show_welcome(self) -> None:
        self._clear(self.dash)
        ctk.CTkLabel(self.dash, text="No scan yet", font=self.f["h2"], text_color=T.TEXT
                     ).place(relx=0.02, rely=0.28, anchor="w")
        ctk.CTkLabel(self.dash, text="Click “Scan my browsers”, “Load demo” for a sample audit — or Help (F1) for how to read results.",
                     font=self.f["small"], text_color=T.TEXT_DIM).place(relx=0.02, rely=0.62, anchor="w")
        self._clear(self.list_frame)
        self._clear(self.detail)
        ctk.CTkLabel(self.detail, text="Select an extension to see exactly what it can do.",
                     font=self.f["small"], text_color=T.TEXT_FAINT, wraplength=360, justify="left"
                     ).grid(row=0, column=0, sticky="w", padx=18, pady=18)

    def _set_busy(self, busy: bool, msg: str = "Scanning…") -> None:
        self.scan_btn.configure(state="disabled" if busy else "normal",
                                text=("⌛  " + msg) if busy else "⌖  Scan my browsers")
        self.demo_btn.configure(state="disabled" if busy else "normal")

    # ===================== scanning =====================
    def run_scan(self) -> None:
        self._set_busy(True)

        def work():
            try:
                res = C.run_scan(name="Extension Audit")
            except Exception as e:  # noqa: BLE001
                res = e
            self.after(0, lambda: self._scan_done(res))
        threading.Thread(target=work, daemon=True).start()

    def load_demo(self) -> None:
        self._set_busy(True, "Building demo…")

        def work():
            try:
                res = C.scan_from_profiles(C.demo_profiles(), name="Demo Audit", target="(demo data)")
            except Exception as e:  # noqa: BLE001
                res = e
            self.after(0, lambda: self._scan_done(res))
        threading.Thread(target=work, daemon=True).start()

    def _scan_done(self, res) -> None:
        self._set_busy(False)
        if isinstance(res, Exception):
            self._clear(self.dash)
            ctk.CTkLabel(self.dash, text=f"Scan error: {res}", font=self.f["small"],
                         text_color=T.SEV_COLORS[Severity.CRITICAL]).place(relx=0.02, rely=0.5, anchor="w")
            return
        self.result = res
        browsers = ["All browsers"] + res.browsers_scanned
        self.browser_menu.configure(values=browsers, state="normal")
        self.browser_menu.set("All browsers"); self.filter_browser = "All browsers"
        self.report_btn.configure(state="normal" if res.extensions else "disabled")
        self._render_dashboard()
        self._render_list()
        self._clear(self.detail)
        if res.extensions:
            self._show_detail(self._filtered()[0])
        else:
            ctk.CTkLabel(self.detail, text="No extensions found in the scanned profiles.",
                         font=self.f["small"], text_color=T.TEXT_FAINT
                         ).grid(row=0, column=0, sticky="w", padx=18, pady=18)

    # ===================== dashboard =====================
    def _render_dashboard(self) -> None:
        self._clear(self.dash)
        r = self.result
        grade = r.grade()
        gc = T.GRADE_COLORS[grade]
        ctk.CTkLabel(self.dash, text=grade, font=self.f["grade"], text_color=gc, fg_color=T.ACCENT_SOFT,
                     corner_radius=14, width=84, height=84).place(relx=0.015, rely=0.5, anchor="w")
        ctk.CTkLabel(self.dash, text=f"{len(r.extensions)} extensions audited",
                     font=self.f["h2"], text_color=T.TEXT).place(x=120, rely=0.27, anchor="w")
        sub = f"{', '.join(r.browsers_scanned) or 'no browsers found'}  ·  scan {r.meta.scan_id}"
        ctk.CTkLabel(self.dash, text=sub, font=self.f["small"], text_color=T.TEXT_DIM
                     ).place(x=120, rely=0.6, anchor="w")

        counts = r.severity_counts()
        chips = ctk.CTkFrame(self.dash, fg_color="transparent")
        chips.place(relx=0.99, rely=0.5, anchor="e")
        for i, sev in enumerate((Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW)):
            col = T.SEV_COLORS[sev]
            cell = ctk.CTkFrame(chips, fg_color=T.PANEL_2, corner_radius=10, width=78, height=68)
            cell.grid(row=0, column=i, padx=5); cell.grid_propagate(False)
            ctk.CTkLabel(cell, text=str(counts[sev.value]), font=self.f["h1"], text_color=col
                         ).place(relx=0.5, rely=0.36, anchor="center")
            ctk.CTkLabel(cell, text=sev.value, font=self.f["tiny"], text_color=T.TEXT_DIM
                         ).place(relx=0.5, rely=0.74, anchor="center")

    # ===================== list =====================
    def _filtered(self) -> list:
        exts = self.result.extensions if self.result else []
        if self.filter_browser != "All browsers":
            exts = [e for e in exts if e.browser == self.filter_browser]
        return exts

    def _on_filter(self, value: str) -> None:
        self.filter_browser = value
        self._render_list()
        f = self._filtered()
        self._clear(self.detail)
        if f:
            self._show_detail(f[0])

    def _render_list(self) -> None:
        self._clear(self.list_frame)
        for i, e in enumerate(self._filtered()):
            self._ext_card(e, i)

    def _ext_card(self, e, row: int) -> None:
        sev = e.risk_level()
        col = T.SEV_COLORS[sev]
        card = ctk.CTkButton(self.list_frame, text="", fg_color=T.PANEL, hover_color=T.PANEL_2,
                             corner_radius=10, height=66, border_width=1, border_color=T.STROKE,
                             command=lambda ex=e: self._show_detail(ex))
        card.grid(row=row, column=0, sticky="ew", pady=3, padx=2)
        # left severity bar
        ctk.CTkFrame(card, fg_color=col, width=4, height=48, corner_radius=2).place(x=8, rely=0.5, anchor="w")
        ctk.CTkLabel(card, text=e.name[:34], font=self.f["title"], text_color=T.TEXT, anchor="w"
                     ).place(x=22, y=12)
        meta = f"v{e.version} · {e.browser}"
        ctk.CTkLabel(card, text=meta, font=self.f["tiny"], text_color=T.TEXT_DIM, anchor="w"
                     ).place(x=22, y=38)
        ctk.CTkLabel(card, text=sev.value, font=self.f["tiny"], text_color=col, fg_color=T.ACCENT_SOFT,
                     corner_radius=8, width=58, height=20).place(relx=0.965, rely=0.30, anchor="e")
        flags = "  ".join(t for t, _ in self._badges(e))
        if flags:
            ctk.CTkLabel(card, text=flags, font=self.f["tiny"], text_color=T.TEXT_FAINT, anchor="e"
                         ).place(relx=0.965, rely=0.72, anchor="e")

    def _badges(self, e) -> list[tuple[str, str]]:
        out = []
        if e.sideloaded:
            out.append(("sideloaded", T.SEV_COLORS[Severity.HIGH]))
        if e.unsigned:
            out.append(("unsigned", T.SEV_COLORS[Severity.HIGH]))
        if e.manifest_version == 2:
            out.append(("MV2", T.SEV_COLORS[Severity.MEDIUM]))
        if not e.enabled:
            out.append(("disabled", T.TEXT_FAINT))
        return out

    # ===================== detail =====================
    def _show_detail(self, e) -> None:
        self._clear(self.detail)
        sev = e.risk_level(); col = T.SEV_COLORS[sev]
        head = ctk.CTkFrame(self.detail, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 2)); head.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(head, text=e.name, font=self.f["h2"], text_color=T.TEXT, anchor="w", wraplength=380,
                     justify="left").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(head, text=f"{sev.value} · risk {e.risk_score()}", font=self.f["tiny"], text_color=col,
                     fg_color=T.ACCENT_SOFT, corner_radius=8, width=110, height=22).grid(row=0, column=1, sticky="e")
        ctk.CTkLabel(self.detail, text=f"v{e.version}  ·  {e.browser}  ·  {e.profile}",
                     font=self.f["small"], text_color=T.TEXT_DIM, anchor="w"
                     ).grid(row=1, column=0, sticky="w", padx=18)
        ctk.CTkLabel(self.detail, text=e.ext_id, font=self.f["mono"], text_color=T.TEXT_FAINT, anchor="w"
                     ).grid(row=2, column=0, sticky="w", padx=18, pady=(1, 4))
        if e.description:
            ctk.CTkLabel(self.detail, text=e.description, font=self.f["small"], text_color=T.TEXT_DIM,
                         anchor="w", justify="left", wraplength=400
                         ).grid(row=3, column=0, sticky="w", padx=18, pady=(0, 4))
        # badges + store link
        meta_row = ctk.CTkFrame(self.detail, fg_color="transparent")
        meta_row.grid(row=4, column=0, sticky="w", padx=16, pady=(2, 6))
        cidx = 0
        for txt, bcol in self._badges(e):
            ctk.CTkLabel(meta_row, text=txt, font=self.f["tiny"], text_color=bcol, fg_color=T.PANEL_2,
                         corner_radius=6, width=20, height=20).grid(row=0, column=cidx, padx=3); cidx += 1
        for label, val in (("installed", e.install_time), ("updated", e.update_time)):
            if val:
                ds = datetime.fromtimestamp(val).strftime("%Y-%m-%d")
                ctk.CTkLabel(meta_row, text=f"{label} {ds}", font=self.f["tiny"], text_color=T.TEXT_FAINT
                             ).grid(row=0, column=cidx, padx=6); cidx += 1
        ctk.CTkButton(self.detail, text="View in web store ↗", height=26, font=self.f["tiny"],
                      fg_color=T.PANEL_2, hover_color=T.STROKE, text_color=T.ACCENT,
                      command=lambda u=e.store_url: webbrowser.open(u)
                      ).grid(row=5, column=0, sticky="w", padx=18, pady=(0, 8))

        self._section(6, "WHAT IT CAN DO")
        perms = ctk.CTkFrame(self.detail, fg_color="transparent")
        perms.grid(row=7, column=0, sticky="ew", padx=14); perms.grid_columnconfigure(1, weight=1)
        seen, r = set(), 0
        for p in e.host_permissions + e.permissions + e.optional_permissions:
            if p in seen:
                continue
            seen.add(p)
            psev, text = C.permissions.permission_info(p)
            pc = T.SEV_COLORS[psev]
            ctk.CTkLabel(perms, text="●", font=self.f["tiny"], text_color=pc, width=14
                         ).grid(row=r, column=0, sticky="nw", pady=2)
            ctk.CTkLabel(perms, text=text, font=self.f["small"], text_color=T.TEXT, anchor="w",
                         justify="left", wraplength=380).grid(row=r, column=1, sticky="w", pady=2)
            r += 1
        if r == 0:
            ctk.CTkLabel(perms, text="No special permissions requested.", font=self.f["small"],
                         text_color=T.TEXT_FAINT).grid(row=0, column=1, sticky="w")

        self._section(8, "FINDINGS")
        fr = ctk.CTkFrame(self.detail, fg_color="transparent")
        fr.grid(row=9, column=0, sticky="ew", padx=14, pady=(0, 16)); fr.grid_columnconfigure(0, weight=1)
        if not e.findings:
            ctk.CTkLabel(fr, text="✓ No issues found for this extension.", font=self.f["small"],
                         text_color=T.SEV_COLORS[Severity.INFO]).grid(row=0, column=0, sticky="w", pady=4)
        for i, f in enumerate(e.findings):
            fc = T.SEV_COLORS[f.severity]
            card = ctk.CTkFrame(fr, fg_color=T.PANEL_2, corner_radius=10)
            card.grid(row=i, column=0, sticky="ew", pady=3); card.grid_columnconfigure(0, weight=1)
            top = ctk.CTkFrame(card, fg_color="transparent"); top.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 0))
            top.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(top, text=f.title, font=self.f["small"], text_color=T.TEXT, anchor="w", wraplength=320,
                         justify="left").grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(top, text=f.severity.value, font=self.f["tiny"], text_color=fc,
                         width=56, height=18).grid(row=0, column=1, sticky="e")
            ctk.CTkLabel(card, text=f.detail, font=self.f["tiny"], text_color=T.TEXT_DIM, anchor="w",
                         justify="left", wraplength=400).grid(row=1, column=0, sticky="w", padx=12, pady=(2, 0))
            ctk.CTkLabel(card, text="↳ " + f.remediation, font=self.f["tiny"], text_color=T.ACCENT, anchor="w",
                         justify="left", wraplength=400).grid(row=2, column=0, sticky="w", padx=12, pady=(2, 9))

    def _section(self, row, label) -> None:
        ctk.CTkLabel(self.detail, text=label, font=self.f["tiny"], text_color=T.TEXT_FAINT, anchor="w"
                     ).grid(row=row, column=0, sticky="w", padx=18, pady=(10, 2))

    # ===================== report =====================
    def _export(self) -> None:
        if not self.result:
            return
        path = filedialog.asksaveasfilename(defaultextension=".html",
                                            initialfile=f"crxray-report-{self.result.meta.scan_id}.html",
                                            filetypes=[("HTML", "*.html")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(C.build_report(self.result))
        webbrowser.open("file://" + path)


def main() -> None:
    CrxrayApp().mainloop()


if __name__ == "__main__":
    main()

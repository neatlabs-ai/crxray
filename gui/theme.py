"""CRXRAY GUI — theme tokens (x-ray cyan accent)."""
from __future__ import annotations

import customtkinter as ctk

from crxray.models import Severity

BG          = "#0E1116"
SIDEBAR     = "#11161D"
PANEL       = "#161C25"
PANEL_2     = "#1D2530"
STROKE      = "#27303D"
ACCENT      = "#2DBFD8"   # CRXRAY x-ray cyan
ACCENT_DIM  = "#1E96AB"
ACCENT_SOFT = "#13242A"
TEXT        = "#E7ECF3"
TEXT_DIM    = "#8A95A8"
TEXT_FAINT  = "#586478"

SEV_COLORS = {
    Severity.CRITICAL: "#FF5C7A",
    Severity.HIGH:     "#FF9F43",
    Severity.MEDIUM:   "#F0C04A",
    Severity.LOW:      "#4FA8E8",
    Severity.INFO:     "#6E7A8C",
}
GRADE_COLORS = {"A": "#3FB984", "B": "#7BC36B", "C": "#F0C04A", "D": "#FF9F43", "F": "#FF5C7A"}


def fonts() -> dict[str, ctk.CTkFont]:
    return {
        "h1":    ctk.CTkFont(size=22, weight="bold"),
        "h2":    ctk.CTkFont(size=15, weight="bold"),
        "title": ctk.CTkFont(size=13, weight="bold"),
        "body":  ctk.CTkFont(size=13),
        "small": ctk.CTkFont(size=12),
        "tiny":  ctk.CTkFont(size=11),
        "brand": ctk.CTkFont(size=20, weight="bold"),
        "grade": ctk.CTkFont(size=44, weight="bold"),
        "mono":  ctk.CTkFont(family="monospace", size=11),
    }

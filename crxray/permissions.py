"""
CRXRAY — permission risk catalog.

Maps browser-extension permissions to a severity and a plain-English explanation
of what the permission actually lets the extension do. This is the heart of the
"what can this thing really do?" experience.
"""
from __future__ import annotations

from .models import Severity

C, H, M, L, N = (Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO)

# permission name -> (severity, plain-English)
PERMISSIONS: dict[str, tuple[Severity, str]] = {
    "debugger": (C, "Attach to the browser debugger — effectively full control of any page."),
    "proxy": (C, "Route all your web traffic through a proxy it controls."),
    "<all_urls>": (C, "Read and change your data on every website you visit."),
    "tabs": (M, "See the URL, title and favicon of all your open tabs."),
    "activeTab": (L, "Access the current tab only when you click the extension."),
    "cookies": (H, "Read and modify your cookies — which can include login/session tokens."),
    "webRequest": (H, "Observe and analyse all of your network traffic."),
    "webRequestBlocking": (H, "Intercept, block and modify your network requests."),
    "declarativeNetRequest": (M, "Block or modify network requests by rules."),
    "declarativeNetRequestFeedback": (M, "See which requests its rules matched."),
    "nativeMessaging": (H, "Communicate with native programs installed on your computer."),
    "management": (H, "Enable, disable or uninstall your other extensions."),
    "history": (H, "Read and delete your entire browsing history."),
    "browsingData": (H, "Clear your browsing data (history, cache, cookies)."),
    "clipboardRead": (H, "Read anything you copy to the clipboard."),
    "clipboardWrite": (L, "Write data to your clipboard."),
    "scripting": (H, "Inject and run scripts inside web pages."),
    "desktopCapture": (H, "Capture the contents of your screen."),
    "pageCapture": (H, "Capture the full content of pages you visit."),
    "tabCapture": (H, "Capture the audio/video of your tabs."),
    "privacy": (M, "Read and change your browser privacy settings."),
    "identity": (M, "Access your identity and OAuth tokens for signed-in services."),
    "geolocation": (M, "Read your physical location."),
    "downloads": (M, "Manage, open and remove files you download."),
    "bookmarks": (M, "Read and change all your bookmarks."),
    "contentSettings": (M, "Change site permissions (camera, location, JavaScript…)."),
    "declarativeContent": (L, "Act based on page content without reading it."),
    "storage": (L, "Store data locally in your browser."),
    "unlimitedStorage": (L, "Store unlimited local data."),
    "notifications": (L, "Show you desktop notifications."),
    "contextMenus": (N, "Add items to your right-click menu."),
    "alarms": (N, "Schedule background tasks."),
    "idle": (N, "Detect when your machine is idle."),
    "webNavigation": (M, "See every page navigation you make."),
    "cookies ": (H, "Read and modify your cookies."),
    "system.cpu": (L, "Read CPU information."),
    "audioCapture": (H, "Record from your microphone."),
    "videoCapture": (H, "Record from your camera."),
}

# Firefox-style and host match patterns considered "broad"
_BROAD_HOSTS = {"<all_urls>", "*://*/*", "http://*/*", "https://*/*", "*://*", "<all_urls>/",
                "http://*/", "https://*/", "file:///*", "*"}


def permission_info(perm: str) -> tuple[Severity, str]:
    p = perm.strip()
    if p in PERMISSIONS:
        return PERMISSIONS[p]
    # host match pattern?
    if is_broad_host(p):
        return (C, f"Read and change your data on all sites matching {p}.")
    if "://" in p or p.endswith("/*") or p.startswith("*."):
        return (L, f"Access your data on {p}.")
    return (N, "No elevated access (informational).")


def is_broad_host(pattern: str) -> bool:
    p = (pattern or "").strip().lower()
    return p in _BROAD_HOSTS or p in ("<all_urls>",) or p.endswith("://*/*")


def worst(perms: list[str]) -> Severity:
    sev = Severity.INFO
    for p in perms:
        s = permission_info(p)[0]
        if s.rank > sev.rank:
            sev = s
    return sev


def high_risk(perms: list[str]) -> list[tuple[str, Severity, str]]:
    """Return (perm, severity, text) for HIGH/CRITICAL permissions only."""
    out = []
    for p in perms:
        s, text = permission_info(p)
        if s.rank >= Severity.HIGH.rank:
            out.append((p, s, text))
    return out

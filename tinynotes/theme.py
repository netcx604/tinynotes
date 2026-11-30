"""Qt-facing theme controller.

QML reads one colour map (``Theme.c.bg``), one font family and a handful of
sizes.  Changing theme, accent or font size emits a single signal and every
binding updates.
"""

from __future__ import annotations

from urllib.parse import quote

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QFontDatabase, QPalette

from .settings import Settings

ACCENTS: dict[str, dict[str, str]] = {
    "vermilion": {"dark": "#ff6a45", "light": "#d9482a"},
    "moss": {"dark": "#a7c49a", "light": "#4f7a58"},
    "ocean": {"dark": "#8fc3df", "light": "#2f6f8f"},
    "plum": {"dark": "#d0a8e0", "light": "#7c4a8a"},
    "gold": {"dark": "#e8bf6a", "light": "#a9741a"},
}

DARK = {
    "bg": "#12100d",
    "surface": "#1a1713",
    "card": "#211d18",
    "cardHover": "#28231d",
    "elevated": "#2a241d",
    "border": "#3a332a",
    "borderStrong": "#564b3d",
    "text": "#f1e9db",
    "muted": "#a89d8c",
    "faint": "#7c7263",
    "onAccent": "#1a0e08",
    "success": "#8fbf8f",
    "warning": "#e2b35c",
    "danger": "#f07a6a",
    "hover": "#28231d",
    "codeBg": "#1b1712",
    "shadow": "#000000",
}

LIGHT = {
    "bg": "#eee7da",
    "surface": "#f7f1e5",
    "card": "#fffdf7",
    "cardHover": "#fbf5ea",
    "elevated": "#fffdf7",
    "border": "#d9cebc",
    "borderStrong": "#bfb19a",
    "text": "#221c15",
    "muted": "#746a5b",
    "faint": "#9a8e7c",
    "onAccent": "#fff8f1",
    "success": "#4f7a58",
    "warning": "#a9741a",
    "danger": "#b53a2c",
    "hover": "#f5ecdd",
    "codeBg": "#f0e7d8",
    "shadow": "#6b5b46",
}


def _rgba(hex_colour: str, alpha: float) -> str:
    value = hex_colour.lstrip("#")
    r, g, b = int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)
    return f"#{int(alpha * 255):02x}{r:02x}{g:02x}{b:02x}"


class Theme(QObject):
    changed = Signal()

    def __init__(self, settings: Settings, system_dark: bool = True) -> None:
        super().__init__()
        self._settings = settings
        self._system_dark = system_dark
        self._c: dict[str, str] = {}
        self._rebuild()

        # Qt 6 exposes the platform colour scheme; follow it live.
        app = None
        try:
            from PySide6.QtGui import QGuiApplication

            app = QGuiApplication.instance()
        except Exception:  # pragma: no cover - defensive
            app = None
        if app is not None and hasattr(app, "styleHints"):
            hints = app.styleHints()
            if hasattr(hints, "colorSchemeChanged"):
                hints.colorSchemeChanged.connect(self._on_scheme_changed)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.changed.emit)

    def _on_scheme_changed(self, scheme) -> None:
        try:
            from PySide6.QtCore import Qt

            dark = scheme == Qt.ColorScheme.Dark
        except Exception:  # pragma: no cover
            return
        if dark != self._system_dark:
            self._system_dark = dark
            if self._settings.theme == "system":
                self._rebuild()
                self.changed.emit()

    @property
    def effective_dark(self) -> bool:
        if self._settings.theme == "dark":
            return True
        if self._settings.theme == "light":
            return False
        return self._system_dark

    def _rebuild(self) -> None:
        dark = self.effective_dark
        base = dict(DARK if dark else LIGHT)
        accent = ACCENTS.get(self._settings.accent, ACCENTS["vermilion"])["dark" if dark else "light"]
        base["accent"] = accent
        base["accentSoft"] = _rgba(accent, 0.20 if dark else 0.12)
        base["accentSofter"] = _rgba(accent, 0.10 if dark else 0.06)
        base["selection"] = _rgba(accent, 0.32 if dark else 0.22)
        base["overlay"] = "#000000d9" if dark else "#2b1d0fb3"
        base["graphEdge"] = _rgba(base["muted"], 0.35)
        self._c = base

    def refresh(self, settings: Settings | None = None) -> None:
        if settings is not None:
            self._settings = settings
        self._rebuild()
        self.changed.emit()

    @Property(bool, notify=changed)
    def dark(self) -> bool:
        return self.effective_dark

    @Property("QVariantMap", notify=changed)
    def c(self) -> dict[str, str]:  # noqa: N802 - QML property
        return self._c

    @Property("QVariantMap", notify=changed)
    def accents(self) -> dict[str, str]:  # noqa: N802
        key = "dark" if self.effective_dark else "light"
        return {name: shades[key] for name, shades in ACCENTS.items()}

    def qt_palette(self) -> QPalette:
        c = self._c
        palette = QPalette()
        roles = {
            QPalette.ColorRole.Window: c["bg"],
            QPalette.ColorRole.WindowText: c["text"],
            QPalette.ColorRole.Base: c["card"],
            QPalette.ColorRole.AlternateBase: c["surface"],
            QPalette.ColorRole.Text: c["text"],
            QPalette.ColorRole.Button: c["card"],
            QPalette.ColorRole.ButtonText: c["text"],
            QPalette.ColorRole.Highlight: c["accent"],
            QPalette.ColorRole.HighlightedText: c["onAccent"],
            QPalette.ColorRole.PlaceholderText: c["muted"],
            QPalette.ColorRole.ToolTipBase: c["elevated"],
            QPalette.ColorRole.ToolTipText: c["text"],
            QPalette.ColorRole.Mid: c["border"],
            QPalette.ColorRole.Dark: c["borderStrong"],
            QPalette.ColorRole.Light: c["border"],
        }
        for role, value in roles.items():
            palette.setColor(role, QColor(value))
        for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
            palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(c["faint"]))
        return palette

    @Property(str, notify=changed)
    def serifFamily(self) -> str:  # noqa: N802
        return "Instrument Serif"

    @Property(str, notify=changed)
    def fontFamily(self) -> str:  # noqa: N802
        families = set(QFontDatabase.families())
        for candidate in ("Fira Sans", "Inter", "Cantarell", "DejaVu Sans"):
            if candidate in families:
                return candidate
        return QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont).family()

    @Property(str, notify=changed)
    def monoFamily(self) -> str:  # noqa: N802
        families = set(QFontDatabase.families())
        for candidate in ("Fira Code", "JetBrains Mono", "DejaVu Sans Mono"):
            if candidate in families:
                return candidate
        return QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()

    @Property(int, notify=changed)
    def fontSize(self) -> int:  # noqa: N802
        return self._settings.font_size

    @Property(int, notify=changed)
    def fontTiny(self) -> int:  # noqa: N802
        return max(9, self._settings.font_size - 4)

    @Property(int, notify=changed)
    def fontSmall(self) -> int:  # noqa: N802
        return max(10, self._settings.font_size - 2)

    @Property(int, notify=changed)
    def fontLarge(self) -> int:  # noqa: N802
        return self._settings.font_size + 3

    @Property(int, notify=changed)
    def fontTitle(self) -> int:  # noqa: N802
        return self._settings.font_size + 9

    @Property(int, notify=changed)
    def fontHero(self) -> int:  # noqa: N802
        return self._settings.font_size + 17

    @Property(int, notify=changed)
    def radius(self) -> int:
        return 8

    @Property(int, notify=changed)
    def radiusSmall(self) -> int:  # noqa: N802
        return 4

    @Property(int, notify=changed)
    def radiusLarge(self) -> int:  # noqa: N802
        return 14

    @Slot(str, str, result=str)
    def icon(self, name: str, colour: str) -> str:
        return f"image://icons/{name}?color={quote(colour, safe='')}"

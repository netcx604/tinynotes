"""Serve tinted SVG icons to QML as ``image://icons/<name>?color=%23...``."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs

from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtQuick import QQuickImageProvider
from PySide6.QtSvg import QSvgRenderer


class IconProvider(QQuickImageProvider):
    def __init__(self, directory: Path) -> None:
        super().__init__(QQuickImageProvider.ImageType.Pixmap)
        self.directory = directory
        self._sources: dict[str, QByteArray] = {}
        self._cache: dict[tuple[str, str, int], QPixmap] = {}

    def _source(self, name: str) -> QByteArray | None:
        if name in self._sources:
            return self._sources[name]
        path = self.directory / f"{name}.svg"
        if not path.is_file():
            return None
        data = path.read_text(encoding="utf-8").replace("currentColor", "#000000")
        source = QByteArray(data.encode("utf-8"))
        self._sources[name] = source
        return source

    def requestPixmap(self, image_id: str, size: QSize, requested: QSize) -> QPixmap:
        name, _, query = image_id.partition("?")
        params = parse_qs(query)
        colour = QColor(params.get("color", ["#000000"])[0])
        if not colour.isValid():
            colour = QColor("#000000")

        target = requested.width() if requested.width() > 0 else 24
        target = max(12, min(96, target))
        key = (name, colour.name(QColor.NameFormat.HexArgb), target)
        cached = self._cache.get(key)
        if cached is not None:
            size.setWidth(target)
            size.setHeight(target)
            return cached

        source = self._source(name)
        pixmap = QPixmap(target * 2, target * 2)
        pixmap.fill(Qt.GlobalColor.transparent)
        if source is not None:
            renderer = QSvgRenderer(source)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            renderer.render(painter)
            painter.end()

            painter = QPainter(pixmap)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
            painter.fillRect(pixmap.rect(), colour)
            painter.end()

        pixmap.setDevicePixelRatio(2.0)
        self._cache[key] = pixmap
        size.setWidth(target)
        size.setHeight(target)
        return pixmap

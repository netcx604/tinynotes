# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for the portable Windows/Linux builds.

The resulting folder can be copied to a USB stick.  The app creates a
``data/`` folder next to the executable and writes only the encrypted
``vault.tnv`` there.
"""

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
ICON = ROOT / "tinynotes" / "assets" / "icon.ico"

hiddenimports = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtQuickControls2",
    "PySide6.QtSvg",
    "PySide6.QtWidgets",
    "cryptography",
    "cryptography.hazmat.bindings._rust",
    "cryptography.hazmat.primitives.ciphers.aead",
    "cryptography.hazmat.primitives.kdf.scrypt",
    "sqlite3",
]

a = Analysis(
    [str(ROOT / "packaging" / "launcher.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "tinynotes" / "qml"), "tinynotes/qml"),
        (str(ROOT / "tinynotes" / "assets"), "tinynotes/assets"),
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

# PyInstaller collects every Qt module and QML style.  TinyNotes only uses
# QtQuick, QtQuick.Controls (Basic style), QtQuick.Layouts and Qt Widgets.
# Dropping the unused engines keeps the USB bundle much smaller.
_DROP_QML = (
    "QtWebEngine/",
    "QtQuick3D/",
    "Qt3D/",
    "QtCharts/",
    "QtDataVisualization/",
    "QtGraphs/",
    "Qt5Compat/",
    "QtWayland/",
    "QtPdf/",
    "QtQuick/VirtualKeyboard/",
    "QtQuick/Controls/FluentWinUI3/",
    "QtQuick/Controls/Fusion/",
    "QtQuick/Controls/Imagine/",
    "QtQuick/Controls/Material/",
    "QtQuick/Controls/Universal/",
    "QtQuick/Controls/designer/",
    "QtQuick/Dialogs/",
    "QtQuick/Particles/",
    "Qt/labs/",
)
_DROP_LIBRARIES = (
    "libQt6WebEngine",
    "Qt6WebEngine",
    "libQt6Quick3D",
    "Qt6Quick3D",
    "libQt63D",
    "Qt63D",
    "libQt6Charts",
    "Qt6Charts",
    "libQt6Graphs",
    "Qt6Graphs",
    "libQt6DataVisualization",
    "Qt6DataVisualization",
    "libQt6Pdf",
    "Qt6Pdf",
    "libQt6Labs",
    "Qt6Labs",
    "libQt6QuickControls2FluentWinUI3",
    "Qt6QuickControls2FluentWinUI3",
    "libQt6QuickControls2Fusion",
    "Qt6QuickControls2Fusion",
    "libQt6QuickControls2Imagine",
    "Qt6QuickControls2Imagine",
    "libQt6QuickControls2Material",
    "Qt6QuickControls2Material",
    "libQt6QuickControls2Universal",
    "Qt6QuickControls2Universal",
    "libQt6QuickDialogs2",
    "Qt6QuickDialogs2",
    "libQt6QuickParticles",
    "Qt6QuickParticles",
)


def _keep(entry) -> bool:  # noqa: ANN001 - PyInstaller tuple
    destination = entry[0].replace("\\", "/")
    for prefix in ("PySide6/Qt/qml/", "PySide6/qml/"):
        if destination.startswith(prefix):
            relative = destination[len(prefix) :]
            if relative.startswith(_DROP_QML):
                return False
    if destination.startswith("PySide6/"):
        name = Path(destination).name
        if name.startswith(_DROP_LIBRARIES):
            return False
    return True


a.datas = [entry for entry in a.datas if _keep(entry)]
a.binaries = [entry for entry in a.binaries if _keep(entry)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TinyNotes",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICON) if ICON.is_file() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="TinyNotes",
)

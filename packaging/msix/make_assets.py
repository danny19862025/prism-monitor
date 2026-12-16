# SPDX-License-Identifier: GPL-3.0-only
"""Draw the MSIX logo assets in packaging/msix/Assets from the app icon (prism_monitor.app.paint_icon).

    .venv\\Scripts\\python packaging\\msix\\make_assets.py

The icon is painted from its shapes at each size, so small tiles stay sharp.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'Assets'
ACCENT = '#7c9cff'
# name, width, height, icon size (the icon is centred on a transparent background)
ASSETS = (('Square44x44Logo.png', 44, 44, 44),
          ('Square44x44Logo.targetsize-24_altform-unplated.png', 24, 24, 24),
          ('Square44x44Logo.targetsize-48_altform-unplated.png', 48, 48, 48),
          ('Square150x150Logo.png', 150, 150, 104),
          ('Wide310x150Logo.png', 310, 150, 104),
          ('StoreLogo.png', 50, 50, 50),
          ('Logo300x300.png', 300, 300, 300))


def main():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    sys.path.insert(0, str(ROOT))
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QGuiApplication, QImage, QPainter
    from prism_monitor.app import paint_icon
    app = QGuiApplication([])
    OUT.mkdir(exist_ok=True)
    for name, width, height, size in ASSETS:
        image = QImage(width, height, QImage.Format_ARGB32_Premultiplied)
        image.fill(Qt.transparent)
        p = QPainter(image)
        p.translate((width - size) / 2, (height - size) / 2)
        p.scale(size / 64, size / 64)
        paint_icon(p, ACCENT)
        p.end()
        if not image.save(str(OUT / name)):
            raise SystemExit(f'Could not write {OUT / name}')
        print(f'{name}  {width}x{height}')
    del app


if __name__ == '__main__':
    main()

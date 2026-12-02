# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause
from __future__ import annotations

from pathlib import Path
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

from snakegame import SnakeGame  # noqa: F401

# Snake with touch controls: the game logic is in Python, the UI is in QML

if __name__ == '__main__':
    app = QGuiApplication(sys.argv)
    # QSettings (the best score) uses these names to find its settings file
    app.setOrganizationName("QtProject")
    app.setApplicationName("Snake")
    app.setApplicationVersion("1.0")

    view = QQuickView()
    # Draw under the status bar and the home indicator on phones.
    # Main.qml keeps its content inside them with the SafeArea margins.
    view.setFlags(view.flags() | Qt.WindowType.ExpandedClientAreaHint)
    view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
    view.engine().addImportPath(Path(__file__).parent)
    view.loadFromModule("SnakeGame", "Main")
    if view.status() == QQuickView.Status.Error:
        sys.exit(-1)
    view.show()

    r = app.exec()
    del view
    sys.exit(r)

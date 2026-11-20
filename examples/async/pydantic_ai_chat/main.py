# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
import PySide6.QtAsyncio as QtAsyncio

import chatmodel  # noqa: F401 (registers the ChatModel QML type)

if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()
    engine.load(Path(__file__).parent / "main.qml")
    if not engine.rootObjects():
        sys.exit(-1)

    QtAsyncio.run(handle_sigint=True)

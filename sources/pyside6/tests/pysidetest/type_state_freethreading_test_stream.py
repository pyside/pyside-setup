# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
from __future__ import annotations

import gc
import os
import sys
import threading
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths
init_test_paths(False)

from PySide6.QtCore import QByteArray, QDataStream, QIODevice  # noqa: E402
from shiboken6 import Shiboken  # noqa: E402
from shiboken_freethreading_helper import is_free_threaded, has_failpoint_hooks, wait_reached


# Run by name from tests/manually/freethreading/failpoints.py: update it there on rename or move
@unittest.skipUnless(is_free_threaded(), "free-threaded builds only")
class TypeStateStreamTest(unittest.TestCase):

    @unittest.skipUnless(has_failpoint_hooks(), "needs the failpoint hooks of a debug build")
    def testFirstStreamFromTwoThreads(self):
        data = QByteArray()
        QDataStream(data, QIODevice.OpenModeFlag.WriteOnly).writeQVariant({1, 2})

        def read():
            return QDataStream(data, QIODevice.OpenModeFlag.ReadOnly).readQVariant()

        got = []
        assert Shiboken.armFailpoint("stream-helper-before-publish")
        reader = threading.Thread(target=lambda: got.append(read()))
        reader.start()
        assert wait_reached("stream-helper-before-publish")
        got.append(read())                  # builds and publishes its helper
        Shiboken.releaseFailpoint("stream-helper-before-publish")
        reader.join()
        gc.collect()
        helpers = sum(1 for o in gc.get_objects() if getattr(o, "__name__", None) == "_safe_loads")
        self.assertEqual(helpers, 1, "two stream helpers")


if __name__ == '__main__':
    if "--durations" not in sys.argv:
        sys.argv.extend(["--durations", "0"])
    unittest.main()

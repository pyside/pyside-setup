# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

import os
import sys
import sysconfig
import threading
import time
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths  # noqa: E402
init_test_paths(False)

from PySide6.QtCore import QCoreApplication  # noqa: E402
from PySide6.QtQml import QJSEngine, QJSValue  # noqa: E402


# Run by name from tests/manually/freethreading/failpoints.py: update it there on rename or move
@unittest.skipUnless(sysconfig.get_config_var("Py_GIL_DISABLED"), "free-threaded builds only")
class StateLockTest(unittest.TestCase):

    def test_container_keyword(self):
        '''A keyword list changed during QJSValue.call() is refused or taken whole.'''

        seconds = 3.0
        app = QCoreApplication([])  # noqa: F841
        engine = QJSEngine()
        func = engine.evaluate("(function() { var s = 0;"
                               " for (var i = 0; i < arguments.length; ++i) s += arguments[i];"
                               " return s; })")
        good = [QJSValue(1) for _ in range(20)]
        items = list(good)
        stop = threading.Event()

        def swap():
            bad = object()
            while not stop.is_set():
                items[:] = [bad] * len(good)
                items[:] = good

        swapper = threading.Thread(target=swap)
        swapper.start()
        wrong = 0
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            try:
                result = func.call(args=items)
            except (TypeError, ValueError):
                continue
            if result.toInt() != len(good):
                wrong += 1
        stop.set()
        swapper.join()
        self.assertEqual(wrong, 0, "a keyword list argument changed during the call")


if __name__ == '__main__':
    if "--durations" not in sys.argv:
        sys.argv.extend(["--durations", "0"])
    unittest.main()

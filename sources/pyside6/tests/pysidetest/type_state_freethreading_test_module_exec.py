# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

import importlib
import os
import sys
import threading
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths
init_test_paths(False)

from PySide6.QtCore import QAbstractEventDispatcher, QCoreApplication, QThread
from shiboken_freethreading_helper import is_free_threaded


# Run by name from tests/manually/freethreading/failpoints.py: update it there on rename or move
@unittest.skipUnless(is_free_threaded(), "free-threaded builds only")
class ModuleExecTest(unittest.TestCase):
    '''Module execs at once while names are looked up (a guard).'''

    def testParallelModuleExecs(self):
        app = QCoreApplication([])  # noqa: F841
        # Each depends on QtCore only, which is complete, so their execs overlap
        names = ["QtNetwork", "QtXml", "QtConcurrent", "QtDBus", "QtSerialPort", "QtTextToSpeech",
                 "QtPositioning", "QtBluetooth", "QtNfc", "QtSensors"]
        barrier = threading.Barrier(len(names) + 1)
        errors = []
        stop = threading.Event()

        def load(name):
            barrier.wait()
            try:
                importlib.import_module(f"PySide6.{name}")
            except ImportError:
                pass
            except BaseException as e:      # noqa: B036
                errors.append(f"{name}: {e}")

        def lookups():
            # A new thread's dispatcher class is not exposed: an unknown converter name
            barrier.wait()
            while not stop.is_set():
                t = QThread()
                t.start()
                QAbstractEventDispatcher.instance(t)
                t.quit()
                t.wait()

        loaders = [threading.Thread(target=load, args=(n,)) for n in names]
        looker = threading.Thread(target=lookups)
        for t in loaders + [looker]:
            t.start()
        for t in loaders:
            t.join()
        stop.set()
        looker.join()
        self.assertEqual(errors, [])


if __name__ == '__main__':
    if "--durations" not in sys.argv:
        sys.argv.extend(["--durations", "0"])
    unittest.main()

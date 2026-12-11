# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

'''State shared by all types, against a second thread.'''

import os
import sys
import sysconfig
import threading
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths  # noqa: E402
init_test_paths(False)

from PySide6.QtCore import QMetaType, QObject  # noqa: E402
from PySide6.QtQml import qmlRegisterSingletonType  # noqa: E402


# Run by name from tests/manually/freethreading/failpoints.py: update it there on rename or move
@unittest.skipUnless(sysconfig.get_config_var("Py_GIL_DISABLED"), "free-threaded builds only")
class TypeStateFreeThreadedTest(unittest.TestCase):

    def testMetaTypeReadDuringRegistration(self):
        '''Metatypes read during a QML registration keep their meta objects.'''
        count = 3000            # several rehashes of the hash
        names = []
        wrong = []
        stop = threading.Event()

        def reader():
            while not stop.is_set():
                for name in list(names):
                    mo = QMetaType.fromName(f"{name}*".encode()).metaObject()
                    if mo is None or mo.className() != name:
                        wrong.append(name)

        worker = threading.Thread(target=reader)
        worker.start()
        try:
            for i in range(count):
                name = f"TypeStateSingleton{i}"
                cls = type(name, (QObject,), {})
                qmlRegisterSingletonType(cls, "TypeStateTest", 1, 0, name)
                names.append(name)
        finally:
            stop.set()
            worker.join()
        self.assertEqual(wrong, [], "a metatype lost its meta object")


if __name__ == '__main__':
    if "--durations" not in sys.argv:
        sys.argv.extend(["--durations", "0"])
    unittest.main()

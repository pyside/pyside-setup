# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

import gc
import os
import sys
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths  # noqa: E402
init_test_paths(False)

from PySide6.QtStateMachine import QSignalTransition, QState  # noqa: E402


class StateListTest(unittest.TestCase):

    def testContainerArgumentKeptAsPassed(self):
        '''QState is a QObject. When set as part of the target states on a QSignalTransition,
           its deletion should be reflected in the list returned by QSignalTransition.
           A reference is kept on the list (C++ keeps the caller's list, not the copy).'''

        transition = QSignalTransition()
        states = [QState(), QState()]
        before = sys.getrefcount(states)
        transition.setTargetStates(states)
        self.assertEqual(sys.getrefcount(states) - before, 1)
        states.clear()
        gc.collect()
        self.assertEqual(transition.targetStates(), [])


if __name__ == '__main__':
    unittest.main()

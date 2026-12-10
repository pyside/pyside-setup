# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
# Qt-Security score:significant reason:build-tool
from __future__ import annotations

import sys
import tempfile
import unittest

from pathlib import Path

"""Tests for using metaobjectdump in-process, as pyside6-project does."""

_TOOLS_DIR = Path(__file__).resolve().parents[5] / "sources" / "pyside-tools"
sys.path.insert(0, str(_TOOLS_DIR))

import metaobjectdump  # noqa: E402
from metaobjectdump import VisitorContext, parse_file  # noqa: E402

FOO_SOURCE = """from PySide6.QtCore import QObject


class Foo(QObject):
    pass
"""

BAR_SOURCE = """class Bar(Foo):
    pass
"""


class TestVisitorContext(unittest.TestCase):
    """Test that a VisitorContext does not leak state."""

    def setUp(self):
        super().setUp()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        tmp = Path(self._tmp.name)
        self._a = tmp / "a.py"
        self._a.write_text(FOO_SOURCE)
        self._b = tmp / "b.py"
        self._b.write_text(BAR_SOURCE)

    @staticmethod
    def _bar_is_object(data: dict) -> bool:
        bar = [c for c in data["classes"] if c["className"] == "Bar"][0]
        return bar["object"]

    def testSeparateContextsDoNotShareClasses(self):
        before = list(metaobjectdump.QOBJECT_DERIVED)
        self.assertIsNotNone(parse_file(self._a, VisitorContext()))
        data = parse_file(self._b, VisitorContext())
        self.assertFalse(self._bar_is_object(data))
        self.assertEqual(metaobjectdump.QOBJECT_DERIVED, before)

    def testSharedContextResolvesBasesAcrossFiles(self):
        context = VisitorContext()
        self.assertIsNotNone(parse_file(self._a, context))
        data = parse_file(self._b, context)
        self.assertTrue(self._bar_is_object(data))


if __name__ == '__main__':
    unittest.main()

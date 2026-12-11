# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

'''The tests that tests/manually/freethreading/failpoints.py runs by name exist.'''

import re
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parents[1]
SAMPLES = TESTS.parents[1] / "shiboken6" / "tests" / "samplebinding"
DIRS = {"TESTS_DIR": TESTS, "SAMPLE_DIR": SAMPLES}
PATH = r'(\w+_DIR)((?: / "[\w.]+")+)'
CALL = re.compile(r'run_unittest\(' + PATH + r'(?:,\s*f?"([\w.{}]*)")?')
WRAPPER = re.compile(r'def (run_\w+)\(method: str\).*?run_unittest\('
                     + PATH + r',\s*f"(\w+)\.\{method\}"', re.S)


def calls(text):
    '''(path, "Class.method" or "") for each run_unittest() and wrapper call.'''
    for d, parts, name in CALL.findall(text):
        if "{" not in name:
            yield DIRS[d].joinpath(*re.findall(r'"([\w.]+)"', parts)), name
    for func, d, parts, cls in WRAPPER.findall(text):
        for method in re.findall(func + r'\("(\w+)"\)', text):
            yield DIRS[d].joinpath(*re.findall(r'"([\w.]+)"', parts)), f"{cls}.{method}"


class FailpointsNamesTest(unittest.TestCase):

    def testCalledTestsExist(self):
        text = (TESTS / "manually" / "freethreading" / "failpoints.py").read_text()
        found = list(calls(text))
        self.assertGreater(len(found), 40)
        for path, name in found:
            with self.subTest(path=path.name, name=name):
                self.assertTrue(path.is_file(), "no such file")
                cls, _, method = name.partition(".")
                source = path.read_text()
                if cls:
                    self.assertTrue(re.search(rf"\nclass {cls}\b", source), f"no class {cls}")
                if method:
                    self.assertTrue(re.search(rf"\n    def {method}\(", source),
                                    f"no method {method}")


if __name__ == '__main__':
    unittest.main()

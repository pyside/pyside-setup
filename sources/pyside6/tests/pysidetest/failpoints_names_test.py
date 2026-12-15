# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

'''The tests that tests/manually/freethreading/failpoints.py runs by name exist, and the defect
each of its counter-proofs expects is named in the test file it runs.'''

import ast
import re
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parents[1]
SAMPLES = TESTS.parents[1] / "shiboken6" / "tests" / "samplebinding"
DIRS = {"TESTS_DIR": TESTS, "SAMPLE_DIR": SAMPLES}
PATH = r'(\w+_DIR)((?: / "[\w.]+")+)'
CALL = re.compile(r'run_unittest\(' + PATH + r'(?:,\s*f?"([\w.{}]*)")?')
# Defects failpoints.py reports itself: a proof that accepts one needs no text
HARNESS = {"crash", "hang", "crashed"}
WRAPPER = re.compile(r'def (run_\w+)\(method: str\)(?:(?!\ndef ).)*?run_unittest\('
                     + PATH + r',\s*f"(\w+)\.\{method\}"', re.S)


def calls(text, part=None):
    '''(path, "Class.method" or "") for each run_unittest() and wrapper call in part.'''
    part = part or text
    for d, parts, name in CALL.findall(part):
        if "{" not in name:
            yield DIRS[d].joinpath(*re.findall(r'"([\w.]+)"', parts)), name
    for func, d, parts, cls in WRAPPER.findall(text):
        for method in re.findall(func + r'\("(\w+)"\)', part):
            yield DIRS[d].joinpath(*re.findall(r'"([\w.]+)"', parts)), f"{cls}.{method}"


def proofs(text):
    '''(case, defect texts, files its subject runs) for each counterproof() in failpoints.py.'''
    tree = ast.parse(text)
    table = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                 and getattr(n.targets[0], "id", "") == "TESTS")
    bodies = {n.name: ast.get_source_segment(text, n) for n in tree.body
              if isinstance(n, ast.FunctionDef)}
    subjects = {k.value: bodies.get(getattr(v.args[0], "id", "")) for k, v in
                zip(table.keys, table.values) if isinstance(v, ast.Call) and v.args}
    for call in ast.walk(table):
        if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "counterproof":
            args = dict(zip(("option", "test", "expect"), call.args))
            args.update((k.arg, k.value) for k in call.keywords)
            case = args["test"].value
            paths = {path for path, _ in calls(text, subjects[case])} if subjects[case] else set()
            for key in ("expect", "gil_expect"):
                if key in args:
                    expect = ast.literal_eval(args[key])
                    texts = {expect} if isinstance(expect, str) else set(expect)
                    yield case, set() if texts & HARNESS else texts, paths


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

    def testExpectedDefectsAreNamed(self):
        '''A counter-proof's defect text occurs in the test file its subject runs.'''
        text = (TESTS / "manually" / "freethreading" / "failpoints.py").read_text()
        found = [p for p in proofs(text) if p[1]]
        self.assertGreater(len(found), 40)
        for case, texts, paths in found:
            with self.subTest(case=case, defect=sorted(texts)):
                source = "".join(p.read_text() for p in paths if p.is_file())
                self.assertTrue(paths and any(t in source for t in texts),
                                f"no {sorted(texts)} in {sorted(p.name for p in paths)}")


if __name__ == '__main__':
    unittest.main()

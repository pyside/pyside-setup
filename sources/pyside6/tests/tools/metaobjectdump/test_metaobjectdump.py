# Copyright (C) 2022 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path

"""Test for pyside6-metaobjectdump.

The test prints commands to regenerate the base line."""


def msg_regenerate(cmd, baseline):
    cmd_str = " ".join(cmd)
    return (f"# Regenerate {baseline}\n"
            f"{cmd_str} > {baseline}")


@unittest.skipIf(sys.version_info < (3, 8), "Needs a recent ast module")
class TestMetaObjectDump(unittest.TestCase):
    """Test for the metaobjectdump tool. Compares the output of metaobjectdump.py for some
       example files."""

    def setUp(self):
        super().setUp()
        self.maxDiff = None
        self._dir = Path(__file__).parent.resolve()
        pyside_root = self._dir.parents[4]
        self._metaobjectdump_tool = pyside_root / "sources" / "pyside-tools" / "metaobjectdump.py"
        self._examples_dir = (pyside_root / "examples"
                              / "qml" / "tutorials" / "extending-qml-advanced")

        # Compile a list of examples (tuple [file, base line, command])
        examples = []
        for d in ["advanced2-Inheritance-and-coercion", "advanced3-Default-properties"]:
            example_dir = self._examples_dir / d
            examples.append(example_dir / "birthdayparty.py")
            examples.append(example_dir / "person.py")
        # Example with slot
        examples.append(self._examples_dir / "advanced6-Property-value-source"
                        / "happybirthdaysong.py")

        metaobjectdump_cmd_root = [sys.executable, os.fspath(self._metaobjectdump_tool), "-s"]
        self._examples = []
        for example in examples:
            name = example.parent.name
            # Simplify "advanced2-Inheritance-and-coercion" -> "inheritance"
            short_name = name.split("-")[1].lower()
            baseline_name = f"baseline_{short_name}_{example.stem}.json"
            baseline_path = self._dir / baseline_name
            cmd = metaobjectdump_cmd_root + [os.fspath(example)]
            self._examples.append((example, baseline_path, cmd))
            print(msg_regenerate(cmd, baseline_path))

        enums_sample = self._dir / "enumsample.py"
        enums_sample_baseline = self._dir / "baseline_enumsample.json"
        cmd = metaobjectdump_cmd_root + [os.fspath(enums_sample)]
        self._examples.append((enums_sample, enums_sample_baseline, cmd))
        print(msg_regenerate(cmd, enums_sample_baseline))

        property_sample = self._dir / "propertysample.py"
        property_sample_baseline = self._dir / "baseline_propertysample.json"
        cmd = metaobjectdump_cmd_root + [os.fspath(property_sample)]
        self._examples.append((property_sample, property_sample_baseline, cmd))
        print(msg_regenerate(cmd, property_sample_baseline))

    def testMetaObjectDump(self):
        self.assertTrue(self._examples_dir.is_dir())
        self.assertTrue(self._metaobjectdump_tool.is_file())

        for example, baseline, cmd in self._examples:
            self.assertTrue(example.is_file())
            self.assertTrue(baseline.is_file())
            baseline_data = baseline.read_text()

            popen = subprocess.Popen(cmd, stdout=subprocess.PIPE, universal_newlines=True)
            actual = popen.communicate()[0]
            self.assertEqual(popen.returncode, 0)
            self.assertEqual(baseline_data, actual, example.name + " / " + baseline.name)

    def testImportedQObjectBase(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_dir = Path(temp_dir)
            (source_dir / "base.py").write_text(
                "from PySide6.QtCore import QObject\n\n"
                "class Base(QObject):\n"
                "    pass\n",
                encoding="utf-8",
            )
            child = source_dir / "child.py"
            child.write_text(
                "from base import Base\n"
                "from PySide6.QtQml import QmlElement\n\n"
                "from PySide6.QtQmlFeatures import auto_properties, computed\n\n"
                "@QmlElement\n"
                "@auto_properties\n"
                "class Child(Base):\n"
                "    def __init__(self):\n"
                "        super().__init__()\n"
                "        self.count = 0\n\n"
                "    @computed('count')\n"
                "    def doubled(self) -> int:\n"
                "        return self.count * 2\n",
                encoding="utf-8",
            )
            cmd = [sys.executable, os.fspath(self._metaobjectdump_tool),
                   "-c", "-s", os.fspath(child)]
            stdout = subprocess.check_output(cmd, text=True)
            classes = json.loads(stdout)[0]["classes"]
            self.assertTrue(classes[0]["object"])
            self.assertEqual([prop["name"] for prop in classes[0]["properties"]],
                             ["count", "doubled"])


if __name__ == '__main__':
    unittest.main()

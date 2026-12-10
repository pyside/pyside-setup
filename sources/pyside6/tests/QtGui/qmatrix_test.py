# Copyright (C) 2022 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
from __future__ import annotations

import os
import sys
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths
init_test_paths(False)

from PySide6.QtGui import (
    QMatrix2x2,
    QMatrix2x3,
    QMatrix2x4,
    QMatrix3x2,
    QMatrix3x3,
    QMatrix3x4,
    QMatrix4x2,
    QMatrix4x3,
    QMatrix4x4,
    QVector4D,
)


# Helper function to create sequential data for a matrix
def sequential_values(rows: int, cols: int) -> list[float]:
    return [float(i + 1) for i in range(rows * cols)]


class TestQMatrixIndexing(unittest.TestCase):

    def setUp(self):
        # Matrix types
        self.matrices = [
            (QMatrix2x2(sequential_values(2, 2)), 2, 2),
            (QMatrix2x3(sequential_values(2, 3)), 3, 2),
            (QMatrix2x4(sequential_values(2, 4)), 4, 2),
            (QMatrix3x2(sequential_values(3, 2)), 2, 3),
            (QMatrix3x3(sequential_values(3, 3)), 3, 3),
            (QMatrix3x4(sequential_values(3, 4)), 4, 3),
            (QMatrix4x2(sequential_values(4, 2)), 2, 4),
            (QMatrix4x3(sequential_values(4, 3)), 3, 4),
            (QMatrix4x4(sequential_values(4, 4)), 4, 4),
        ]

    def test_getitem(self):
        """Test [row, col] indexing for all matrix types."""
        for m, rows, cols in self.matrices:
            v = 1.0
            for x in range(rows):
                for y in range(cols):
                    self.assertEqual(m[x, y], v)
                    v += 1.0

    def test_callable_operator(self):
        """Test operator()(row, col) for all QMatrix types."""
        for m, rows, cols in self.matrices:
            v = 1.0
            for x in range(rows):
                for y in range(cols):
                    self.assertEqual(m(x, y), v)
                    v += 1.0


class TestQMatrix4x4QVector4DOperators(unittest.TestCase):
    """QMatrix4x4 * QVector4D and QVector4D * QMatrix4x4 (PYSIDE-3051)."""

    def setUp(self):
        # A matrix and a vector for which the two directions give different results
        self.matrix = QMatrix4x4()
        self.matrix.translate(1, 2, 3)
        self.vector = QVector4D(1, 2, 3, 1)

    def test_matrix_times_vector(self):
        # matrix * vector: the matrix is applied to the column vector
        result = self.matrix * self.vector
        self.assertEqual(result, QVector4D(2, 4, 6, 1))
        self.assertEqual(result, self.matrix.map(self.vector))

    def test_vector_times_matrix(self):
        # vector * matrix: the row vector is multiplied by the matrix
        result = self.vector * self.matrix
        self.assertEqual(result, QVector4D(1, 2, 3, 15))
        self.assertEqual(result, self.matrix.transposed().map(self.vector))

    def test_directions_differ(self):
        self.assertNotEqual(self.matrix * self.vector, self.vector * self.matrix)

    def test_unsupported_operand(self):
        # Neither operand knows the other one: Python raises TypeError
        with self.assertRaises(TypeError):
            self.matrix * object()
        with self.assertRaises(TypeError):
            object() * self.matrix
        with self.assertRaises(TypeError):
            self.vector * object()
        with self.assertRaises(TypeError):
            object() * self.vector


if __name__ == "__main__":
    unittest.main()

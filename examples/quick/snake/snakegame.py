# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause
from __future__ import annotations

import random

from PySide6.QtCore import QObject, QPoint, QSettings, QTimer, Slot
from PySide6.QtQml import QmlElement
from PySide6.QtQmlFeatures import Change, auto_properties, computed, watch

QML_IMPORT_NAME = "Snake"
QML_IMPORT_MAJOR_VERSION = 1

COLUMNS = 15
ROWS = 15
START_INTERVAL = 300  # milliseconds per step
MIN_INTERVAL = 80
DIRECTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


# @auto_properties makes the attributes assigned in __init__ properties with change signals,
# so QML can bind to them. They must be replaced with a new value to notify QML (the snake
# is a new list in every step).
@QmlElement
@auto_properties
class SnakeGame(QObject):
    """The game logic of Snake. QML only draws the state and sends directions."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._settings = QSettings()
        self.columns = COLUMNS
        self.rows = ROWS
        self.snake = []  # QPoints, head first
        self.food = QPoint()
        self.score = 0
        self.best = self._settings.value("best", 0, type=int)
        self.over = False
        self.paused = False
        self.playing = False
        self.restart()

    @computed("snake")
    def won(self) -> bool:  # the snake fills the whole board
        return len(self.snake) == COLUMNS * ROWS

    @watch("best")
    def save_best(self, change: Change):
        self._settings.setValue("best", change.new)

    @Slot()
    def restart(self):
        self._timer.stop()
        middle = ROWS // 2
        self.snake = [QPoint(COLUMNS // 2 - i, middle) for i in range(3)]
        self._heading = (1, 0)
        self._next = (1, 0)
        self.score = 0
        self.over = False
        self.paused = False
        self.playing = False
        self._place_food()

    @Slot()
    def togglePause(self):
        if self.paused:
            self.paused = False
            self.playing = True
            self._timer.start()  # continues with the current speed
        elif self.playing:
            self.paused = True
            self.playing = False
            self._timer.stop()

    @Slot(str)
    def turn(self, direction):
        if self.over or self.paused:
            return
        dx, dy = DIRECTIONS[direction]
        # The snake cannot reverse into itself
        if (dx, dy) != (-self._heading[0], -self._heading[1]):
            self._next = (dx, dy)
        if not self.playing:
            self.playing = True
            self._timer.start(START_INTERVAL)

    def _place_food(self):
        free = [QPoint(x, y) for x in range(COLUMNS) for y in range(ROWS)
                if QPoint(x, y) not in self.snake]
        self.food = random.choice(free)

    def _game_over(self):
        self._timer.stop()
        self.playing = False
        self.over = True
        self.best = max(self.best, self.score)

    def _step(self):
        self._heading = self._next
        # The snake passes through the walls and comes out on the opposite side
        head = QPoint((self.snake[0].x() + self._heading[0]) % COLUMNS,
                      (self.snake[0].y() + self._heading[1]) % ROWS)
        eats = head == self.food
        body = self.snake if eats else self.snake[:-1]  # the tail moves away
        if head in body:
            self._game_over()
        elif eats:
            self.snake = [head] + self.snake
            self.score += 1
            self._timer.setInterval(max(MIN_INTERVAL, START_INTERVAL - 8 * self.score))
            if self.won:
                self._game_over()
            else:
                self._place_food()
        else:
            self.snake = [head] + self.snake[:-1]

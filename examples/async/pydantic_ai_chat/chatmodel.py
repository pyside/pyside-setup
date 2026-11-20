# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause
from __future__ import annotations

import asyncio
from dataclasses import dataclass

from pydantic_ai.messages import ModelMessage
from PySide6.QtCore import QAbstractListModel, QModelIndex, Property, Qt, Signal, Slot
from PySide6.QtQml import QmlElement

from agent import create_agent

QML_IMPORT_NAME = "PydanticAIChat"
QML_IMPORT_MAJOR_VERSION = 1


@dataclass
class Message:
    text: str
    from_user: bool
    is_error: bool = False


@QmlElement
class ChatModel(QAbstractListModel):
    """The chat messages as a list model, filled while an answer streams in."""

    TextRole = Qt.ItemDataRole.UserRole + 1
    FromUserRole = Qt.ItemDataRole.UserRole + 2
    IsErrorRole = Qt.ItemDataRole.UserRole + 3

    busyChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._messages: list[Message] = []
        self._agent = create_agent()
        self._history: list[ModelMessage] = []
        self._task: asyncio.Task | None = None

    def roleNames(self):
        return {ChatModel.TextRole: b"text",
                ChatModel.FromUserRole: b"fromUser",
                ChatModel.IsErrorRole: b"isError"}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self._messages)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        message = self._messages[index.row()]
        if role == ChatModel.TextRole:
            return message.text
        if role == ChatModel.FromUserRole:
            return message.from_user
        if role == ChatModel.IsErrorRole:
            return message.is_error
        return None

    @Property(bool, notify=busyChanged)
    def busy(self):
        return self._task is not None

    @Slot(str)
    def send(self, prompt: str):
        prompt = prompt.strip()
        if not prompt or self.busy:
            return
        self._append_message(Message(prompt, from_user=True))
        self._append_message(Message("", from_user=False))
        self._task = asyncio.ensure_future(self._run(prompt))
        self.busyChanged.emit()

    @Slot()
    def cancel(self):
        if self._task is not None:
            self._task.cancel()

    async def _run(self, prompt: str):
        try:
            async with self._agent.run_stream(prompt, message_history=self._history) as result:
                async for chunk in result.stream_text(delta=True, debounce_by=None):
                    self._update_answer(chunk)
                self._history = result.all_messages()
        except asyncio.CancelledError:
            self._update_answer(self.tr(" [stopped]"))
            raise
        except Exception as error:
            self._set_answer_error(str(error))
        finally:
            self._task = None
            self.busyChanged.emit()

    def _append_message(self, message: Message):
        row = len(self._messages)
        self.beginInsertRows(QModelIndex(), row, row)
        self._messages.append(message)
        self.endInsertRows()

    def _update_answer(self, text: str):
        self._messages[-1].text += text
        index = self.index(len(self._messages) - 1)
        self.dataChanged.emit(index, index, [ChatModel.TextRole])

    def _set_answer_error(self, text: str):
        message = self._messages[-1]
        message.text = text
        message.is_error = True
        index = self.index(len(self._messages) - 1)
        self.dataChanged.emit(index, index, [ChatModel.TextRole, ChatModel.IsErrorRole])

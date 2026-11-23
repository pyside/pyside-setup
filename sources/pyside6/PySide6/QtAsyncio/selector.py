# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
# Qt-Security score:significant reason:default
from __future__ import annotations

from PySide6.QtCore import QSocketNotifier

import collections.abc
import selectors


class _SelectorMapping(collections.abc.Mapping):
    """
    A read-only view of the registered keys. As with the standard
    selectors, a key can be looked up by file object or by file
    descriptor, because asyncio passes both to add_reader() and friends.
    """

    def __init__(self, fd_to_key: dict[int, selectors.SelectorKey]) -> None:
        self._fd_to_key = fd_to_key

    def __len__(self) -> int:
        return len(self._fd_to_key)

    def __iter__(self):
        return iter(self._fd_to_key)

    def __getitem__(self, fileobj) -> selectors.SelectorKey:
        try:
            return self._fd_to_key[selectors._fileobj_to_fd(fileobj)]
        except (KeyError, ValueError):
            raise KeyError(f"{fileobj!r} is not registered") from None


class QAsyncioSelector(selectors.BaseSelector):
    """A selector that reports file descriptor readiness through Qt."""

    def __init__(self) -> None:
        self._fd_to_key: dict[int, selectors.SelectorKey] = {}
        self._map = _SelectorMapping(self._fd_to_key)
        self._notifiers: dict[tuple[int, int], QSocketNotifier] = {}
        self._closed = False

    def register(self, fileobj, events, data=None) -> selectors.SelectorKey:
        self._check_closed()
        events = self._validate_events(events)
        fd = selectors._fileobj_to_fd(fileobj)
        if fd in self._fd_to_key:
            raise KeyError(f"{fileobj!r} is already registered")

        key = selectors.SelectorKey(fileobj, fd, events, data)
        self._fd_to_key[fd] = key
        try:
            self._update_notifiers(key)
        except BaseException:
            del self._fd_to_key[fd]
            raise
        return key

    def unregister(self, fileobj) -> selectors.SelectorKey:
        self._check_closed()
        fd = selectors._fileobj_to_fd(fileobj)
        key = self._fd_to_key.pop(fd)
        self._remove_notifier(fd, selectors.EVENT_READ)
        self._remove_notifier(fd, selectors.EVENT_WRITE)
        return key

    def modify(self, fileobj, events, data=None) -> selectors.SelectorKey:
        self._check_closed()
        events = self._validate_events(events)
        fd = selectors._fileobj_to_fd(fileobj)
        old_key = self._fd_to_key[fd]
        key = selectors.SelectorKey(fileobj, fd, events, data)
        self._fd_to_key[fd] = key
        try:
            self._update_notifiers(key)
        except BaseException:
            self._fd_to_key[fd] = old_key
            raise
        return key

    def select(self, timeout=None):
        raise NotImplementedError("QAsyncioSelector is driven by QSocketNotifier")

    def close(self) -> None:
        if self._closed:
            return
        for notifier in self._notifiers.values():
            notifier.setEnabled(False)
            notifier.deleteLater()
        self._notifiers.clear()
        self._fd_to_key.clear()
        self._closed = True

    def get_map(self):
        return self._map

    def get_key(self, fileobj):
        self._check_closed()
        return self._fd_to_key[selectors._fileobj_to_fd(fileobj)]

    def _notify(self, fd: int, event: int, notifier: QSocketNotifier) -> None:
        if self._notifiers.get((fd, event)) is not notifier:
            return

        key = self._fd_to_key.get(fd)
        if key is None:
            return

        reader, writer = key.data
        handle = reader if event == selectors.EVENT_READ else writer
        if handle is None:
            self._remove_event(fd, event)
        elif handle._cancelled:
            self._remove_event(fd, event)
        else:
            handle._run()

    def _update_notifiers(self, key: selectors.SelectorKey) -> None:
        if key.events & selectors.EVENT_READ:
            self._add_notifier(key.fd, selectors.EVENT_READ)
        else:
            self._remove_notifier(key.fd, selectors.EVENT_READ)

        if key.events & selectors.EVENT_WRITE:
            self._add_notifier(key.fd, selectors.EVENT_WRITE)
        else:
            self._remove_notifier(key.fd, selectors.EVENT_WRITE)

    def _add_notifier(self, fd: int, event: int) -> None:
        notifier_id = (fd, event)
        if notifier_id in self._notifiers:
            return

        notifier_type = (QSocketNotifier.Type.Read
                         if event == selectors.EVENT_READ
                         else QSocketNotifier.Type.Write)
        notifier = QSocketNotifier(fd, notifier_type)
        self._notifiers[notifier_id] = notifier
        notifier.activated.connect(
            lambda *args, fd=fd, event=event, notifier=notifier:
            self._notify(fd, event, notifier))

    def _remove_notifier(self, fd: int, event: int) -> None:
        notifier = self._notifiers.pop((fd, event), None)
        if notifier is not None:
            notifier.setEnabled(False)
            notifier.deleteLater()

    def _remove_event(self, fd: int, event: int) -> None:
        key = self._fd_to_key.get(fd)
        if key is None:
            return

        reader, writer = key.data
        if event == selectors.EVENT_READ:
            reader = None
        else:
            writer = None

        events = key.events & ~event
        if events:
            self.modify(fd, events, (reader, writer))
        else:
            self.unregister(fd)

    @staticmethod
    def _validate_events(events: int) -> int:
        valid_events = selectors.EVENT_READ | selectors.EVENT_WRITE
        if not isinstance(events, int) or not events or events & ~valid_events:
            raise ValueError(f"Invalid events: {events!r}")
        return events

    def _check_closed(self) -> None:
        if self._closed:
            raise RuntimeError("Selector is closed")

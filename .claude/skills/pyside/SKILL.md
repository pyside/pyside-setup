---
name: pyside
description: Use when writing, reviewing or debugging PySide6 code, answering PySide6 API questions, using Qt enums and flags, signals and slots, Qt properties or the __feature__ switches snake_case and true_property in Python, or driving QML from Python.
---

# PySide6

PySide6 is Qt for Python. Check the installed version with
`PySide6.__version__` and prefer Qt 6 APIs.

Before relying on memory, check the installed package (`help()`,
`dir()`) and the online docs at https://doc.qt.io/qtforpython-6/.

## Rules for all PySide6 code

- Import from `PySide6`, never `PyQt5`, `PyQt6` or `PySide2`. Use
  `Signal`, `Slot` and `Property`, not the `pyqt` names.
- Declare `Signal` and `Property` as class attributes of a
  `QObject` subclass, and call `super().__init__()`.
- Keep a reference (or a Qt parent) for every top-level window and
  every object whose method is connected to a signal. Otherwise
  Python deletes it and nothing happens.
- Fix code that fails. Do not rewrite working code, such as
  `Qt.AlignCenter`, only to match a preferred style.

## Reference files

Read the file that matches the request.

| Request | File |
|---|---|
| Declaring, emitting or connecting signals; slots; lambda or `partial` receivers; signals across threads; Python methods called from QML | `references/signals-slots.md` |
| Qt enums and flags; comparing or converting them to `int`; `AttributeError` on an enum name | `references/enums-flags.md` |
| `from __feature__ import snake_case` or `true_property` | `references/feature-switches.md` |
| Reactive or observable Python properties, watching property changes, computed or derived values, hand-written Property/Signal boilerplate, creating or driving QML components from Python (`load_qml_component`) | `references/qt-qml-features.md` |

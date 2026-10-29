# Enums and flags

Verified on PySide6 6.12.0.

All Qt enums are Python `enum` classes. Enums inside a class accept
the old short names through "forgiveness mode"; module-level enums
do not.

## Short names inside a class work

These run correctly. Do not report them as bugs or rewrite them in
bulk:

```python
label.setAlignment(Qt.AlignCenter)
painter.setRenderHint(QPainter.Antialiasing)
flags = Qt.ItemFlags()
```

Prefer the scoped form in new code, because the `.pyi` stubs and
autocompletion only know it:

```python
label.setAlignment(Qt.AlignmentFlag.AlignCenter)
flags = Qt.ItemFlag(0)
```

## Module-level enums need the enum name

```python
# Wrong - ImportError: cannot import name 'QtDebugMsg'
from PySide6.QtCore import QtDebugMsg
# Wrong - AttributeError: module 'PySide6.QtCore' has no
# attribute 'QtWarningMsg'
if msg_type == QtCore.QtWarningMsg: ...

# Right
from PySide6.QtCore import QtMsgType
if msg_type == QtMsgType.QtWarningMsg: ...
```

## Some enums are not int

Some Qt enums are `IntEnum`, others are plain `Enum`. A plain `Enum`
never equals an `int`, so the comparison is silently `False`, and
`int()` raises `TypeError`.

| Plain `Enum` (not int) | `IntEnum` |
|---|---|
| `Qt.CheckState`, `Qt.Orientation`, `Qt.MouseButton`, `Qt.GlobalColor` | `Qt.AlignmentFlag`, `Qt.ItemDataRole`, `Qt.Key`, `QDialog.DialogCode`, `QMessageBox.StandardButton`, `QEvent.Type` |

Do not rely on the table for other enums. Check with
`isinstance(Qt.CheckState.Checked, int)`, or avoid mixing ints and
enums:

```python
# Wrong - always False
if value == Qt.Checked: ...
n = int(Qt.GlobalColor.red)   # TypeError

# Right
if Qt.CheckState(value) == Qt.CheckState.Checked: ...
n = Qt.GlobalColor.red.value
```

The common case is `QCheckBox.stateChanged`, which passes an `int`:

```python
# Wrong - never true
box.stateChanged.connect(
    lambda s: self.apply() if s == Qt.Checked else None)

# Right - checkStateChanged passes a Qt.CheckState
box.checkStateChanged.connect(
    lambda s: self.apply() if s == Qt.CheckState.Checked else None)
```

## Flags

Combine with `|`, test with `&` or `in`:

```python
align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
if Qt.AlignmentFlag.AlignTop in align: ...
none = Qt.AlignmentFlag(0)
```

# __feature__: snake_case and true_property

Verified on PySide6 6.12.0.

`from __feature__ import ...` changes the Qt API for the current
module only. Other modules keep the normal camelCase API unless they
import the feature too.

## Import after PySide6

```python
# Wrong - ModuleNotFoundError: No module named '__feature__'
from __feature__ import snake_case
from PySide6.QtWidgets import QLabel

# Right
from PySide6.QtWidgets import QLabel
from __feature__ import snake_case
```

## snake_case removes the camelCase names

```python
from __feature__ import snake_case
label.setText("hi")    # AttributeError: ... has no attribute 'setText'
label.set_text("hi")   # Right
```

Which override Qt calls depends on the module whose Python code
entered Qt, not on the module that defines the class. From a
snake_case module only `resize_event` is found; from any other
module (a test, a proxy model set up elsewhere, a timer lambda)
only `resizeEvent` is found. The other one is silently skipped:
the event is lost, or a model shows 0 rows. Define both names:

```python
from __feature__ import snake_case

class Model(QAbstractListModel):
    def row_count(self, parent=QModelIndex()):
        return len(self.rows)
    rowCount = row_count               # Right - found from any caller

class View(QWidget):
    def resize_event(self, event):
        ...
    resizeEvent = resize_event
```

Signals keep their camelCase names:

```python
box.state_changed.connect(f)   # AttributeError
box.stateChanged.connect(f)    # Right
```

Names you define yourself (slots, signals, properties) are not
renamed.

## true_property turns accessors into attributes

Getters become attributes. Setters and `is` getters are removed.

```python
from __feature__ import true_property

label.text()            # TypeError: 'str' object is not callable
label.setText("hi")     # TypeError
label.isVisible()       # AttributeError
widget.size()           # TypeError: ... object is not callable

label.text = "hi"       # Right
visible = label.visible
size = widget.size
```

Only Qt properties are converted. Other methods, such as
`resize()` and `move()`, stay callable.

With both features, attribute names are snake_case:

```python
from __feature__ import snake_case, true_property
widget.minimum_width = 100            # Right
widget.set_minimum_width(100)         # AttributeError
```

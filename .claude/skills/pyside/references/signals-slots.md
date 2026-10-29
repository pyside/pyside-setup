# Signals and slots

Verified on PySide6 6.12.0.

## Declaring

A `Signal` or `Property` is only real as a class attribute of a
`QObject` subclass whose `__init__` calls `super().__init__()`.

```python
# Wrong - AttributeError: 'PySide6.QtCore.Signal' object has no
# attribute 'connect'. Same for a non-QObject class.
class Model(QObject):
    def __init__(self):
        super().__init__()
        self.changed = Signal(int)

# Wrong - RuntimeError: Signal source has been deleted
class Model(QObject):
    changed = Signal(int)
    def __init__(self):
        pass

# Right
class Model(QObject):
    changed = Signal(int)
    def __init__(self, parent=None):
        super().__init__(parent)
```

`Model.changed.emit()` on the class also raises `AttributeError`;
emit on the instance. A `Property` created in `__init__` is not in
the meta-object, so QML cannot see it.

## Emitting

A wrong argument type does not raise. It prints `Cannot copy-convert
... to C++.` and the slot gets a default value.

| Emit | Slot receives |
|---|---|
| `Signal(int).emit("x")` | `0` |
| `Signal(int).emit(1.7)` | `1` |
| `Signal(dict).emit({1: 2})` | `{}` (keys that are not `str` are dropped) |
| `Signal((int,), (str,)).emit("s")` | `0` (the first overload is used) |

```python
# Right - any Python object, passed through unchanged
data_ready = Signal(object)
# Right - pick the overload
self.speak[str].emit("s")
```

`Signal(int)` is a 32-bit C++ int; larger values overflow. Use
`Signal(object)` for big integers.

## Lambdas and partial

`clicked` passes `checked`, which overwrites the first default
argument:

```python
# Wrong - every slot gets False
for i in range(3):
    buttons[i].clicked.connect(lambda i=i: self.select(i))
# Right
for i in range(3):
    buttons[i].clicked.connect(lambda checked=False, i=i: self.select(i))
# Right
for i in range(3):
    buttons[i].clicked.connect(functools.partial(self.select, i))
```

Without a default argument, `lambda: self.select(i)` sees the last
`i` for every button.

## Lifetime

A connection does not keep the receiver alive. Nothing is called and
nothing is printed.

```python
# Wrong - Handler() is garbage collected, slot never runs
self.button.clicked.connect(Handler().on_click)
# Right
self.handler = Handler()
self.button.clicked.connect(self.handler.on_click)
```

The same applies to a top-level window created in a function without
a reference or a parent: it disappears at once.

To disconnect a lambda, keep the lambda object. Disconnecting
something not connected returns `False` with `RuntimeWarning: Failed
to disconnect`.

## Threads

A lambda runs in the thread of the sender object. A method of a
`QObject` runs in the thread that object lives in.

```python
worker.moveToThread(thread)
# Wrong - runs in the worker thread; touching widgets can crash
worker.finished.connect(lambda: self.label.setText("done"))
# Right - self lives in the GUI thread
worker.finished.connect(self.on_finished)
```

`worker.done.connect(thread.quit)` is queued to the thread that owns
`thread`, usually the main thread. If the main thread then blocks in
`thread.wait()` without running an event loop, `quit()` never runs:
`wait()` hangs or times out, then `QThread: Destroyed while thread
'' is still running`. `quit()` is thread-safe, so connect it directly:

```python
worker.done.connect(thread.quit, Qt.ConnectionType.DirectConnection)
```

## Slots

Methods called from QML or `QMetaObject.invokeMethod` need `@Slot`.
Without it QML raises `TypeError: Property 'name' of object ... is
not a function`, and `invokeMethod` returns `False` with `No such
method`. There is no
`Q_INVOKABLE`; return values use `result=`:

```python
@Slot(float, result=int)
def to_int(self, value):
    return int(value)
```

A slot may take fewer arguments than the signal. A slot that needs
more gets a `TypeError` printed at emit time, not raised to the
caller. An exception inside any slot is printed, does not reach
`emit()`, and the remaining slots still run.

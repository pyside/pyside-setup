# PySide6 QtQmlFeatures

## Overview

PySide6 6.12 ships `PySide6.QtQmlFeatures`. It exists to replace
hand-written `Property` / `Signal` / notify boilerplate and manual
change watchers. It also loads QML components so Python code can
create and drive them without QML glue code. Check it BEFORE writing
any of those by hand.

It is a technical preview. Its API can change between releases, so
do not rely on remembered usage. Look it up every time, and tell the
user the module is a technical preview.

## When to use

- QObject subclass whose Python attributes should also be Qt properties
- Code that must react when a property changes
- Values derived from other properties that must stay up to date
- A Python backend object whose properties QML reads or binds to
- Python code that must instantiate a `.qml` file or a QML module
  type and read, write, connect or call its members

## When NOT to use

- PySide6 older than 6.12 (check `PySide6.__version__`)
- The project forbids preview APIs
- Models that need `QAbstractItemModel`-style rows and columns

## How to find current usage

Each public name has a short docstring. It says what the name does,
not how to use it. The reference page below has the full usage.

1. Read the module reference in full. It covers every public name:
   https://doc.qt.io/qtforpython-6/PySide6/QtQmlFeatures/index.html
2. Inspect the installed package. It is the source of truth for the
   version in use:
   - `python -c "import PySide6.QtQmlFeatures as m; print(dir(m))"`
   - `help(m.<name>)` for the one-line summary of a name
   - Read `QtQmlFeatures.pyi` next to the `QtQmlFeatures` extension
     module in the `PySide6` package directory. It has signatures
     only, not behavior.
3. Tutorial for behavior and ordering rules, including how the
   decorators combine with `QmlElement`. Read that section before
   writing the class:
   https://doc.qt.io/qtforpython-6/tutorials/reactiveproperties/reactiveproperties.html

The tutorial page is mostly navigation, and WebFetch may return only
that. Use `curl` and strip the HTML to text instead.

If the docs and the installed `.pyi` disagree, trust the installed
version. Before building on the API, run a small script that
exercises the names you plan to use. Confirm that change
notifications fire, that `metaObject()` lists the properties with
notify signals, and that loaded QML components behave as expected.

# Signalmanager

## Description

The namespace `PySide::SignalManager` in *sources/pyside6/libpyside* takes care
of routing Qt signals to the receivers (files *signalmanager.cpp*,
*qobjectconnect.cpp*, *dynamicslot.cpp*, *pysideqslotobject_p.cpp*,
*pysidesignal.cpp*).

There are several kinds of receivers:
- Slots of C++ classes
- Slots of `QObject`-derived classes declared in Python using `@Slot`
- Functions of `QObject`-derived classes declared in Python. They will
  be turned into proper slots at runtime using the private Qt class
  `QMetaObjectBuilder`. This causes a warning to be emitted,
  visible when activating the logging category `qt.pyside.libpyside`.
- Methods of non-`QObject`-derived classes
- Other callables (free functions, lambdas, partially bound functions)

Proper Qt connections where `QObject.disconnect()`, `QObject.sender()` and
`QObject.connectNotify()` work are desirable also for receivers that are not
`QObject`s. This is achieved by connecting to a Python callable using a
class derived from `QtPrivate::QSlotObjectBase` (`PySideQSlotObject`), which is
passed to `QObjectPrivate::connect(QObject*,int,QtPrivate::QSlotObjectBase*)`.
`PySideQSlotObject` holds a `DynamicSlot` (*dynamicslot.cpp*) that calls the
Python receiver. There are different kinds of `DynamicSlot`, depending on the
type of the callable:
- `CallbackDynamicSlot` for functions and other callables. It keeps a reference
  on the callable.
- `MethodDynamicSlot` for methods of non-`QObject`-derived classes (see below).

For each of these connections, `Signalmanager` keeps a hash from the
connection parameters (sender, signal index, receiver object and method) to the
`QMetaObject::Connection`. It is needed for the following tasks:
- Disconnecting: the `QMetaObject::Connection` is found by the parameters.
- Tracking the lifetime of the sender: the entries are removed on
  `QObject::destroyed()`.
- Tracking the lifetime of the receiver (see below).

Normally, a reference should be kept on the receiver callable. However, in the
case of a method of a non-`QObject`-derived class, the connection should be
automatically severed when the instance is deleted. The callable passed in this
case (`signal.connect(foo.slot)`) is a partially bound function which has the
`self` parameter. It is decomposed into the `self` parameter and the method. A
reference is kept on the method. A weak reference with destruction callback is
kept for `self`.

Connections to `QObject`-derived receivers with an existing slot use
`QMetaObject::connect(QObject*,int,QObject*,int)` based on meta method indexes.

## Issues

- [Receiver Leak PYSIDE-1057](https://qt-project.atlassian.net/browse/PYSIDE-1057)
- [Partial function receiver Leak PYSIDE-2793](https://qt-project.atlassian.net/browse/PYSIDE-2793)
- Various issues related to threading and object deletion, solved by workarounds
  ([PYSIDE-2646](https://qt-project.atlassian.net/browse/PYSIDE-2646))
- Complicated code, hard to maintain

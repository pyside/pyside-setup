.. _developer-qtasyncio:

QtAsyncio developer notes
=========================

QtAsyncio is a module that provides integration between Qt and Python's
`asyncio`_ module. It allows you to run `asyncio` event loops in a Qt
application, and to use Qt APIs from `asyncio` coroutines.

.. _asyncio: https://docs.python.org/3/library/asyncio.html

As a pure Python module that integrates deeply with another Python
module, developing for QtAsyncio has some interesting aspects that
differ from other parts of Qt for Python.

QtAsyncio vs asyncio
--------------------

QtAsyncio has an interesting property from a developer perspective. As
one of its purposes is to be a transparent replacement to asyncio's own
event loop, for any given code that uses asyncio APIs, QtAsyncio will
(or should!) behave identically to asyncio. (Note that the reverse does
not apply if we also have Qt code). This is especially handy when
debugging, as one can run the asyncio code to compare and to check the
expected behavior. It also helps to debug both QtAsyncio and asyncio
step by step and compare the program flow to find where QtAsyncio might
go wrong (as far as their code differences allow). Often, one will also
be able to implement a unit test by asserting that QtAsyncio's output is
identical to asyncio's. Note that Qt does not guarantee the order of
execution for timers with a delay greater than 0 ms.

Client-side networking
----------------------

QtAsyncio uses ``asyncio.selector_events.BaseSelectorEventLoop`` for
client-side networking. ``QAsyncioSelector`` connects the selector API to
Qt's ``QSocketNotifier``. A notifier exists for each watched file descriptor
and direction. This lets asyncio provide its own transports and socket
coroutines without replacing their implementation.

The selector notifiers must be created in the thread that owns the Qt event
loop. Like the regular asyncio selector APIs, ``add_reader()`` and
``add_writer()`` are not thread-safe.

QtAsyncio does not run asyncio's ``_run_once()``. When a notifier signals
readiness, QtAsyncio therefore runs the stored asyncio handle immediately
in that Qt callback. Removing a reader or writer disables the notifier
before it is scheduled for deletion. This is important when the same file
descriptor number is reused.

The current network support is limited to client-side TCP connections and
TCP socket coroutines. Network servers, TLS setup on the event loop, UDP,
Unix sockets, pipes, subprocesses, signal handlers, and ``sendfile`` remain
unsupported.

The step function
-----------------

When debugging, a significant amount of time will likely be spent inside
the ``_step`` method of the ``QAsyncioTask`` class, as it is called
often and it is where coroutines are executed. You will find that it is
similar to asyncio's equivalent method, but with some differences. Read
the in-line comments carefully. Some variables and associated lines of
code might seem innocuous or even unnecessary, but provide important bug
fixes.

Keeping QtAsyncio in sync with asyncio
--------------------------------------

QtAsyncio implements `asyncio's API <https://docs.python.org/3/library/asyncio.html>`_,
which can change with new releases. As it is part of the standard
library, this lines up with new Python versions. It is therefore good
practice to check whether the API has changed for every new Python
version. This can include new classes or methods, changed signatures for
existing functions, deprecations or outright removals. For example,
event loop policies are expected to be deprecated with Python 3.13, with
subsequent removal in Python 3.15. This removal will in turn require a
small refactoring to make sure the ``QtAsyncio.run()`` function no
longer uses the policy mechanism.

asyncio developer guidance
--------------------------

asyncio's resources go beyond the pure API documentation. E.g., asyncio
provides its own `developer guidance <https://docs.python.org/3/library/asyncio-dev.html>`_
that is worth following when developing for QtAsyncio. In addition,
there is documentation for
`extending asyncio <https://docs.python.org/3/library/asyncio-extending.html>`_
that details a few essential points to keep in mind when building your
own event loop.

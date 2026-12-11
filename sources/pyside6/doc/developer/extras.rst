Test a wheel
============

You can use a tool called ``testwheel`` to test a set of wheels, but
it is currently in a different repository (``qt/qtqa``):

- Use ``scripts/packagetesting/testwheel.py`` from the
  `qtqa repository <https://code.qt.io/cgit/qt/qtqa.git>`_.

To test the wheels:

- Create a virtual environment and activate it.
- Install the dependencies listed in the ``requirements.txt`` file.
- Install all the wheels: ``shiboken6``, ``shiboken6-generator``,
  and ``PySide6-Essentials``.
- Run the ``testwheel`` tool.
- Install ``PySide6-Addons`` wheels.
- Run the ``testwheel`` tool again.
- Install the ``PySide6-WebEngine`` and ``PySide6-Pdf`` wheels, and run the ``testwheel``
  tool again.
- If you have access to commercial wheels, also install
  ``PySide6-M2M``, and run the ``testwheel`` tool again.

Build on the command line
=========================

- Consider using ``build_scripts/qfp_tool.py``.

Build with address sanitizer (Linux)
====================================

`Address sanitizer <https://clang.llvm.org/docs/AddressSanitizer.html>`_
(ASAN) needs to be told to not exit on memory leaks and its library needs to be
pre-loaded. Assuming the library is found at
``/usr/lib/gcc/x86_64-linux-gnu/11``:

.. code-block:: bash

    export ASAN_OPTIONS=detect_leaks=0
    export LD_PRELOAD=/usr/lib/gcc/x86_64-linux-gnu/11/libasan.so
    python setup.py build [...] --sanitize-address

MSVC supports this feature, too.

Build with thread sanitizer
===========================

`Thread sanitizer <https://clang.llvm.org/docs/ThreadSanitizer.html>`_
can be useful for detecting data races, etc, for example when experimenting
with free threaded Python. It is similar to address sanitizer.

For the build, the options ``--sanitize-thread`` and ``--disable-pyi`` should
be passed to prevent it terminating due to false positives when generating the
``.pyi`` files:

.. code-block:: bash

    python setup.py build [...] --sanitize-thread --disable-pyi

Similar to address sanitizer, a library needs to be pre-loaded
when running code:

.. code-block:: bash

    export LD_PRELOAD=/usr/lib/gcc/x86_64-linux-gnu/13/libtsan.so

.. note:: Thread sanitizer can report false positives (data races
          for code that is protected by a ``QRecursiveMutex`` or a
          ``std::recursive_mutex``).

.. note:: When the error ``Unexpected memory mapping`` occurs, run:

          .. code-block:: bash

              sudo sysctl vm.mmap_rnd_bits=28

          See `Article on stackoverflow <https://stackoverflow.com/questions/77850769/fatal-threadsanitizer-unexpected-memory-mapping-when-running-on-linux-kernels>`_\.

De-Virtualize the Python Files
==============================

The Python files in the Shiboken module are completely virtual, that is,
they do not exist in the file system, for security reasons.

For debugging purposes or to change something, it might be desirable
to move these files into the normal file system again.

- Set the environment variable ``SBK_EMBED`` once to ``false`` to unpack these
  files when PySide6 or shiboken6 are imported. The files are written
  into ``site-packages/shiboken6/files.dir`` and are used from then on.

- Set the variable to ``true`` to remove ``files.dir``.

- Without the ``SBK_EMBED`` variable, the embedding status remains sticky.

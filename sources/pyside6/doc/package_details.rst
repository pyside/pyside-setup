.. _package_details:

Package Details
===============

Having a large project like the Qt Framework available from one simple
installation line::

    pip install pyside6

is really beneficial, but it might be confusing to newcomers.

Besides your IDE, you don't need to install anything else to develop your
Qt application, because the same command installs many tools
that will help you design UIs, use QML types, generate
files automatically, translate applications, etc.

Package Dependencies
--------------------

.. image:: packages.png
   :width: 800
   :alt: Packages structure and dependency

Starting from 6.3.0, the ``PySide6`` package (wheel) is an empty *meta package*:
it contains no code and only declares, as dependencies, the other packages
that are required to properly use all the modules.
These packages are:

* ``PySide6_Essentials``, `essential Qt modules`_
* ``PySide6_Addons``, `additional Qt modules`_
* ``PySide6_Pdf``, `Qt PDF module`_ (since 6.12)
* ``PySide6_WebEngine``, `QtWebEngine module`_ (since 6.12)

These packages have dependencies among themselves, which are always pinned
to the same release:

* ``PySide6_Essentials`` depends on ``shiboken6``, `a utility Python module`_,
  which is therefore installed along with it.
* ``PySide6_Addons`` and ``PySide6_Pdf`` depend on ``PySide6_Essentials``.
* ``PySide6_WebEngine`` depends on ``PySide6_Addons``.

``PySide6_Pdf`` and ``PySide6_WebEngine`` use a different version
number and are released more frequently, to be able to
provide security fixes for the underlying *Chromium* and
*PDFium* libraries. Their version carries the Chromium version as an
additional component, for example ``6.12.1.140``.

Two other packages are not installed by default:

* ``shiboken6_generator``, the binding generator used to create the
  PySide6 bindings (and bindings for your own C++ libraries). It does not
  depend on any other package, and it is not needed to use PySide6.
  See :ref:`the FAQ <faq>` for more details.
* ``PySide6_Examples``, a `package with the Qt for Python examples`_. It depends
  on the same four packages as ``PySide6``.

Both can be installed together with ``PySide6`` using the ``full`` extra::

    pip install "pyside6[full]"

On Linux, ``PySide6_Addons`` also offers a ``webengine`` extra that installs
``PySide6_WebEngine``, which is required to use ``QtWebView`` on that platform::

    pip install "pyside6-addons[webengine]"

You can verify this by running ``pip list`` to check the installed
packages in your Python (virtual) environment::

  (env) % pip list
  Package            Version
  ------------------ -------
  pip                25.1.1
  PySide6            6.12.1
  PySide6_Addons     6.12.1
  PySide6_Essentials 6.12.1
  PySide6_Pdf        6.12.1.140
  PySide6_WebEngine  6.12.1.140
  setuptools         78.1.0
  shiboken6          6.12.1

Both ``PySide6_Essentials`` and ``PySide6_Addons`` contain Qt binaries
(``.so``, ``.dll``, or ``.dylib``) that are used by the Python wrappers
that enable you to use the Qt modules from Python.
For example, for the ``QtCore`` module, you will find
on Linux:

* ``PySide6/QtCore.abi3.so``, and
* ``PySide6/Qt/lib/libQt6Core.so.6``

inside the ``site-packages`` directory of your (virtual) environment.
The first is the *importable* module, which depends on the second file,
which is the original QtCore library.

Tools Included
--------------

PySide6 comes bundled with a set of tools that make the development experience
more efficient. The list of tools can be found :ref:`here <package_tools>`.

.. _`essential Qt modules`: https://pypi.org/project/PySide6-Essentials/
.. _`additional Qt modules`: https://pypi.org/project/PySide6-Addons/
.. _`Qt PDF module`: https://pypi.org/project/PySide6-Pdf/
.. _`QtWebEngine module`: https://pypi.org/project/PySide6-WebEngine/
.. _`package with the Qt for Python examples`: https://pypi.org/project/PySide6-Examples/
.. _`a utility Python module`: https://pypi.org/project/shiboken6/

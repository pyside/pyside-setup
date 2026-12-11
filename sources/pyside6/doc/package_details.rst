.. _package_details:

Package Details
===============

Having a large project as the Qt Framework available from one simple
installation line::

    pip install pyside6

is really beneficial,
but it might be confusing to newcomers.

Besides your IDE, you don't need to install anything else to develop your
Qt application, because the same command installs many tools
that will help you design UIs, use QML types, generate
files automatically, translate applications, etc.

Package Dependencies
--------------------

.. image:: packages.png
   :width: 400
   :alt: Packages structure and dependency

Starting from 6.3.0, the ``pyside6`` package (wheel) is almost empty,
and only includes references to other packages that are required
to properly use all the modules.
This packages are:

* ``pyside6-essentials``, `essential Qt modules`_
* ``pyside6-addons``, `additional Qt modules`_
* ``pyside6-pdf``, `Qt PDF module`_ (since 6.12)
* ``pyside6-webEngine``, `QtWebEngine module`_ (since 6.12)
* ``shiboken6``, `a utility Python module`_.

``pyside6-pdf`` and ``pyside6-webEngine`` use a different version
number and are released at a higher frequency to be able to
provide security fixes for the underlying *Chromium* and
*PDFium* libraries.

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

Both ``pyside6-essentials`` and ``pyside6-addons`` contain Qt binaries
(``.so``, ``.dll``, or ``.dylib``) that are used by the Python wrappers
that enable you to use the Qt modules from Python.
For example, in the ``QtCore`` module, you will find
on Linux:

* ``PySide6/QtCore.abi3.so``, and
* ``PySide6/Qt/lib/libQt6Core.so.6``

inside the ``site-packages`` directory of your (virtual) environment.
The first is the *importable* module which depends on the second file
which is the original QtCore library.

Tools Included
--------------

PySide6 comes bundled with a set of tools that assist in making the development experience with
PySide6 more efficient. The list of tools can be found :ref:`here <package_tools>`.

.. _`essential Qt modules`: https://pypi.org/project/PySide6-Essentials/
.. _`additional Qt modules`: https://pypi.org/project/PySide6-Addons/
.. _`Qt PDF module`: https://pypi.org/project/PySide6-Pdf/
.. _`QtWebEngine module`: https://pypi.org/project/PySide6-WebEngine/
.. _`a utility Python module`: https://pypi.org/project/shiboken6/

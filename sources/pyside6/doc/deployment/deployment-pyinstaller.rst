|project| & PyInstaller
#######################

`PyInstaller <https://www.pyinstaller.org/>`_ lets you freeze your Python application into a
stand-alone executable. It supports Linux, macOS, Windows, and more, and is also
compatible with third-party Python modules, such as |pymodname|.

For all the details, see the `official documentation <https://pyinstaller.org/en/stable/>`_.

Preparation
===========

Install ``PyInstaller`` with **pip**, using the following command::

    pip install pyinstaller

If you use a virtual environment, remember to activate it before installing ``PyInstaller``.

.. warning:: If a PySide6 or Shiboken6 version is already installed in your
   system path, PyInstaller uses it instead of the version in your virtual environment.
   This can result in frustrating debugging sessions, because you think that you test the
   latest version, but ``PyInstaller`` uses an older one. When you use a virtual environment,
   make sure that there is no system installation of PySide6 or shiboken6.

Freeze an application
=====================

To freeze a PySide6 application, run ``PyInstaller`` on your main Python file.
For example, for a Qt Widgets application named ``hello.py``::

    pyinstaller --name="MyApplication" --windowed hello.py

This command creates two directories, ``dist/`` and ``build/``. The application executable and the
required shared libraries are in ``dist/MyApplication``.

To run the application, go to ``dist/MyApplication`` and run the program::

    cd dist/MyApplication/
    ./MyApplication

Use the ``--onefile`` option if you prefer to have everything bundled into one executable, without
the shared libraries next to it::

    pyinstaller --name="MyApplication" --windowed --onefile hello.py

The ``--windowed`` option prevents a console window from opening on macOS and Windows.
To see all the options, run ``pyinstaller -h``.

|project| & cx_Freeze
#####################

`cx_Freeze <https://marcelotduarte.github.io/cx_Freeze/>`_ lets you
freeze your Python application into executables. The supported
platforms are Linux, macOS, Windows, and FreeBSD, among others.

For all the details, see the `official documentation <https://cx-freeze.readthedocs.io/en/latest/index.html>`_.
You can contribute to the project by `filing issues
<https://github.com/marcelotduarte/cx_Freeze/issues>`_
if you find any, or by contributing to `their development <https://github.com/marcelotduarte/cx_Freeze>`_.

Preparation
===========

Install ``cx_Freeze`` with **pip**::

    pip install cx_freeze

If you use a virtual environment, remember to activate it before
installing ``cx_Freeze`` into it.

After the installation, you have the ``cxfreeze`` binary to deploy
your application.

Freezing an application
=======================

There are three options to work with ``cx_Freeze``:

1. Using the ``cxfreeze`` script.
2. Creating a ``setup.py`` script to build the project.
3. Using the module classes directly (for advanced purposes).

Using the ``cxfreeze`` executable
---------------------------------

For a PySide6 application with the main file ``hello.py``, run::

    cxfreeze hello.py

This command creates a ``dist/`` directory that contains the executable
and a ``lib/`` directory that contains all the shared libraries.

To launch the application, go to the ``dist/`` directory and execute
the file::

    cd dist/
    ./main

Using a ``setuptools`` script
-----------------------------

For this process, you need an additional script named ``setup.py``::

    import sys
    from cx_Freeze import setup, Executable

    setup(name = "MyApp",
          version = "0.1",
          description = "My GUI App",
          executables = [Executable("hello.py")])

Now, build the project with it::

    python setup.py build

This step creates a ``build/`` directory. The name of the directory inside it depends on your
platform and Python version, for example ``exe.linux-x86_64-3.12``. Enter that directory
and execute the file::

    cd build/exe.linux-x86_64-3.12
    ./main

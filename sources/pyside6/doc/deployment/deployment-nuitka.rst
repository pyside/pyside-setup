|project| & Nuitka
##################

`Nuitka <https://nuitka.net/>`_ lets you compile your Python application into a
stand-alone executable. Nuitka is a Python compiler that provides a fair
acceleration, and it also acts as an installer.
Nuitka supports Linux, macOS, and Windows.
:ref:`pyside6-deploy <pyside6-deploy>` uses Nuitka as its underlying tool.

For more details, see the `official documentation <https://nuitka.net/pages/overview.html>`_.

Preparation
===========

Install ``Nuitka`` with **pip**, using the following command::

    pip install nuitka

After installation, the ``nuitka3`` binary is located in your virtual environment's ``bin/``
directory, or where your Python executable is located.
Alternatively, you can run::

    python3 -m nuitka

to get the same result.

Freeze an application
=====================

``Nuitka`` has many options that you can use. To list them all, run ``nuitka3 -h``.

To simply compile a project, you can run::

    nuitka3 <programname>

There are two main features:

* the option to place it in a directory containing the libraries
  (``--standalone``)
* the option to package the whole project (including shared libraries) into one executable file
  (``--onefile``). This mode unpacks the files to a temporary location when
  the application starts. Because of this, start-up is slower and it is not
  recommended for most applications.

If you use these options, you must specify ``--enable-plugin=pyside6``.

Run an example
--------------

Consider the following script, named ``hello.py``::

    import sys
    import random
    from PySide6.QtWidgets import (QApplication, QLabel, QPushButton,
                                   QVBoxLayout, QWidget)
    from PySide6.QtCore import Slot, Qt

    class MyWidget(QWidget):
        def __init__(self):
            QWidget.__init__(self)

            self.hello = ["Hallo Welt", "你好，世界", "Hei maailma",
                "Hola Mundo", "Привет мир"]

            self.button = QPushButton("Click me!")
            self.text = QLabel("Hello World")
            self.text.setAlignment(Qt.AlignCenter)

            self.layout = QVBoxLayout()
            self.layout.addWidget(self.text)
            self.layout.addWidget(self.button)
            self.setLayout(self.layout)

            # Connecting the signal
            self.button.clicked.connect(self.magic)

        @Slot()
        def magic(self):
            self.text.setText(random.choice(self.hello))

    if __name__ == "__main__":
        app = QApplication(sys.argv)

        widget = MyWidget()
        widget.resize(800, 600)
        widget.show()

        sys.exit(app.exec())

You do not have to copy this script. You can find it as ``examples/installer_test/hello.py``.

The command line to proceed looks like this::

    nuitka3 examples/installer_test/hello.py

This process creates an executable ``hello.bin`` and a ``hello.build`` directory that you
do not need. You can execute the binary directly.

To create a bundle that you can copy onto a machine without any pre-existing
installation, run::

    nuitka3 --standalone --enable-plugin=pyside6 examples/installer_test/hello.py

This creates an application ``hello.dist/hello`` that contains everything that it needs to run.

To run the application, go to ``hello.dist/`` and run the program::

    cd hello.dist
    ./hello

Use the ``--onefile`` option if you prefer to have everything bundled into one executable, without
the shared libraries next to it. First, install::

    pip install zstandard

for data compression. Then you can run::

    nuitka3 --onefile --enable-plugin=pyside6 examples/installer_test/hello.py

This process takes a bit longer, but at the end you have one executable, ``hello.bin``::

    ./hello.bin

.. _getting-started:

Getting Started
===============

Here you can find the steps to install and create a simple application
using the two technologies that Qt provides: Qt Widgets and Qt Quick.

.. note:: If you are new to Qt, you can check the :ref:`faq-section` section at
   the end of this page to understand concepts, file types, compatible IDEs,
   etc. If you own a Qt license, please refer to :ref:`commercial-page`.

Requirements
------------

Before you install |project|, you must install the following software:

* `Official <https://www.python.org/downloads/>`_ Python 3.10+
* We **highly** recommend that you use a virtual environment, such as
  `venv <https://docs.python.org/3/library/venv.html>`_ or
  `virtualenv <https://virtualenv.pypa.io/en/latest>`_,
  and that you do not install PySide6 with ``pip`` in your system.
* **No Qt installation is required**: having Qt installed in your system will not
  interfere with your PySide6 installation if you do it via ``pip install``,
  because the Python packages (wheels) already include Qt binaries. Most
  notably, style plugins from the system won't have any effect on PySide
  applications.

Installation
------------

1. **Creating and activating an environment**
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

You can do this with the following commands in a terminal:

* Create the environment (your Python executable might be called ``python3``)::

      python -m venv env

* Activate the environment on Linux/macOS::

      source env/bin/activate

  or on Windows::

      env\Scripts\activate.bat



2. **Installing PySide6**
^^^^^^^^^^^^^^^^^^^^^^^^^

.. note:: For a commercial installation, refer to :ref:`commercial-page`.

Now you are ready to install the |project| packages using ``pip``.
From the terminal, run the following command:

* For the latest version::

    pip install pyside6

* For a specific version, like 6.12.1::

    pip install pyside6==6.12.1

* It is also possible to install a specific snapshot from our servers.
  To do so, you can use the following command::

    pip install --index-url=https://download.qt.io/snapshots/ci/pyside/6.12/latest pyside6 --trusted-host download.qt.io

3. **Test your installation**
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Now that you have |project| installed, test your setup by running the following Python
constructs to print version information::

  import PySide6.QtCore

  # Prints PySide6 version
  print(PySide6.__version__)

  # Prints the Qt version used to compile PySide6
  print(PySide6.QtCore.__version__)

.. note:: For more information about what's included in the ``pyside6``
   package, check :ref:`package_details`.

Installing the AI agent skill
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The ``PySide6-Essentials`` wheel for PySide6 6.12 and later includes the
``pyside`` skill. It guides AI coding agents to PySide6 documentation
and modules, such as :mod:`PySide6.QtQmlFeatures`. More PySide6 guidance
will be added to this skill over time.

After installing the wheels in your project's virtual environment,
install `uv <https://docs.astral.sh/uv/getting-started/installation/>`_
if it is not already available. From your project directory, with that
environment activated, run::

  uvx library-skills

`Library Skills <https://library-skills.io/>`_ scans the installed
packages and prompts you to select skills and installation targets.
Select ``pyside`` and a target supported by your coding agent.
The default target is ``.agents/skills``. For Claude Code, select
``.claude/skills``.

By default, the tool creates symbolic links to the skill in the installed
package, keeping it in sync with the PySide6 version. Run the command
again after upgrading or recreating the environment to repair any changed
links. If symbolic links are not practical, for example on Windows without
the required permissions, use::

  uvx library-skills --copy

Copied skills must be refreshed by running the command again after
upgrading the wheels.


Create your first Qt Application
--------------------------------

.. image:: https://qt-wiki-uploads.s3.amazonaws.com/images/e/eb/Pyside6_widgets_quick.gif
   :alt: Qt Widgets and Qt Quick comparison header animation

Qt provides two technologies to build User Interfaces:

* Qt Widgets, an imperative programming and design approach that has been
  around since the beginning of Qt, making it a stable and reliable technology
  for UI applications.
* Qt Quick, a declarative programming and design approach, which enables you to
  create fluid UIs by describing them in terms of simple elements.

Both technologies offer *drag and drop* tools
to create your interfaces. :ref:`pyside6-designer` for Qt Widgets (included
when you install pyside6), and Qt Design Studio for Qt Quick (`Get it here`_).

.. note:: After reading this page, it is recommended that you check the
   :ref:`pyside6-project` tool to learn how to create projects automatically
   without writing all the code by hand.

.. _`Get it here`: https://doc.qt.io/qt-6/install-qt-design-studio.html

Create your first Qt Application with Qt Widgets
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Your |project| setup is ready. You can explore it further by developing a simple application
that prints ``"Hello World"`` in several languages. The following instructions will
guide you through the development process:

* **Imports**

  Create a new file named :code:`hello_world.py`, and add the following imports to it::

    import sys
    import random
    from PySide6 import QtCore, QtWidgets, QtGui

  The |pymodname| Python module provides access to the Qt APIs as submodules.
  In this case, you are importing the :ref:`QtCore`, :ref:`QtWidgets`, and :ref:`QtGui` submodules.

* **Main Class**

  Define a class named :code:`MyWidget`, which extends :ref:`QWidget` and
  includes a :ref:`QPushButton` and :ref:`QLabel`::

    class MyWidget(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()

            self.hello = ["Hallo Welt", "Hei maailma", "Hola Mundo", "Привет мир"]

            self.button = QtWidgets.QPushButton("Click me!")
            self.text = QtWidgets.QLabel("Hello World",
                                         alignment=QtCore.Qt.AlignCenter)

            self.layout = QtWidgets.QVBoxLayout(self)
            self.layout.addWidget(self.text)
            self.layout.addWidget(self.button)

            self.button.clicked.connect(self.magic)

        @QtCore.Slot()
        def magic(self):
            self.text.setText(random.choice(self.hello))

  The ``MyWidget`` class has the :code:`magic` member function that randomly
  chooses an item from the :code:`hello` list. When you click the button, the
  :code:`magic` function is called.

* **Application execution**

  Now, add a main function where you instantiate :code:`MyWidget` and :code:`show` it::

    if __name__ == "__main__":
        app = QtWidgets.QApplication([])

        widget = MyWidget()
        widget.resize(800, 600)
        widget.show()

        sys.exit(app.exec())

  Run your example by writing the following command:

  .. code-block:: bash

    python hello_world.py

  Try clicking the button at the bottom to see which greeting you get.

  .. image:: images/screenshot_hello_widgets.png
     :alt: Hello World application in Qt Widgets

Create your first Qt Application with Qt Quick
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To do the same using Qt Quick:

* **Imports**

  Create a new file named :code:`hello_world_quick.py`, and add the following imports to it::

    import sys
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine

* **Declarative UI**

  The UI can be described in the QML language:

  .. code-block:: javascript

    import QtQuick
    import QtQuick.Controls
    import QtQuick.Layouts

    Window {
        width: 300
        height: 200
        visible: true
        title: "Hello World"

        readonly property list<string> texts: ["Hallo Welt", "Hei maailma",
                                               "Hola Mundo", "Привет мир"]

        function setText() {
            var i = Math.round(Math.random() * 3)
            text.text = texts[i]
        }

        ColumnLayout {
            anchors.fill:  parent

            Text {
                id: text
                text: "Hello World"
                Layout.alignment: Qt.AlignHCenter
            }
            Button {
                text: "Click me"
                Layout.alignment: Qt.AlignHCenter
                onClicked:  setText()
            }
        }
    }

  Put this into a file named :code:`Main.qml` in a directory named
  :code:`Example`, together with a file named :code:`qmldir` that describes a basic
  QML module:

  .. code-block:: text

    module Example
    Main 254.0 Main.qml

* **Application execution**

  Now, add a main function where you instantiate a :ref:`QQmlApplicationEngine` and
  load the QML::

    import sys
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine

    if __name__ == "__main__":
        app = QGuiApplication(sys.argv)
        engine = QQmlApplicationEngine()
        engine.addImportPath(sys.path[0])
        engine.loadFromModule("Example", "Main")
        if not engine.rootObjects():
            sys.exit(-1)
        exit_code = app.exec()
        del engine
        sys.exit(exit_code)

  Run your example by writing the following command:

  .. code-block:: bash

    python hello_world_quick.py

  Try clicking the button at the bottom to see which greeting you get.

  .. image:: images/screenshot_hello_quick.png
     :alt: Hello World application in Qt Quick

Next steps
----------

Now that you have used both technologies, you can head to our
:ref:`pyside6_examples` and :ref:`pyside6_tutorials` sections.

.. tip:: **Visual Studio Code Users**: If you use VSCode, check out the
   :ref:`vscode-ext` which provides project templates, debugging support,
   build tasks, and other productivity features for PySide6 development.

.. _faq-section:

Frequently Asked Questions
--------------------------

Here you can find answers to common questions that can help you
before you start programming.

.. grid:: 1 3 3 3
    :gutter: 2

    .. grid-item-card:: What is Qt
        :link: whatisqt
        :link-type: ref

        Qt, QML, Widgets... What is the difference?

    .. grid-item-card:: Compatible IDEs
        :link: whichide
        :link-type: ref

        Which IDEs are compatible with PySide?

    .. grid-item-card:: Binding Generation
        :link: whatisshiboken
        :link-type: ref

        What is Shiboken?

    .. grid-item-card:: File types
        :link: typesoffiles
        :link-type: ref

        File Types in PySide

    .. grid-item-card:: App distribution
        :link: distribution
        :link-type: ref

        Distributing your application to other systems and platforms

    .. grid-item-card:: Why Qt for Python?
        :link: whyqtforpython
        :link-type: ref

        As a Qt/C++ developer, why should I consider Qt for Python?

.. toctree::
    :hidden:

    faq/whatisqt.rst
    faq/whichide.rst
    faq/whatisshiboken.rst
    faq/typesoffiles.rst
    faq/distribution.rst
    faq/whyqtforpython.rst
    faq/porting_from2.rst

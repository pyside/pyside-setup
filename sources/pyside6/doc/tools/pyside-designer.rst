.. _pyside6-designer:

pyside6-designer
================

``pyside6-designer`` is a tool that wraps the `Qt Widgets Designer`_,
to enable you to design Qt Widgets applications with a *drag-and-drop*
approach.

.. image:: pyside6-designer_screenshot.webp
    :width: 100%
    :alt: PySide6 Designer Screenshot

Usage
-----

With ``pyside6-designer`` you can design your application in a simple way,
to later save the end result in a ``.ui`` file. When you start the tool, you
will see a dialog to select the base window: a QWidget, a QMainWindow, etc.

.. image:: pyside6-designer_base_screenshot.webp
    :width: 50%
    :alt: PySide6 Designer Initial Screenshot

Once you select one of those options, you can start placing widgets
into the interface, and have access to the whole structure, properties,
and more.

.. image:: pyside6-designer_sections_screenshot.webp
    :width: 100%
    :alt: PySide6 Designer Sections Screenshot

A simple distinction of the areas you might use is described in the
previous screenshot. In the section **1** you will find all the elements
you can use in your application, which is the area **2**.
The application design follows a hierarchical configuration,
in **3** you can see the structure of the example which contains
only a ``QMainWindow`` and a ``QPushButton``. Lastly
you can access and modify the properties of the item in **4**,
where you could adjust dimensions, names, etc.


When your application is finished, you will save your design in a ``.ui``
file. This ``.ui`` file can later be converted into a Python file,
with the help of the :ref:`pyside6-uic` tool. You can find
more details of this process in: :ref:`tutorial_uifiles`.

If you are interested in more functionality of the tool, you can check
the official `Qt Widgets Designer Manual`_.

.. _designer-tool-custom-widgets:

Custom Widgets
--------------

One of the features that the `Qt Widgets Designer`_ provides is the possibility
of loading custom widgets, in order to facilitate the development with ad-hoc
widgets.

On the following screenshot, you can see a new component on the left column
that is already added on the main widget, a tic-tac-toe custom widget.

.. image:: pyside6-designer_customwidgets_screenshot.webp
    :width: 100%
    :alt: PySide6 Designer Custom Widgets Screenshot

To achieve this, you need to register a custom widget by setting the environment
variable ``PYSIDE_DESIGNER_PLUGINS`` to the directory where your register file
is located. The registration file for the tic-tac-toe widget looks like this:

.. code-block:: Python

    from tictactoe import TicTacToe
    from tictactoeplugin import TicTacToePlugin

    from PySide6.QtDesigner import QPyDesignerCustomWidgetCollection


    if __name__ == '__main__':
        QPyDesignerCustomWidgetCollection.addCustomWidget(TicTacToePlugin())

As you can see in the previous code, ``TicTacToe`` is the custom widget,
imported from a different file, and the ``TicTacToePlugin`` is the interface
layer for `Qt Widgets Designer`_ to recognize it.
We provide a helper class, ``QPyDesignerCustomWidgetCollection``, to
simplify the registration process.

If you are interested in all the details of this specific case, you can
check the :ref:`example_designer_taskmenuextension`.

Security Considerations
-----------------------

The PySide Designer plugin automatically loads and executes Python files matching
``register*.py`` from directories listed in the ``PYSIDE_DESIGNER_PLUGINS``
environment variable. This is by design. Custom widgets must be registered
before *Qt Widgets Designer* can display them in the widget palette.

Because of this, **treat ``PYSIDE_DESIGNER_PLUGINS`` the same way you would
treat ``PYTHONPATH``**: only set it to directories containing files from sources
you fully trust. Malicious Python files can execute arbitrary code in Designer's
process.  In particular, be cautious when:

- setting ``PYSIDE_DESIGNER_PLUGINS`` to directories writable by other users or
  processes, or
- using Designer to open project files from unfamiliar sources that recommend
  setting specific plugin paths.

To disable plugin loading entirely, set ``PYSIDE_DISABLE_DESIGNER_PLUGINS=1``
before launching Designer.

For general security considerations, see
:ref:`Qt-Widgets-Designer-Security-Considerations`.

.. _`Qt Widgets Designer`: https://doc.qt.io/qt-6/qtdesigner-manual.html
.. _`Qt Widgets Designer Manual`: https://doc.qt.io/qt-6/qtdesigner-manual.html

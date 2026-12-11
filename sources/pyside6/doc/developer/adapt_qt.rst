.. _developer-adapt-qt:

Adapt to new Qt versions
========================

Adapting to source changes
--------------------------

The ``dev`` branch of PySide switches to a new Qt minor version
after its API review is finished and the API is stable.

Until that happens, develop a patch continuously
to adapt to this version.

The `new classes page <https://doc.qt.io/qt-6/newclasses612.html>`_
is a good source of information for new API.

You must add new classes to the type system file (using
a ``since`` attribute) and to the ``CMakeLists.txt`` file of the respective module.

Should the class not be available on all platforms, the respective
``QT_CONFIG`` macro needs to be specified in the type system file and
feature checks need to be added to ``CMakeLists.txt`` (see for example
``QPermission``).

The process consists of running a build and evaluating the log file.
The script
`shiboken2tasks.py <https://code.qt.io/cgit/qt-creator/qt-creator.git/tree/scripts/shiboken2tasks.py>`_
from the *Qt Creator* repository can be used to convert the shiboken warnings
into a `task file <https://doc.qt.io/qtcreator/creator-task-lists.html>`_
for display in the build issues pane of *Qt Creator*.

Warnings about new enumerations are shown there. Add them
to the type system file with a ``since`` attribute.

You must also handle warnings about a missing function signature for a modification.
Mostly, this means that a function parameter changed from ``int`` to ``qsizetype``
or similar.

If the build succeeds, run the tests.

The Qt source code should be checked for new overloads
(indicated by ``QT6_DECL_NEW_OVERLOAD_TAIL`` starting from 6.7).
You must decide the resolution for each individual case,
mostly by removing old functions and using ``<declare-function>``
to declare new API.

Bumping the version
-------------------

To instruct ``COIN`` to use the next version of Qt, do the following:

- In ``dependencies.yaml``, update the submodule sha1 values to the sha1 values
  of the new version. The submodule update bot on the ``dev`` branch does this
  work. Ask the Gerrit maintainers to make the bot follow the new version.
- In ``coin/product_dependencies.yaml``, set the new version (for example,
  ``6.13``).

To check early if the new version can work, make a WIP commit that deletes
``dependencies.yaml`` in the root directory and sets the new version in
``coin/product_dependencies.yaml``. Do not merge this commit.

Next, change the wheel names by adapting
``sources/shiboken6/.cmake.conf`` and ``sources/pyside6/.cmake.conf``.

Also, check the documentation for outdated version information.

.. _developer-add-port-example:

Add a new example or port one
=============================

Adding examples is a good exercise for people who want to become familiar with
the modules and their functionality.

You can design an example from scratch, base it on another
application, or port an existing Qt example that does not have
a Python counterpart.

Example code should be free of `flake8 <https://pypi.org/project/flake8/>`_
warnings; this is enforced by a bot. A configuration file is provided
at the root of the repository. Offending lines can be excluded by a
``noqa`` directive if there is a good reason to do so.

Keep in mind that we allow 100 columns for the line length.

In addition, use `isort <https://pypi.org/project/isort/>`_ to keep the
imports ordered and consistent with other examples.

For example:

.. code-block:: bash

  $ flake8 --config pyside-setup/.flake8 your_file.py
  $ isort your_file.py

Later, you can use the ``tools/sync_examples.py`` tool to update the source
files from Qt C++. Check each difference that the tool produces with care.
Differences in ``qmldir`` files (the ``prefer`` directive) might apply to C++ only.

Also, be careful not to back-port old Qt Widgets Designer ``.ui`` files with
unqualified enumerations. If a ``.ui`` file has additions, make sure to load and
save it at least once.

Add a new example
-----------------

- Check if the topic your example covers is not in an existing example already.
- Create a new directory inside the ``examples/<module>`` you think
  is more relevant.
- Inside, place the code of the example, and also a ``pyproject.toml``
  file listing the files the example needs in the
  ``[tool.pyside6-project]`` ``files`` list.
- If you want the example to be automatically displayed on the
  example gallery, include a ``doc`` directory that contains a ``rst``
  file and a screenshot. Check other examples for formatting questions.
- When writing the ``rst`` file, you can include code snippets using
  the ``literalinclude`` directive specifying the relative path
  as listed in the ``pyproject.toml`` file. The `example_gallery` tool will
  expand this (see the `pointconfiguration` example).
- For the code displayed in the tabs, you can create ``rstinc`` files
  in the ``doc`` directory containing some description explaining them
  (see the `samplebinding` example).

.. note:: The ``example_gallery`` tool automatically prepends an
          auto-generated anchor to the example documentation, use those for
          linking to the documentation.

Port a Qt example
-----------------

- Quickly check the C++ example, fix outdated code.
- Port the sources using ``tools/qtcpp2py.py`` (front-end for
  ``snippets-translate``).
- Note that our examples need to have unique names due to the doc build.
- Verify that all slots are decorated using ``@Slot``.
- Enumerations should be fully qualified (PYSIDE-1735).
- Check the above by running the example with these environment variables:

  .. code-block:: bash

      export PYSIDE6_OPTION_PYTHON_ENUM=0x71
      export QT_LOGGING_RULES=qt.pyside.libpyside.warning=true

- Add a ``pyproject.toml`` file (verify later on that docs build).
- Add a ``doc`` directory and descriptive ``.md`` or ``.rst`` file,
  and a screenshot if suitable.
- Add the ``"""Port of the ... example from Qt 6"""`` doc string.
- Remove C++ documentation from ``sources/pyside6/doc/additionaldocs.lst``.

Creating example screenshots
++++++++++++++++++++++++++++

For the screenshot, try whether the ``.png`` format (stripped by
``optipng -o 7 -strip all``) or the ``.webp`` format results in a smaller file.
Ideally, use a non-High DPI screen. If that is not possible,
scaling should be offset by setting the environment variable
``QT_SCALE_FACTOR`` (see `High DPI`_). For example,
``QT_SCALE_FACTOR=0.5`` compensates 2px scaling (at the cost of the
title bar appearing too large).

.. _High DPI: https://doc.qt.io/qt-6/highdpi.html

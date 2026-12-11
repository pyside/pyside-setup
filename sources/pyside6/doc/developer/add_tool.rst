.. _developer-add-tool:

Add a new tool or a Qt tool wrapper
===================================

Tooling is essential to |project|. For this reason, you can find many ad-hoc
tools in the repository. They include wrappers of Qt tools and newly developed
tools that solve issues or improve project workflows.

Add a new tool
--------------

Tools not available to end users
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

These are tools that are not shipped with the Qt for Python wheels. They help
with Qt for Python development.

- Place your tool in the ``tools`` directory.
- If your project has more than one file, create a directory.
- Create a ``.pyproject`` file including all the relevant files
  for your tool.

Tools available to end users
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- Place your tool in the ``sources/pyside-tools`` directory.
- If your project has more than one file, create a directory.
- Create a ``.pyproject`` file including all the relevant files
  for your tool.
- Add the relevant files in ``sources/pyside-tools/CMakeLists.txt``.
- Add the tool in ``sources/pyside-tools/pyside_tool.py``.
- Add the tool in ``build_scripts/__init__.py`` to create the setuptools entry points.
  With them, you can use the tool from the console as ``pyside6-<tool_name>``.
- Add an entry to ``sources/pyside6/doc/tools/index.rst`` and the detailed
  documentation to ``sources/pyside6/doc/tools/<tool_name>.rst``.
- Include the necessary Qt binaries explicitly in ``build_scripts/wheel_files.py``.
- Build with ``--standalone`` and verify that the tool works.


Add a Qt tool wrapper
---------------------

- Add the relevant files in ``sources/pyside-tools/CMakeLists.txt``.
- Add the tool in ``sources/pyside-tools/pyside_tool.py``.
- Add the tool in ``build_scripts/__init__.py`` to create the setuptools entry points.
  With them, you can use the tool from the console as ``pyside6-<tool_name>``.
- Add an entry to ``sources/pyside6/doc/tools/index.rst`` and the detailed
  documentation to ``sources/pyside6/doc/tools/<tool_name>.rst``.
- Include the necessary Qt binaries and files explicitly in ``build_scripts/wheel_files.py``.
- Build with ``--standalone``, verify that the tool works, and check that the wheel bundles the tool.

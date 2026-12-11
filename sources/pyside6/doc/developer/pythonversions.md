(adapting_to_changes_in_supported_python_versions)=
# Adapting to changes in supported Python versions

## Relevant preprocessor defines

- The minor version range is determined by `wheel_artifacts/python_versions.json`.
  This is read by *create_wheels.py* to generate a TOML file from the template
  `wheel_artifacts/pyproject.toml.base`. The script also
  defines the version tag (`py_limited_api = "cp310"`).
- `PY_VERSION_HEX` Python version (defined in CPython headers)
- `Py_LIMITED_API` Limited API minimum version, defined in several CMake files
- `PYPY_VERSION`  [PyPy](https://pypy.org/) version (defined in PyPy headers)

## Removing outdated Python versions

The removal of Python versions is tied to their lifetime
(see [Wiki](https://wiki.qt.io/Qt_for_Python)).

- Raise the `Py_LIMITED_API` definition in the CMake files.
- Check the source code for preprocessor defines depending on
  values `Py_LIMITED_API`, `PY_VERSION_HEX` and simplify or
  remove conditions if possible.
- Check the usages of `_PepRuntimeVersion()` for outdated versions
- Run the tests and some examples. There might be
  some version checks in Python code that trigger
  (see for example
   `sources/shiboken6/shibokenmodule/files.dir/shibokensupport/signature/parser.py`).

## Byte code checks

There are 2 places where the Python byte code is checked:

First, there is a check for constructing an enum value without parameters (legacy
forgiveness feature `ENOPT_NO_ZERODEFAULT`). See the functions
`LOAD_ATTR_OpCode()` and `PUSH_NULL_OpCode()` in
`sources/shiboken6/libshiboken/sbkfeature_base.cpp` and the test
`sources/pyside6/tests/pysidetest/enum_test.py`.

Second, there is a check for star imports (required for lazy initialization) in
the function `isImportStar()` in `sources/shiboken6/libshiboken/sbkmodule.cpp`.

This needs to be adapted when the byte code changes in Python
(see code comments).

## Adapting to new Python versions

New versions appear as branches in the `https://github.com/python/cpython.git`
repository, are developed over the course of a year and released around fall.
Change logs and information about deprecations are found in the directory
`Doc/whatsnew`.

It is recommended to build a release and a debug version of it and check
whether PySide works with it from time to time.

It is possible that some breakages occur that are fixed later in the
development process, so do not submit fixes to PySide too early.

A debug version of CPython can be built from a shadow build directory
using:
```
<src_dir>/configure --prefix=<target_dir> --enable-shared --with-ensurepip=install \
   --with-pydebug --with-trace-refs --with-valgrind \
   "CFLAGS=-O0 -g -fno-inline -fno-omit-frame-pointer" CPPFLAGS=-O0 LDFLAGS=-O0
make && make install
```

For a release build:

```
<src_dir>/configure --prefix=<target_dir> --enable-shared --with-ensurepip=install \
   --enable-optimizations
make && make install
```

Those binaries can then be used to create `venv`s and build PySide normally.

Tests should always pass in the release build. The debug build might
have some test failures; but it should not assert.

It should also be checked whether PySide compiles when raising the Limited API
minimum version to the new version (although the change can only be submitted
much later).

Also, the documentation should be checked for outdated version information.

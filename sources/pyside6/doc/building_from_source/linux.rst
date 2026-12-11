Linux
=====

Requirements
------------

* GCC
* ``sphinx`` package for the documentation (optional).
* Depending on your Linux distribution, the following dependencies might also be required:

  * ``libgl-dev``, ``python-dev``, and ``python-setuptools``.
* Check the platform dependencies of `Qt for Linux/X11`_.

Building from source
--------------------

Creating a virtual environment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``venv`` module allows you to create a local, user-writable copy of a Python environment into
which you can install arbitrary modules and which you can remove after use::

    python -m venv testenv
    source testenv/bin/activate

These commands create and activate a new virtual environment. The command prompt changes to show this.

Alternatively, you can use the `uv`_ tool, which is popular in the Python community for Python
project management. The following command creates a virtual environment using `uv`_::

    uv venv --python <python-version> testenv
    source testenv/bin/activate

.. note:: Since the Qt for Python project still uses ``setup.py`` and not ``pyproject.toml``,
          currently ``uv`` can only replace ``pyenv`` for building Qt for Python. If you
          already have the ``.python-version`` file (used by ``pyenv``) in the project, make sure to
          change the version to the `uv`_ Python you want to use.

Setting up CLANG
~~~~~~~~~~~~~~~~

If libclang is not already installed on your system, you can download it from the Qt servers::

    wget https://download.qt.io/development_releases/prebuilt/libclang/libclang-release_23.1.1-based-linux-Rhel9.6-gcc11.4-x86_64.7z

Extract the files, leave them in any path you want, and set the required environment
variable::

    7z x libclang-release_23.1.1-based-linux-Rhel9.6-gcc11.4-x86_64.7z
    export LLVM_INSTALL_DIR=$PWD/libclang

Getting the source
~~~~~~~~~~~~~~~~~~

You can clone the official repository with::

    git clone https://code.qt.io/pyside/pyside-setup

Check out the version that you want to build, for example 6.12::

    cd pyside-setup && git checkout 6.12

Install the general dependencies::

    pip install -r requirements.txt

For building the documentation::

    pip install -r requirements-doc.txt

.. note:: Keep in mind that you need to use the same version as your Qt installation.
          If you want to work on the code, :command:`git checkout -b 6.12 --track origin/6.12`
          can be a better option.

.. note:: With `uv`_, use ``uv pip install ...``

Building and Installing (setuptools)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``setuptools`` approach uses the ``setup.py`` file to execute the build step and further
uses `create_wheels.py`_ to create the wheels. Once the wheels are created, you can install the
wheels using the ``pip`` command.

Check your Qt installation path, to use that specific version of qtpaths to build PySide,
for example, :command:`/opt/Qt/6.12.0/gcc_64/bin/qtpaths`.

Build can take a few minutes, so it is recommended to use more than one CPU core::

    python setup.py build --qtpaths=/opt/Qt/6.12.0/gcc_64/bin/qtpaths --build-tests --ignore-git --parallel=8

With `uv`_, the build command becomes::

    uv run setup.py build --qtpaths=/opt/Qt/6.12.0/gcc_64/bin/qtpaths --build-tests --ignore-git --parallel=8

To create the wheels, run::

    python create_wheels.py --build-dir=/directory/where/pyside/is/built --no-examples

When the command finishes successfully, the wheels are in the ``dist`` directory.

.. note:: The ``build-dir`` typically looks like ``build/<your_python_environment_name>``.
          It must contain the ``packages_for_wheel`` directory.
          If the ``python setup.py`` build command was successful, this directory is present.

Finally, to install the wheels, use the following command::

    pip install dist/*.whl

Building and Installing (cmake)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``setuptools`` approach includes internal ``CMake`` calls when
building and installing the project. We recommend a CMake-only approach
only for packaging the project for distribution builds.

If Qt is in your PATH, you can do the configure step with::

    cmake -B /path/to/the/build/directory \
          -S /path/to/the/pyside-setup \
          -DCMAKE_INSTALL_PREFIX=/where/to/install \
          -G Ninja \
          -DPython_EXECUTABLE=/path/to/interpreter

.. note:: Add ``-DFORCE_LIMITED_API=yes`` if you want a
   build that is compatible with Python 3.10+.

Then, to build, run::

    cmake --build /path/to/the/build/directory

Finally, do the install step with::

    cmake --install /path/to/the/build/directory

.. note:: You can build only pyside6 or only shiboken6 by using
   the different source directories with the option ``-S``.


Test installation
~~~~~~~~~~~~~~~~~

You can run one of the examples to verify that the process works.
Remember to properly set the environment variables for Qt and PySide::

    python examples/widgets/widgets/tetrix/tetrix.py

.. _`Qt for Linux/X11`: https://doc.qt.io/qt-6/linux.html
.. _`uv`: https://docs.astral.sh/uv/
.. _`create_wheels.py`: https://code.qt.io/cgit/pyside/pyside-setup.git/tree/create_wheels.py

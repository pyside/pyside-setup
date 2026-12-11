macOS
=====

Requirements
------------

* `Xcode`_, in the version that your Qt version requires (see `Qt for macOS`_).
* ``sphinx`` package for the documentation (optional).
* Depending on your OS, the following dependencies might also be required:

  * ``libgl-dev``, ``python-dev``, and ``python-setuptools``.

* Check the platform dependencies of `Qt for macOS`_.

.. _Xcode: https://developer.apple.com/xcode/
.. _`Qt for macOS`: https://doc.qt.io/qt-6/macos.html

Building from source
--------------------

Creating a virtual environment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ``venv`` module allows you to create a local, user-writable copy of a Python environment into
which you can install arbitrary modules and which you can remove after use::

    python -m venv testenv  # your interpreter could be called 'python3'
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

If ``libclang`` is not already installed on your system, you can download it from the Qt servers::

    wget https://download.qt.io/development_releases/prebuilt/libclang/libclang-release_23.1.1-based-macos-universal.7z

Extract the files, leave them in any path you want, and set the required environment
variable::

    7z x libclang-release_23.1.1-based-macos-universal.7z
    export LLVM_INSTALL_DIR=$PWD/libclang

Getting PySide
~~~~~~~~~~~~~~

You can clone the official repository with::

    git clone https://code.qt.io/pyside/pyside-setup

Check out the version that you want to build, for example, 6.12::

    cd pyside-setup && git checkout 6.12

Install the general dependencies::

    pip install -r requirements.txt

For building the documentation::

    pip install -r requirements-doc.txt

.. note:: Keep in mind that you need to use the same version as your Qt installation.

.. note:: With `uv`_, use ``uv pip install ...``

Building PySide
~~~~~~~~~~~~~~~

Check your Qt installation path, to use that specific version of qtpaths to build PySide,
for example, ``/opt/Qt/6.12.0/gcc_64/bin/qtpaths``.

Build can take a few minutes, so it is recommended to use more than one CPU core::

    python setup.py build --qtpaths=/opt/Qt/6.12.0/gcc_64/bin/qtpaths --build-tests --ignore-git --parallel=8

With `uv`_, this command becomes::

    uv run setup.py build --qtpaths=/opt/Qt/6.12.0/gcc_64/bin/qtpaths --build-tests --ignore-git --parallel=8


Installing PySide
~~~~~~~~~~~~~~~~~

First, create the wheels using the `create_wheels.py`_ script::

    python create_wheels.py --build-dir=/directory/where/pyside/is/built --no-examples

When the command finishes successfully, the wheels are in the ``dist`` directory.

.. note:: The ``build-dir`` typically looks like ``build/<your_python_environment_name>``.
          It must contain the ``packages_for_wheel`` directory.
          If the ``python setup.py`` build command was successful, this directory is present.

Finally, to install the wheels, use the following command::

    pip install dist/*.whl

Test installation
~~~~~~~~~~~~~~~~~

You can run one of the examples to verify that the process works.
Remember to properly set the environment variables for Qt and PySide::

    python examples/widgets/widgets/tetrix/tetrix.py

.. _`uv`: https://docs.astral.sh/uv/
.. _`create_wheels.py`: https://code.qt.io/cgit/pyside/pyside-setup.git/tree/create_wheels.py


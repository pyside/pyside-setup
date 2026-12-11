.. _pyside6-android-deploy:

pyside6-android-deploy: the Android deployment tool for Qt for Python
#####################################################################

``pyside6-android-deploy`` is an easy-to-use tool for deploying PySide6 applications to different
Android architectures, namely *arm64-v8a* and *x86_64*. This tool works similarly to
the ``pyside6-deploy`` tool and uses the same configuration file ``pysidedeploy.spec`` as
``pyside6-deploy`` to configure the deployment process. Using the deployment configuration
options either from the command line or from ``pysidedeploy.spec``, ``pyside6-android-deploy``
configures the deployment to be initiated and invokes `buildozer`_, a tool used for packaging Python
applications to Android.

The final output is an ``.apk`` or an ``.aab`` file created within the project's source directory. The
``mode`` option specified under the :ref:`buildozer <buildozer_key>` key in ``pysidedeploy.spec``
determines whether an ``.apk`` or an ``.aab`` is created.

.. note:: ``pyside6-android-deploy`` only works with a Unix (Linux or macOS) host at the moment.

.. note:: ``pyside6-android-deploy`` requires Python 3.10 or later on the
   host. The Python that runs inside the deployed application is built by
   `python-for-android`_ and is currently CPython 3.14. A JDK 17 or later
   installation is required, because the Gradle version used by
   `python-for-android`_ needs it.

Prerequisites
=============

Before using ``pyside6-android-deploy``, make sure that the following prerequisites are met:

.. _android_prerequisites:

Download Android NDK and SDK
----------------------------

``pyside6-android-deploy`` requires NDK r28c (``28.2.13676358``). This is newer than the NDK
that Qt itself documents, because r28c is the first version whose Clang defaults to 16 KB
page-aligned ELF segments, which Android 15 and later devices require.

The easiest way to download the Android NDK is through a script located in the Qt for Python
repository. To run the script, follow these steps:

#. Clone the Qt for Python repository:

.. code-block:: bash

    git clone https://code.qt.io/pyside/pyside-setup

#. Run the script:

.. code-block:: bash

    cd pyside-setup
    python tools/cross_compile_android/main.py --download-only --skip-update --auto-accept-license

The script will download the Android NDK and SDK packages required into your home
directory as a directory called ``.pyside6-android-deploy``. ``pyside6-android-deploy`` will
automatically detect the NDK and SDK from this cache directory.

If you want to download the NDK and SDK manually, follow these steps:

1. Download the sdkmanager using the instructions provided in the `Android Studio
   documentation <https://developer.android.com/studio/command-line/sdkmanager>`_.

2. Using the sdkmanager download the following packages::

   "platform-tools", "platforms;android-35", "build-tools;35.0.0"

  and install the NDK using the following command::

   "ndk;28.2.13676358"

.. note:: NDK r28c (``28.2.13676358``) is required because it is the first NDK version whose
   Clang defaults to 16 KB page-aligned ELF segments, which Android 15 and later devices require.
   Qt's own Android documentation references an older NDK; use the version above regardless.

Download the Qt for Python Android wheels
-----------------------------------------

There are two ways to download the Qt for Python Android wheels:

1. Download the wheels from the `Qt for Python downloads page`_.

2. Use :ref:`qtpip` to download the wheels with the following command:

.. code-block:: bash

    qtpip download PySide6 --android --arch aarch64

for the ``aarch64`` architecture. The available architectures are ``aarch64`` and ``x86_64``.

How to use it?
==============

Like :ref:`pyside6-deploy`, there are :ref:`two different ways <how_pysidedeploy>` with which
you can deploy your PySide6 application using ``pyside6-android-deploy``. The only difference is
that for ``pyside6-android-deploy`` to work, the main Python entry point file should be named
``main.py``.

To deploy the application, run the following command:

.. code-block:: bash

    pyside6-android-deploy --name "MyApp" \
        --wheel-pyside=path_to_downloaded_PySide_wheel \
        --wheel-shiboken=path_to_downloaded_Shiboken_wheel \
        --ndk-path=path_to_ndk \
        --sdk-path=path_to_sdk

The ``--ndk-path`` and ``--sdk-path`` options are optional if you used the script provided in the
:ref:`android_prerequisites` section to download the NDK and SDK.

For any subsequent deployments, you can use the ``pysidedeploy.spec`` file to control the various
parameters of the deployment process. The command to deploy the application using the
``pysidedeploy.spec`` file is:

.. code-block:: bash

    pyside6-android-deploy --config-file path_to_pysidedeploy.spec

The ``config-file`` option is optional if you are running the command from the project directory
where ``pysidedeploy.spec`` is located.

.. _pysideandroiddeploy:

pysidedeploy.spec
=================

Like ``pyside6-deploy``, you can use the ``pysidedeploy.spec`` file to control the various
parameters of the deployment process. The file has multiple sections, with each section containing
multiple keys (parameters being controlled) assigned to a value. The advantages of such a file are
mentioned :ref:`here <pysidedeployspec_advantages>`. The benefit of using the same
``pysidedeploy.spec`` for both ``pyside6-deploy`` and ``pyside6-android-deploy`` is that you can
have one single file to control deployment to all platforms.

The relevant parameters for ``pyside6-android-deploy`` are:

**app**
  * ``title``: The name of the application.
  * ``project_dir``: Project directory. The general assumption made is that the project directory
    is the parent directory of the main Python entry point file.
  * ``input_file``: Path to the main Python entry point file. For ``pyside6-android-deploy`` this
    file should be named `main.py`.
  * ``project_file``: If it exists, this points to the path of a :ref:`python_project_file` or
    a :ref:`qt_creator_pyproject_file`. Such a file in the project directory ensures
    that deployment does not consider unnecessary files when bundling the executable.
  * ``exec_directory``: The directory where the final executable is generated.

**python**
  * ``python_path``: Path to the Python executable. It is recommended to run
    ``pyside6-android-deploy`` from a virtual environment as certain Python packages will be
    installed onto the Python environment. Keep the virtual environment
    outside the project directory, so that ``pyside6-android-deploy`` does not try to package it
    as well.
  * ``android_packages``: The Python packages installed into the Python environment for deployment
    to work. By default, the Python packages `buildozer`_ and `Cython`_ are installed.

.. _qt_key:

**qt**
  * ``modules``: Comma-separated list of all the Qt modules used by the application. Just like the
    other configuration options in ``pysidedeploy.spec``, this option is also computed automatically
    by ``pyside6-android-deploy``. However, if you want to explicitly include certain Qt modules,
    the module names can be appended to this list without the `Qt` prefix.
    e.g. Network instead of QtNetwork
  * ``plugins``: This field is *not relevant* for ``pyside6-android-deploy`` and is only specific to
    ``pyside6-deploy``. The plugins relevant for ``pyside6-android-deploy`` are specified through
    the ``plugins`` option under the :ref:`android <android_key>` key.

.. _android_key:

**android**
  * ``wheel_pyside``: Specifies the path to the PySide6 Android wheel for a specific target
    architecture.
  * ``wheel_shiboken``: Specifies the path to the Shiboken6 Android wheel for a specific target
    architecture.
  * ``plugins``: Comma-separated list of all the Qt plugins used by the application. Just like the
    other configuration options in ``pysidedeploy.spec``, this option is also computed automatically
    by ``pyside6-android-deploy``. However, if you want to explicitly include certain Qt plugins,
    the plugin names can be appended to this list. To see all the plugins bundled with PySide6, see
    the `plugins` folder in the ``site-packages`` on your Python where PySide6 is installed. The
    plugin name corresponds to their folder name. This field can be confused with the ``plugins``
    option under :ref:`qt <qt_key>` key. In the future, they will be merged into one single option.

.. _buildozer_key:

**buildozer**
  * ``mode``: Specifies one of the two modes, ``release`` or ``debug``, to run `buildozer`_. The
    ``release`` mode creates an *aab* and the ``debug`` mode creates an *apk*. The default mode is
    ``debug``.
  * ``recipe_dir``: Specifies the path to the directory containing `python-for-android`_ recipes.
    This option is automatically computed by ``pyside6-android-deploy`` during deployment. Without
    the :ref:`--keep-deployment-files <keep_deployment_files>` option of ``pyside6-android-deploy``,
    the `recipe_dir` will point to a temporary directory that is deleted after the final Android
    application package is created.
  * ``jars_dir``: Specifies the path to the Qt Android `.jar` files that are relevant for
    creating the Android application package. This option is automatically computed by
    ``pyside6-android-deploy`` during deployment. Just like ``recipe_dir``, this field is also
    *not relevant* unless used with the :ref:`--keep-deployment-files <keep_deployment_files>`
    option of ``pyside6-android-deploy``.
  * ``ndk_path``: Specifies the path to the Android NDK used for packaging the application.
  * ``sdk_path``: Specifies the path to the Android SDK used for packaging the application.
  * ``local_libs``: Specifies non-Qt plugins or other libraries compatible with the Android target
    to be loaded by the Android runtime on startup.
  * ``arch``: Specifies the target architecture's instruction set. This option takes one of the
    values - *aarch64, x86_64*.

.. note:: ``pyside6-android-deploy`` pins ``p4a.branch`` and ``p4a.commit`` in the generated
   ``buildozer.spec``. That pin decides which CPython version `python-for-android`_ builds for
   the device. Editing it by hand can produce an interpreter that does not match the Python
   version the Android wheels were built against, which fails when the application starts.

Command Line Options
====================

Here are all the command line options of ``pyside6-android-deploy``:

* **-c/--config-file**: This option is used to specify the path to ``pysidedeploy.spec`` explicitly.

* **--init**: Used to only create the ``pysidedeploy.spec`` file.
  Usage::

    pyside6-android-deploy --init

* **-v/--verbose**: Runs ``pyside6-android-deploy`` in verbose mode.

* **--dry-run**: Displays the commands being run to produce the Android application package.

.. _keep_deployment_files:

* **--keep-deployment-files**: When this option is added, it retains the build folders created by
  `buildozer`_ during the deployment process. This includes the folder storing the
  `python-for-android`_ recipes, relevant `.jar` files and even the Android Gradle project for the
  application.

* **-f/--force**: When this option is used, it assumes ``yes`` to all prompts and runs
  ``pyside6-android-deploy`` non-interactively. ``pyside6-android-deploy`` prompts the user to
  create a Python virtual environment, if not already in one. With this option, the current Python
  environment is used irrespective of whether the current Python environment is a virtual
  environment or not.

* **--name**: Application name.

* **--wheel-pyside**:  Path to the PySide6 Android wheel for a specific target architecture.

* **--wheel-shiboken**: Path to the Shiboken6 Android wheel for a specific target architecture.

* **--ndk-path**:  Path to the Android NDK used for packaging the application.

* **--sdk-path**: Path to the Android SDK used for packaging the application.

* **--extra-ignore-dirs**: Comma-separated directory names inside the project directory. These
  directories will be skipped when searching for Python files relevant to the project.

* **--extra-modules**:  Comma-separated list of Qt modules to be added to the application,
  in case they are not found automatically. The module name can either be specified
  by omitting the prefix of Qt or including it eg: both Network and QtNetwork works.

.. _cross_compile_android:

Cross-compile Qt for Python wheels for Android
==============================================

The cross-compilation of the Qt for Python wheels for a specific Android target architecture needs to be
done only once per Qt version, irrespective of the number of applications you are deploying.
Currently, cross-compiling Qt for Python wheels only works with a Unix (Linux or macOS) host.
Follow these steps to cross-compile Qt for Python Android wheels.

The script does not build CPython. It downloads the official prebuilt CPython for Android from
python.org and verifies it against a pinned SHA-256 checksum, so the host Python version does not
have to match the Android target Python version. Any host Python from 3.10 to 3.14 can be used.

#. `Download <qt_download_>`_ and install the Qt version for which you want to create Qt for Python
   wheels.

#. Clone the Qt for Python repository::

    git clone https://code.qt.io/pyside/pyside-setup

#. Check out the version that you want to build, for example 6.12. The version that you check out has
   to correspond to the Qt version that you downloaded in step 1::

    cd pyside-setup && git checkout 6.12

#. Install the dependencies::

    pip install -r requirements.txt
    pip install -r tools/cross_compile_android/requirements.txt

#. Run the cross-compilation Python script::

    python tools/cross_compile_android/main.py --plat-name=aarch64 \
        --qt-install-path=/opt/Qt/6.12.0 --auto-accept-license --skip-update

   *--qt-install-path* refers to the path where Qt 6.12.0 is installed. *--auto-accept-license* and
   *--skip-update* are required for downloading and installing Android NDK and SDK if not already
   specified through command line options or if they don't already exist in the
   ``pyside6-android-deploy`` cache. Use *--help* to see all the other available options::

     python tools/cross_compile_android/main.py --help

   Use *--download-only* to fetch the Android NDK, the Android SDK and the prebuilt target Python
   into the cache without building any wheel::

     python tools/cross_compile_android/main.py --plat-name=aarch64 --download-only

The finished Android wheels are written to ``dist_android/`` in the repository root, not to
``dist/``. ``dist/`` belongs to the desktop build, which deletes the whole directory before
regenerating it, so wheels kept there would not survive a desktop build.

.. _`buildozer`: https://buildozer.readthedocs.io/en/latest/
.. _`python-for-android`: https://python-for-android.readthedocs.io/en/latest/
.. _`qt_download`: https://www.qt.io/download
.. _`Cython`: https://pypi.org/project/Cython/
.. _`Qt for Python downloads page`: https://download.qt.io/official_releases/QtForPython/pyside6/

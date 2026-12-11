.. _commercial-page:

Commercial Use
==============

|project| follows the same licensing as Qt. This means that there are two
distributions: the Community Edition (LGPLv3/GPLv3) and a Commercial Edition. For
more information, see the `Qt Licensing`_ page.

You can get the commercial |project| packages with any of the following licenses:

#. Qt for Application Development Professional (ADP)
#. Qt for Application Development Enterprise (ADE)
#. Qt for Device Creation Professional (DCP)
#. Qt for Device Creation Enterprise (DCE)

The only difference is that the ADP license **does not** include the extra
``Qt OPC UA``, ``Qt MQTT`` and ``Qt CoAP`` modules, which are distributed in
a special Python wheel.

|project| follows the same approach as Qt. This means that commercial
users have access to both the commercial packages for any
given version and the special commercial LTS releases.

To avoid licensing problems, commercial users **should not** install the Community Edition
with ``pip install pyside6``. Instead, use the packages from the `Qt Account`_,
the Qt Installer, or the `qtpip`_ tool.

Installation
------------

The installation of the commercial wheels depends on your use case.
We offer three ways to install a commercial Qt for Python release:
a command line tool, the Maintenance Tool, or downloading the packages by hand.

qtpip - a commercial wheel installer
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

`qtpip`_ is a wrapper around `pip`_ (the package installer for Python) that provides an
integration with the detection of commercial licenses.

It requires that a Qt license is present. On a fresh install,
this can be done by launching the `Qt Maintenance Tool`_ first.

To set up the tool, we recommend creating a virtual environment for your
project, and then installing the tool like any other module:

.. code-block:: bash

    # Create and activate a virtual environment first
    # then install 'qtpip'
    pip install qtpip

    # Now install pyside6 (or any of the Qt for Python packages)
    qtpip install pyside6

Besides the ``install`` command, you can use ``uninstall`` (as in ``pip``).
You can also use ``fulluninstall`` to remove all the Qt for Python
packages. For more information, run ``qtpip -h``::

   $ qtpip -h
   Usage: qtpip [options] install <package> fulluninstall <PySide6/shiboken6/all>
   Qt wrapper around pip.
   These arguments override pip's. For more, refer to pip --help

   Options:
     -f, --force                  Force installation if OSS wheels were already
                                  installed.
     --no-input                   Disable prompting for input.
     --no-cache-dir               Disable the cache.
     --disable-pip-version-check  Don't periodically check PyPI to determine
                                  whether a new version of pip is available for
                                  download.
     --no-color                   Suppress colored output.
     --user                       Install to the Python user install directory for
                                  your platform.
     --force-reinstall            Reinstall all packages even if they are already
                                  up-to-date.
     -h, --help                   Displays help on commandline options.
     --help-all                   Displays help, including generic Qt options.
     -v, --version                Displays version information.

   Arguments:
     install                      Installs a package, this can be any of PySide6,
                                  PySide6-Essentials, PySide6-Addons, shiboken6 or
                                  shiboken6-generator for the respective commercial
                                  wheel, or any other wheel from PyPi.
     fulluninstall                Fully uninstalls all packages related to
                                  PySide6, shiboken6, or both.

.. note:: The release cycle of ``qtpip`` will be independent from the Qt for
   Python one.


Maintenance Tool
^^^^^^^^^^^^^^^^

As a commercial user, you can download the commercial set of wheels
from the `Qt Maintenance Tool`_. The same versions that are available for
Qt/C++ are available for the Python bindings.

The tool downloads the wheels but does not install them, because you should
install them into a virtual environment and not into the default interpreter.
A ``requirements.txt`` file is provided with the wheels to
simplify the installation step::

   cd /path/to/Qt/QtForPython/6.12.0/
   pip install --no-index --find-links=. -r requirements.txt

You can also download the sources.

.. note:: `Qt Creator`_ can detect the wheels that you download this way,
   and offers to install them for your current Python interpreter.

Using account.qt.io
^^^^^^^^^^^^^^^^^^^

Go to your `Qt Account`_ page, and select the **Download** option in the side
menu. In the **Products** section, select |project|:

.. image:: products.png
   :alt: Products screenshot
   :align: center

There are two options, and each lists a different set of packages:

* **Qt for Python Commercial wheels**: the non-LTS releases under
  commercial licensing. They include commercial-only features and tools.
  Here you can also find the *Qt for automation (M2M Protocols)* packages.

* **Qt for Python (Commercial LTS)**: the commercial-only LTS releases. Currently, these are
  the 6.8.x releases.

.. note:: Since Qt 6.8, every fourth minor version gets additional LTS releases
   (6.8, 6.12, and so on). Before Qt 6.8, it was every third minor version.
   Qt 6.12 is an LTS version, but it has no separate commercial LTS releases yet.
   All 6.12 releases are available in the open source and commercial distributions,
   so you find them in **Qt for Python Commercial wheels**.

After you select one of them, you can select the version of the
packages that you want to download. This is the list for the
**Qt for Python Commercial wheels** packages:

.. image:: versions_commercial.png
   :alt: Commercial versions screenshot
   :align: center

and this is the list for the **Qt for Python (Commercial LTS)** packages:

.. image:: versions_lts.png
   :alt: LTS versions screenshot
   :align: center

For each version, you can download many packages, depending on your
operating system (macOS, Windows, or Linux). To learn more about what the
packages contain, see the :ref:`package_details` page.

After you download the packages, we recommend that you create a Python virtual
environment to install them. See the :ref:`getting-started` page for how to do
it.
With the environment activated in a terminal, run the following command (on
macOS or Linux)::

    pip install *.whl

This installs all the wheels, and ``pip`` resolves the dependencies among the
packages. On Windows, select the packages by hand::

    pip install shiboken6-... PySide6_Essentials-... PySide6_Addons-... ...

Alternatively, on Windows, you can use the following command. It includes
the version, and you must run it in the directory that contains
the wheels::

    pip install --no-index --find-links=. PySide6==6.12.0.commercial

.. note:: As described in the :ref:`package_details` page, the packages depend on
   each other. If you install them by hand, install ``shiboken6`` first,
   then ``PySide6_Essentials``. After that, you can install
   ``PySide6_Addons``, ``PySide6_Pdf``, ``PySide6_WebEngine`` and ``PySide6_M2M``,
   depending on your needs. Install ``shiboken6_generator`` only if you
   want to generate bindings.

Qt Creator Integration
----------------------

*Qt Creator* offers the option to create new |project| projects from the main
wizard.

To execute the projects, make sure that the proper *Python Interpreter* is
selected, so *Qt Creator* can use the commercial modules you just installed.
Go to *Edit -> Preferences* where you can find the *Python* option
that will show the following:

.. image:: qtcreator_python.png
   :alt: Qt Creator Python options
   :align: center

Here you can add, remove, and modify environments. To add a new one, select
the main Python executable from your environment. It is in
``path_to_your_env/bin/python`` (macOS and Linux), or
``path_to_your_env\python.exe`` (Windows).

Alternatively, you can launch *Qt Creator* from within the virtual
environment. *Qt Creator* then detects your installation automatically.

Migrating from other versions
-----------------------------

If you have a virtual environment with the Open Source distribution,
first uninstall those packages with the ``pip uninstall <package>``
command.

To check which packages are installed, run ``pip list`` and look for
``shiboken`` or ``PySide`` packages.

We always recommend that you create a new virtual environment. If in doubt,
remove the old environments. Virtual environments are
volatile by design.


Python Workflow
---------------

The Qt framework is a C++ framework that we expose to Python with the help of
Shiboken (binding generator), which allows us to create the PySide Python module.

|project| tries to find a middle ground between how C++ and Python projects
work. One of the decisions is that we distribute the packages with the
Python workflow: we create Python packages (wheels) that people can
install with the ``pip`` tool.

PyPI is the main platform to distribute Open Source packages. For commercial
packages, the situation is different. We provide the commercial wheels
on the `Qt Account`_ platform, so people can download and install them on
demand. We also provide them in the `Qt Maintenance Tool`_, which only
downloads the wheels, and the `qtpip`_ tool installs them with ``pip``.
The Maintenance Tool does not install the wheels itself. The reason is that the
Python workflow considers virtual environments as volatile: people remove and
create them often, so reinstalling or updating the |project| packages
is normal. The tool would need people to select or create a Python virtual
environment in a separate location for each installation.

.. _`Qt Licensing`: https://www.qt.io/licensing/
.. _`Qt Account`: https://account.qt.io
.. _`Qt Maintenance Tool`: https://doc.qt.io/qt-6/qt-online-installation.html
.. _`Qt Creator`: https://www.qt.io/product/development-tools
.. _`qtpip`: https://pypi.org/project/qtpip/
.. _`pip`: https://pypi.org/project/pip/

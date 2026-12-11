.. _deployment-guides:

Deployment
==========

Deploying or freezing an application is an important part of a Python project.
It means that you bundle all required resources, so that the application finds everything it needs
to run on a client's machine.
However, most large projects are not based on a single Python file, so distributing these
applications can be a challenge.

Here are a few distribution options that you can use:

#. Send a normal ZIP file with the application's content.
#. Build a proper `Python package (wheel) <https://packaging.python.org/>`_.
#. Freeze the application into a single binary file or directory.
#. Provide a native installer (msi, dmg).

If you consider option 3, we recommend ``pyside6-deploy``. Starting with 6.4, we ship
this tool with |project|. It is based on `Nuitka <https://nuitka.net/>`_, and it deploys your
PySide6 application to all desktop platforms: Windows, Linux, and macOS. It is easier to use than
the other tools, because it finds the Qt modules and plugins that your application needs and
bundles only those.

``pyside6-deploy`` is also different from the other tools in this page. It compiles your
Python code to C code, as a C extension, and links it with ``libpython`` to make the native
executable.
The other tools are *freezers*. A freezer creates an executable that contains the
Python interpreter and your application as ``.pyc`` files (Python bytecode), and the interpreter
runs this bytecode when the application starts.

For more information, see these pages:

* :ref:`pyside6-deploy` for desktop platforms,
* :ref:`pyside6-android-deploy` for Android,
* :ref:`pyside6-ios-deploy` for iOS.

You can also use other popular deployment tools:

* `PyInstaller`_
* `cx_Freeze`_
* `py2exe`_
* `py2app`_
* `briefcase`_

.. _PyInstaller: https://www.pyinstaller.org/
.. _cx_Freeze: https://marcelotduarte.github.io/cx_Freeze/
.. _py2exe: https://www.py2exe.org/
.. _py2app: https://py2app.readthedocs.io/en/latest/
.. _briefcase: https://briefcase.readthedocs.io

|project| is a cross-platform framework, so we focus on solutions for the three major platforms
that Qt supports: Windows, Linux, and macOS.

The following table summarizes the platform support for those packaging tools:

.. raw:: html

    <table class="docutils align-default">
      <thead>
        <tr>
          <th class="head">Name</th>
          <th class="head">License</th>
          <th class="head">Qt 6</th>
          <th class="head">Qt 5</th>
          <th class="head">Linux</th>
          <th class="head">macOS</th>
          <th class="head">Windows</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><p>PyInstaller</p></td>
          <td><p>GPL</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
        </tr>
        <tr>
          <td><p>cx_Freeze</p></td>
          <td><p>MIT</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
        </tr>
        <tr>
          <td><p>py2exe</p></td>
          <td><p>MIT</p></td>
          <td><p style="color: green;">partial</p></td>
          <td><p style="color: green;">partial</p></td>
          <td><p style="color: red;">no</p></td>
          <td><p style="color: red;">no</p></td>
          <td><p style="color: green;">yes</p></td>
        </tr>
        <tr>
          <td><p>py2app</p></td>
          <td><p>MIT</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: red;">no</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: red;">no</p></td>
        </tr>
        <tr>
          <td><p>briefcase</p></td>
          <td><p>BSD3</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
        </tr>
        <tr>
          <td><p>Nuitka</p></td>
          <td><p>MIT</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
          <td><p style="color: green;">yes</p></td>
        </tr>
      </tbody>
    </table>

Notice that only *cx_Freeze*, *briefcase*, *PyInstaller*, and *Nuitka* meet our cross-platform requirement.

These are command-line tools, so you need special hooks or scripts to handle resources
such as images, icons, and meta-information before you add them to your package. In addition,
these tools do not offer a mechanism to update your application packages.

To create update packages, use `PyUpdater <https://www.pyupdater.org/>`_, a tool
built around PyInstaller.

Here is a set of tutorials on how to use these tools:

.. toctree::
    :name: mastertoc
    :maxdepth: 2

    deployment-pyside6-deploy.rst
    deployment-pyside6-android-deploy.rst
    deployment-pyside6-ios-deploy.rst
    deployment-pyinstaller.rst
    deployment-cxfreeze.rst
    deployment-briefcase.rst
    deployment-py2exe.rst
    deployment-nuitka.rst

|project| & Briefcase
#######################

`Briefcase <https://briefcase.readthedocs.io>`_ is a packaging tool that lets
you create a standalone package for a Python application. It supports the
following installer formats:

* ``.app`` application bundle for macOS
* MSI installer for Windows
* AppImage for Linux

For all the details, see the `official documentation
<https://briefcase.readthedocs.io/en/latest/index.html>`_.

Preparation
===========

Install ``Briefcase`` with **pip**::

    pip install briefcase

If you use a virtual environment, remember to activate it before installing ``Briefcase``.

You also need Docker on Linux and `WixToolset`_ on Windows.

.. _`WixToolset`: https://wixtoolset.org/

Create a project
================

Run the following command and answer the questions to get started::

    briefcase new

Make sure that you choose |pymodname| as the **GUI toolkit choice**.
Your |pymodname| application is now configured.

To set up an existing project by hand, add a ``[tool.briefcase]`` section to your
``pyproject.toml`` file, and list ``pyside6`` in the ``requires`` key of your application
section, for example::

    requires = ['pyside6==6.12.1']

See the Briefcase documentation for all the configuration options.

Build the package
=================

Run the following commands from the project directory::

    briefcase create    # Create the platform project and add the required packages
    briefcase build     # Build the application
    briefcase run       # Run the application

To run your project in ``dev`` mode, without packaging the source code, use
``briefcase dev``.

To create an installer for Windows and macOS, run::

    briefcase package

On macOS, you can add ``--no-sign`` to skip signing the package. For more information
about signing, see the `documentation
<https://briefcase.readthedocs.io/en/latest/how-to/code-signing/index.html>`_.

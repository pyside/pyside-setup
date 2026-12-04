.. _Build-Provenance-And-SBOM:

Build Provenance and SBOMs
==========================

This page explains where to find the source code, checksums, build information
and Software Bills of Materials (SBOMs) for official |project| wheels. It also
explains what these records cover when a wheel is included in an application.

This page provides technical information. It does not say that a particular
application complies with a license or law, and it is not legal advice. The
records can help with software-supply-chain assessments, including work related
to the EU Cyber Resilience Act (CRA), but they do not by themselves fulfill the
requirements that apply to a product or organization.

.. important::

   The official wheels contain the original Qt binaries and plugins from the
   official Qt build, the same build that the *Qt Online Installer* ships for
   that version. The |project| packaging process does not change the Qt
   source code or those binaries. PySide6 and Shiboken6 are built separately by
   Qt's CI system, Coin, from the matching |project| release sources.

Which Record Answers Which Question
-----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 24 38 38

   * - Record
     - What it identifies
     - Where to find it
   * - Wheel SHA-256
     - The exact published ``.whl`` file
     - The download details on PyPI and the release page on `download.qt.io`_
   * - Source revision
     - The source code at a Git commit
     - The ``v<version>`` tag in `pyside-setup`_
   * - Source archive SHA-256
     - The exact downloaded source archive
     - The archive's ``.sha256`` file on `download.qt.io`_
   * - Coin task
     - The public build job, its log and its resolved build settings
     - The `Coin task records`_
   * - SBOM
     - The files, components and dependencies declared by a build; preliminary
       SBOMs are incomplete
     - The wheel's ``.dist-info/sboms`` directory, where available

Keep the checksums of the files you actually used. A checksum from a different
archive, platform or unpacked file cannot replace them.

Finding the Source Revision
---------------------------

Start with the version in the wheel name. For example,
``pyside6_essentials-6.12.1-cp310-abi3-win_amd64.whl`` is the 6.12.1 release of
PySide6 Essentials.

* **PySide6 and Shiboken6:** the archive in the matching ``PySide6-<version>-src``
  directory under `Qt for Python releases`_, or the ``v<version>`` tag in
  `pyside-setup`_. The published source for a version is the source of the
  official wheels, with no additional patches. The bindings are generated
  during the build from the typesystems and generator inputs in that source,
  and are not modified after generation.
* **Qt libraries and plugins:** the Qt source release of the same version on
  `Qt releases`_, or the release tags in the Qt module repositories. A wheel
  can contain several Qt modules, so collect the sources of each module. The
  qtbase archive alone does not cover modules such as Qt QML or Qt Quick. To
  see which modules a wheel contains, see :ref:`package_details` or list the
  ``Qt6*`` libraries inside the wheel.

There is no single archive that bundles all corresponding sources and notices
for a wheel. Combine the |project| source archive with the Qt module sources
listed above.

To get the pyside-setup commit SHA from a Git checkout:

.. code-block:: console

   git fetch --tags
   git rev-parse v6.12.1^{}

Replace ``6.12.1`` with the wheel version. This commit SHA is different from the
SHA-256 of a downloaded source archive.

Finding the Qt Revisions Used for a Release
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The dependency files in the ``v<version>`` tag of `pyside-setup`_ list the Qt
repositories that the release was built against. They stay available after the
`Coin task records`_ have been removed. The file depends on the release:

* **6.12 and later:** ``dependencies.yaml`` in the repository root. It lists
  the Qt module repositories that |project| depends on, each with the ``ref``
  (a Git commit SHA) that was used. Only leaf modules are listed. The Qt
  modules that they depend on come with them. The ``qt5`` entry in
  ``coin/product_dependencies.yaml`` does not pin these modules. It selects
  the ``qt5`` revision from which Coin provisions the build machine.
* **Before 6.12:** ``coin/dependencies.yaml``. Its ``qt5`` entry gives the
  commit of the Qt supermodule, which selects the revision of each Qt module
  listed in the file.

To print the files for a release:

.. code-block:: console

   git show v6.12.1:dependencies.yaml
   git show v6.12.1:coin/product_dependencies.yaml
   git show v6.8.3:coin/dependencies.yaml

These files list source revisions only. They do not contain compiler or tool
versions.

Finding the Build Configuration
-------------------------------

The build configuration is the compiler, tool versions, enabled features and
dependencies used for a wheel. The `Coin task records`_ are public and contain
the build commands and logs for PySide6 and Shiboken6. The Qt build records
cover the native Qt libraries. Coin removes the logs of older releases, so they
may not be available.

To find the release build, filter the Coin records by the release branch, then
find the passed *Integration* whose revision matches the release tag. Open its
*Packaging* work item for the wheel's platform and compiler, and read the
*Build* log. Coin does not map wheel SHA-256 values to tasks, so identify the
build by release tag, platform and compiler, and keep the wheel checksum.

A release tag identifies the source code, a wheel checksum identifies the wheel
file, and a CI log records how the build ran. None of them guarantees that
another build produces identical bytes.

SBOMs in the Wheels
-------------------

The build can produce SBOMs with the ``--sbom`` option, see
:ref:`generating_sboms`. Starting with 6.12.1, official wheels include them in
the ``.dist-info/sboms`` directory, as specified by `PEP 770`_, in the SPDX 2.3
and CycloneDX 1.6 formats. They are in these wheels: ``PySide6_Essentials``,
``PySide6_Addons``, ``PySide6_WebEngine``, ``PySide6_Pdf``, ``shiboken6`` and
``shiboken6_generator``. The ``PySide6`` meta wheel and the examples wheel have
none, and neither do releases before 6.12.1.

The 6.12.1 SBOMs are **preliminary**:

* File entries include SHA-1 checksums only.
* License information is not complete.
* The wheel SBOMs reference the Qt modules, but the SBOM of each Qt module is
  not included in the wheel. These are expected in a follow-up release.

Progress is tracked in `PYSIDE-3366`_. Because the Qt binaries in the wheels
come from the same build as the *Qt Online Installer*, the Qt module SBOMs of
that version and platform describe them. Those SBOMs do not describe the
PySide6 and Shiboken6 files, which the wheel SBOMs cover.

A dependency listed in a build SBOM is not necessarily a file shipped in the
wheel. For example, the 6.12.1 wheel SBOMs list NumPy for the Shiboken runtime
build and Clang for the Shiboken generator.

``LicenseRef-Qt-Commercial`` in an SPDX expression identifies the commercial Qt
licensing option. It does not mean that you have a commercial license. See
`Qt Licensing`_ for the available options.

.. _provenance-bundled:

Third-Party and Bundled Binaries
--------------------------------

The Qt libraries in the wheels are external dependencies of |project|. Their
third-party components and notices belong to the corresponding Qt modules, see
`Licenses Used in Qt`_ and the `SBOM documentation`_. |project| has no
wheel-specific build record for these components. Do not infer a version from
the Qt or PySide6 version, or from a version declared in the Qt source tree.
Send questions about their build inputs or notices to the `QTBUG project`_,
under the component of the Qt module.

The following table shows examples of components that users often ask about.
It is not a complete list. The same rule applies to every component inside the
Qt binaries.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Component
     - What we can say
   * - ``opengl32sw.dll`` (Mesa, LLVM)
     - Software OpenGL renderer supplied by Qt's build. We have no build
       provenance for it.
   * - Microsoft runtime files (CRT)
     - Supplied by Microsoft. See Microsoft's redistribution terms.
   * - FFmpeg libraries (Qt Multimedia)
     - Built by Qt as part of Qt Multimedia.
   * - Image format plugins (libjpeg-turbo, libtiff, libwebp, zlib)
     - Built by Qt. The Qt module records are the source of version
       information.
   * - Qt PDF (PDFium)
     - Sources are in the qtwebengine repository, under
       ``src/3rdparty/chromium/pdf/pdfium/``. The 6.12.1 ``PySide6_Pdf`` SBOM
       references the ``qtpdf`` module SBOM but has no PDFium entry.
   * - Qt WebEngine (Chromium)
     - Sources and notices are in the qtwebengine repository.
   * - Qt translations (``.qm`` files)
     - From the qttranslations module of the same Qt build.

Publishing an Application SBOM
------------------------------

A wheel SBOM describes only the original wheel. It does not describe your
application, the Python interpreter you ship, other Python packages, the part of
the wheel your packager copied, or changes made while packaging or signing.

When a deployment tool such as pyside6-deploy, PyInstaller or Nuitka copies
files from a wheel, the wheel checksum no longer identifies the result. For an
application SBOM:

* List the application and every component shipped with it.
* Use the wheel SBOM as one input, together with the Python interpreter, other
  Python packages and operating-system components.
* Record the original wheel name, version and SHA-256, and also calculate
  checksums of the files in the final bundle.
* Link or merge the two records. They do not replace each other. SPDX and
  CycloneDX tools can combine them.

For releases before 6.12.1, record the exact wheel name, version and SHA-256.

Building Compatible Replacements
--------------------------------

The :ref:`buildingfromsource` instructions explain how to build PySide6 and
Shiboken6. The Qt documentation explains how to build Qt. A replacement must
match the platform, compiler, Qt version, binary interface and plugins. The
same source version does not prove compatibility, so test the replacement in
the deployed application and keep its source revision, build settings and
checksums.

Requests for Missing Records
----------------------------

If you cannot find the information in the release sources, Coin or the SBOM,
open an issue in the `PYSIDE project`_. Include the wheel filenames and
SHA-256 values, the operating system and architecture, the PySide6 and Qt
versions, and the specific record that is missing. Do not ask for a licensing
conclusion. Questions about components inside Qt binaries go to the
`QTBUG project`_.

.. _`download.qt.io`: https://download.qt.io/official_releases/QtForPython/
.. _`Qt releases`: https://download.qt.io/official_releases/qt/
.. _`Qt for Python releases`: https://download.qt.io/official_releases/QtForPython/
.. _`pyside-setup`: https://code.qt.io/cgit/pyside/pyside-setup.git/
.. _`Coin task records`: https://testresults.qt.io/coin/tasks?project=pyside%2Fpyside-setup
.. _`PEP 770`: https://peps.python.org/pep-0770/
.. _`PYSIDE-3366`: https://qt-project.atlassian.net/browse/PYSIDE-3366
.. _`SBOM documentation`: https://doc.qt.io/qt-6/sbom.html
.. _`Licenses Used in Qt`: https://doc.qt.io/qt-6/licenses-used-in-qt.html
.. _`Qt Licensing`: https://www.qt.io/licensing/
.. _`PYSIDE project`: https://qt-project.atlassian.net/browse/PYSIDE
.. _`QTBUG project`: https://qt-project.atlassian.net/browse/QTBUG

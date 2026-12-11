|project| & py2exe
##################

To deploy an application with py2exe, you must write a small ``setup.py`` file.
It is explained in the `Tutorial <https://www.py2exe.org/index.cgi/Tutorial>`_.

py2exe is not aware of Qt. It only copies the dependent libraries
of the application to the ``dist`` directory, so the plugins, QML imports,
and translations of Qt are missing.

You must copy them manually after you run py2exe.
To do this, run the ``windeployqt`` tool
from the Qt SDK on the Qt libraries present in the ``dist`` directory,
for example::

   windeployqt dist\Qt6Widgets.dll

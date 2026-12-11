.. _distribution:

Distributing Your Application to Other Systems/Platforms
========================================================

After developing a couple of applications, you might want to distribute them to
other users. In case you do not have much experience with Python packages, you
might have even asked: *How do I create a Python executable?*

If you come from compiled programming languages, deployment is something
almost trivial, but for Python it is a bit more difficult.

The deployment process for Python applications is called "freezing". It means
distributing the content of your virtual environment to other users.

.. important:: |project| does not yet support WebAssembly. For Android and iOS,
   use :ref:`pyside6-android-deploy` and :ref:`pyside6-ios-deploy`.

.. note:: For embedded systems, you currently need to build |project| for your
   target platform, and deploy the installation alongside your application.

Reproducible deployment
-----------------------

A common approach is to only provide a ``requirements.txt`` file, where you
state your dependencies. Users would need to install them from there
to run your application.

For example, imagine I have a project with two dependencies, ``module_a`` and
``module_b``, which I use in my ``main.py`` file. So my structure is:

.. code-block:: python

    # Content of the main.py file
    from module_a import something
    import module_b

    # ...

So the ``requirements.txt`` for my application would look like this::

    module_a
    module_b

Later, when a user wants to execute your ``main.py``, the dependencies
must be installed using :command:`pip install -r requirements.txt`
in a new virtual environment.

.. important:: Note that this approach includes sharing your code
   so it does not work if you want to hide the code of your application.

Freezing Your Application
-------------------------

This is the most common approach for users to distribute their applications
and even though the code is still available for the end user, it is a bit more
difficult to retrieve it.

You can find a series of tutorials based on the most popular tools that
allow Python users to freeze and distribute applications in our
:ref:`deployment-guides` section.

Compiling Python
----------------

Even though Python does not natively support compilation, there are
complementary tools that let you achieve this.
The :ref:`pyside6-deploy` tool uses `Nuitka <https://nuitka.net/>`_ to compile
your Python code to a C extension. See the :ref:`deployment-guides` section for details.

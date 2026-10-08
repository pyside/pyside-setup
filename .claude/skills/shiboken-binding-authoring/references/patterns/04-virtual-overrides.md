# 4. Virtual method that Python overrides

With output parameters: use the conversion-rule form in `01-output-parameters.md`. If you reach for names such
as `pyResult` or `ownerClassName` from generated code, you have left the documented route. Stop and
use the conversion-rule form.

Alternative: a generated override caller. Use it when a Python override should return a plain
value instead of a tuple. `python-override="true"` on an `add-function` makes shiboken write a
static C++ function that calls the override and converts its result. A `shell` snippet calls it.

```xml
<modify-function signature="read(int&amp;)const">
    <modify-argument index="1"><remove-argument/></modify-argument>
    <modify-argument index="return" pyi-type="int">
        <replace-type modified-type="PyObject"/>
    </modify-argument>
    <!-- Python calls C++: read() returns the value -->
    <inject-code class="target" position="beginning">
    int value_ = 0;
    %CPPSELF.%FUNCTION_NAME(value_);
    %PYARG_0 = %CONVERTTOPYTHON[int](value_);
    </inject-code>
    <!-- C++ calls the Python override: def read(self): return 20 -->
    <inject-code class="shell" position="override">
    %1 = readPyOverride(gil, pyOverride.object());
    return;
    </inject-code>
</modify-function>
<add-function signature="readPyOverride()" return-type="int" python-override="true"/>
```

- `gil` and `pyOverride` are the documented arguments at this position. `%1` expands to the C++
  parameter. The helper name is free and does not appear in Python.
- The `shell` snippet covers only the override. Without the `target` part a direct call keeps the
  C++ shape: `Sensor().read(1)` returned `None`. With it, `Base.read(self)` inside an override
  also works.
- The result still passes the generated check. An override that returned `"x"` gave a
  `RuntimeWarning` and C++ got 0. An exception raised in the override reached the Python caller.

With a pointer return: the generator's own check of the override result runs before your injected
code. A wrong type only gives a `RuntimeWarning` and a null pointer. `None` passes as a null pointer
and crashes later when C++ dereferences it. Bypass the pre-check with
`replace-type modified-type="PyObject"` and validate in the conversion rule:

```xml
<modify-function signature="clone()">
    <modify-argument index="return" pyi-type="mymodule.Item">
        <replace-type modified-type="PyObject"/>
        <!-- Python-call side: caller owns the new object -->
        <define-ownership class="target" owner="target"/>
        <!-- override side: C++ deletes what Python returns -->
        <define-ownership class="native" owner="c++"/>
        <conversion-rule>
            <target-to-native>
                <add-conversion>
                ::Item *%out = nullptr;
                if (%PYARG_0 == Py_None || !%CHECKTYPE[Item *](%PYARG_0)) {
                    PyErr_SetString(PyExc_TypeError, "clone() must return an Item");
                    Shiboken::Errors::storeErrorOrPrint();
                } else if (!Shiboken::Object::hasOwnership(
                               reinterpret_cast&lt;SbkObject *&gt;(%PYARG_0))) {
                    PyErr_SetString(PyExc_ValueError,
                                    "clone() must return a new Item that Python owns");
                    Shiboken::Errors::storeErrorOrPrint();
                } else {
                    %out = %CONVERTTOCPP[Item *](%PYARG_0);
                }
                </add-conversion>
            </target-to-native>
            <native-to-target>
                %PYARG_0 = %CONVERTTOPYTHON[Item *](%0);
            </native-to-target>
        </conversion-rule>
    </modify-argument>
</modify-function>
```

Both `define-ownership` lines need evidence of who deletes the result on each side.
Ask only if that ownership contract is unresolved.

The `hasOwnership` check matters because the generated code gives up Python's ownership of whatever
the override returned. An object another owner already holds would then be deleted twice.

`hasOwnership` does not catch an override that returns `self`. When Python created the object being
cloned and still holds it, Python owns it, so the check passes. The caller then adopts an object it
does not own. Compare the converted pointer with `this` as well. The generated code also releases
Python's ownership of a rejected result when `define-ownership class="native" owner="c++"` is set.
To avoid that, write the override by hand with `<inject-code class="shell" position="override">`,
check the result, compare it with `this`, and return before any ownership transfer on a rejection.
Test it: an override that returns `self` must raise, and the object must still be freed once.

On a bad result the recipe leaves `%out` null and stores an error. That is only safe when the C++
caller checks for a Python error or throws, so the half-built state is discarded. If the library
keeps the null pointer and carries on (for example in a C++ thread, where the error is only
printed), it crashes later. Read the caller and tell the user which case applies.

With a scalar return (`int`, `bool`, `double`): the same pre-check runs first. A wrong type from the
override gives only a `RuntimeWarning` and the value 0, so the C++ caller gets a made-up number.
Bypass it the same way, and raise a Python error:

```xml
<modify-function signature="score(const Item&amp;)const">
    <modify-argument index="return" pyi-type="int">
        <replace-type modified-type="PyObject"/>
        <conversion-rule>
            <target-to-native>
                <add-conversion>
                int %out = 0;
                if (PyLong_Check(%PYARG_0)) {
                    const long _v = PyLong_AsLong(%PYARG_0);
                    if (_v == -1 &amp;&amp; PyErr_Occurred()) {
                        Shiboken::Errors::storeErrorOrPrint();
                    } else if (long(int(_v)) != _v) {
                        PyErr_SetString(PyExc_OverflowError,
                                        "score() result does not fit in an int");
                        Shiboken::Errors::storeErrorOrPrint();
                    } else {
                        %out = int(_v);
                    }
                } else {
                    PyErr_SetString(PyExc_TypeError, "score() must return an int");
                    Shiboken::Errors::storeErrorOrPrint();
                }
                </add-conversion>
            </target-to-native>
            <native-to-target>
            %PYARG_0 = PyLong_FromLong(%0);
            </native-to-target>
        </conversion-rule>
    </modify-argument>
</modify-function>
```

When the override is reached from a Python call such as `board.totalScore()`, the stored error is
raised at that call. In a C++ thread it is only printed, and `%out` stays 0. Ask the user whether
that is acceptable. Test with `"text"`, `None`, `3.5` and a number above the `int` range. Check that
`Base().score(x)` called directly from Python still returns the C++ value.

A virtual that returns a container by pointer or reference needs the same bypass. Check the Python
result with `pythonToCppReferenceConversion(...).isValue()` or reject anything but the type you
expect. A pointer into a temporary is not valid: C++ read garbage when a Python list was returned
through a `std::list<int>*` return.

# 1. Output parameters (`T *`, `T &`, `bool *ok`)

Typical Python shape: `(return_value, out1, out2)`. Use the required shape or resolve an open
choice as described in [decision handling](./judgment-calls.md).

For a function that also may be overridden in Python, use the conversion-rule form. It works for the
direct call and for a Python override. This is the recommended form.

```xml
<template name="read_locals">
    bool _ok_local;
    bool *%2 = &amp;_ok_local;
</template>
<template name="read_to_python">
    %PYARG_0 = PyTuple_New(2);
    PyTuple_SetItem(%PYARG_0, 0, %CONVERTTOPYTHON[%RETURN_TYPE](%0));
    PyTuple_SetItem(%PYARG_0, 1, %CONVERTTOPYTHON[bool](*%2));
</template>
<modify-function signature="read(Point*,bool*)">
    <modify-argument index="2">
        <remove-argument/>
        <conversion-rule class="native">
            <insert-template name="read_locals"/>
        </conversion-rule>
    </modify-argument>
    <modify-argument index="return" pyi-type="Tuple[int, bool]">
        <replace-type modified-type="PySequence"/>
        <conversion-rule>
            <target-to-native>
                <add-conversion>
                Shiboken::AutoDecRef _py_ret_(PySequence_GetItem(%PYARG_0, 0));
                Shiboken::AutoDecRef _py_ok_(PySequence_GetItem(%PYARG_0, 1));
                *%2 = %CONVERTTOCPP[bool](_py_ok_);
                %RETURN_TYPE %out = %CONVERTTOCPP[%RETURN_TYPE](_py_ret_);
                </add-conversion>
            </target-to-native>
            <native-to-target>
                <insert-template name="read_to_python"/>
            </native-to-target>
        </conversion-rule>
    </modify-argument>
</modify-function>
```

`native-to-target` builds the tuple when Python calls C++. `target-to-native` parses the tuple when
C++ calls a Python override.

Rules for this form:

- `index` and `%N` always count the original C++ arguments. With `measure(double *w, double *h)` the
  outputs are `%1` and `%2`, not `%2` and `%3`. A wrong index stops the generator with
  `Argument number N out of range`.
- Every removed output argument needs its own `remove-argument` and its own
  `conversion-rule class="native"` that declares its local. One rule on the first argument is not
  enough: the generator stops with
  `There is no code injection calling the function. There is no conversion rule.`
- In `target-to-native`, check what Python returned. An override that returns a short tuple, `None`
  or the wrong type must not crash the process. Check `PySequence_Size`, check each
  `PySequence_GetItem` result for null, raise `ValueError` on failure, and leave `%out` at a safe
  value.

Two outputs with the checks (`bool measure(double *w, double *h)`):

```xml
<template name="measure_w">double _w = 0; double *%1 = &amp;_w;</template>
<template name="measure_h">double _h = 0; double *%2 = &amp;_h;</template>
<template name="measure_to_python">
    %PYARG_0 = PyTuple_New(3);
    PyTuple_SetItem(%PYARG_0, 0, %CONVERTTOPYTHON[bool](%0));
    PyTuple_SetItem(%PYARG_0, 1, %CONVERTTOPYTHON[double](*%1));
    PyTuple_SetItem(%PYARG_0, 2, %CONVERTTOPYTHON[double](*%2));
</template>
<modify-function signature="measure(double*,double*)">
    <modify-argument index="1">
        <remove-argument/>
        <conversion-rule class="native"><insert-template name="measure_w"/></conversion-rule>
    </modify-argument>
    <modify-argument index="2">
        <remove-argument/>
        <conversion-rule class="native"><insert-template name="measure_h"/></conversion-rule>
    </modify-argument>
    <modify-argument index="return" pyi-type="Tuple[bool, float, float]">
        <replace-type modified-type="PySequence"/>
        <conversion-rule>
            <target-to-native>
                <add-conversion>
                bool %out = false;
                if (PySequence_Size(%PYARG_0) != 3) {
                    PyErr_SetString(PyExc_ValueError, "measure() must return (bool, float, float)");
                    Shiboken::Errors::storeErrorOrPrint();
                } else {
                    Shiboken::AutoDecRef _ok_(PySequence_GetItem(%PYARG_0, 0));
                    Shiboken::AutoDecRef _w_(PySequence_GetItem(%PYARG_0, 1));
                    Shiboken::AutoDecRef _h_(PySequence_GetItem(%PYARG_0, 2));
                    if (!_ok_.isNull() &amp;&amp; !_w_.isNull() &amp;&amp; !_h_.isNull()) {
                        *%1 = %CONVERTTOCPP[double](_w_);
                        *%2 = %CONVERTTOCPP[double](_h_);
                        %out = %CONVERTTOCPP[bool](_ok_);
                    }
                }
                </add-conversion>
            </target-to-native>
            <native-to-target>
                <insert-template name="measure_to_python"/>
            </native-to-target>
        </conversion-rule>
    </modify-argument>
</modify-function>
```

`storeErrorOrPrint` keeps the error for the Python code that started the call chain. When Python
called a C++ function that called the override, the `ValueError` is raised at that outer call.

For a simple non-virtual function you can instead remove the arguments and write the call yourself:

```xml
<modify-function signature="parse(const char*,int*,int*)const">
    <modify-argument index="return" pyi-type="Tuple[bool, int, int]">
        <replace-type modified-type="PyObject"/>
    </modify-argument>
    <modify-argument index="2"><remove-argument/></modify-argument>
    <modify-argument index="3"><remove-argument/></modify-argument>
    <inject-code class="target" position="beginning">
        int _line = 0, _col = 0;
        bool _ok = %CPPSELF.%FUNCTION_NAME(%1, &amp;_line, &amp;_col);
        %PYARG_0 = Py_BuildValue("(Oii)", _ok ? Py_True : Py_False, _line, _col);
    </inject-code>
</modify-function>
```

Do not use this form on a virtual function: a Python override then has no path back to C++.

An argument that is both input and output (`QString *selected`) needs `replace-type` to the value
type plus a `replace-default-expression`, and the call code takes its address.

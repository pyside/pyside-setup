# 3. Callbacks (`std::function`, functors, function pointers)

shiboken skips function pointers and has no built-in `std::function`. The function appears in a
reject log, not in the binding.

Remove the original, add a version that takes a Python callable. Keep the callable alive with
`Shiboken::PyObjectHolder`. It is copyable, increments on copy and takes the GIL when it destroys
the reference.

```xml
<modify-function signature="^setHandler\(.*\)$" remove="all"/>
<add-function signature="setHandler(PyObject*@handler@)">
    <inject-code class="target" position="beginning">
        if (%PYARG_1 == Py_None) {
            %CPPSELF.%FUNCTION_NAME(std::function&lt;void(const Event &amp;)&gt;{});
        } else if (!PyCallable_Check(%PYARG_1)) {
            PyErr_SetString(PyExc_TypeError, "handler must be callable or None");
            return nullptr;
        } else {
            Shiboken::PyObjectHolder holder(%PYARG_1);
            %CPPSELF.%FUNCTION_NAME([holder](const Event &amp;e) {
                Shiboken::GilState state;
                Shiboken::AutoDecRef arg(%CONVERTTOPYTHON[Event](e));
                Shiboken::AutoDecRef ret(PyObject_CallFunctionObjArgs(holder.object(),
                                                                   arg.object(), nullptr));
                if (ret.isNull())
                    PyErr_Print();
            });
        }
    </inject-code>
</add-function>
```

Resolve these behaviours from requirements or the decision policy above:

- `None` clears the handler.
- What happens when the callback raises. Two behaviours exist and they are different:
  - `PyErr_Print()` prints the traceback and swallows the error. The C++ caller continues. Caveat:
    if the callback raises `SystemExit`, `PyErr_Print()` ends the process.
  - `Shiboken::Errors::storeErrorOrPrint()` keeps the error. When the call chain began in Python,
    the error is raised again at that Python call. It prints only when no Python frame started the
    chain (for example a worker thread).

Use only stable-ABI calls when the module targets the stable ABI, which is the case with the
standard wheels (see `cmake.md`). `PyObject_CallOneArg` is not available there. Use
`PyObject_CallFunctionObjArgs`.

For a C function pointer with no user-data argument you need a static `PyObject *` and a C
trampoline defined with `inject-code class="native" position="beginning"` at class or module level.
That limits you to one registered callback. Say so.

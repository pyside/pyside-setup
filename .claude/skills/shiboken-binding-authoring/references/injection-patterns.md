# When shiboken cannot bind an API by itself

Shiboken wraps most classes with no code from you. It cannot decide what a pointer means, so some
C++ shapes need hand-written code. This file lists those shapes, the smallest working mechanism for
each, and the mistakes that cause leaks and crashes.

## The ladder

Climb only as far as you must. Stop at the first rung that works.

1. Plain declaration (`object-type`, `value-type`, `enum-type`).
2. Attributes on `modify-argument`: `remove-argument`, `replace-default-expression`, `<array/>`,
   `no-null-pointer`, `define-ownership`, `parent`, `reference-count`, `pyi-type`.
3. Attributes on `modify-function`: `allow-thread`, `exception-handling`, `overload-number`,
   `rename`, `remove`.
4. `conversion-rule` on an argument, a return value or a primitive type.
5. `add-function` with a hand-written body.
6. `inject-code` on an existing function.

For rungs 4 to 6, establish the Python signature and error/lifetime semantics first. Reuse
requirements already given; ask only about unresolved choices. In unattended work, record one
UNCONFIRMED decision per behaviour and proceed where source evidence supports it. See
[decision handling](./judgment-calls.md).

Recipes below are starting patterns, not guarantees across versions. Check generated placement
and compile the smallest affected wrapper before relying on a conversion or injection.

## Types with no entry

A function whose argument or return type has no type entry is dropped from the binding. The only
record is the reject log. Typical offenders: `std::size_t`, `std::function`, `std::optional<T>`, a
typedef to a standard type, a class the typesystem does not list.

Symptom to know: a `modify-function` for such a function prints
`signature '...' not found. No candidates were found.` and the member list does not contain the
function at all. The signature is not wrong. The function was dropped. Open
`mjb_rejected_functions.log` and read the `Unmatched argument type` and `Unmatched return type`
entries first.

Fix each one with a type entry (`primitive-type`, `container-type`, `typedef-type`, a class
declaration) or reject the function on purpose and tell the user.

## Placeholders

Use these. They are stable. Names seen only in generated `.cpp` files are not.

- `%CPPSELF`
  - Meaning: The C++ object. Write `%CPPSELF.%FUNCTION_NAME(...)` to call the function. In
    comparison operators it is a reference.
- `%PYSELF`
  - Meaning: The Python object.
- `%0`
  - Meaning: The C++ return value. In a constructor, the new object pointer.
- `%1` ... `%n`
  - Meaning: C++ arguments, or the default value if the argument was removed.
- `%PYARG_0`
  - Meaning: The Python return value.
- `%PYARG_1` ...
  - Meaning: Python arguments, counted after removed arguments are dropped.
- `%ARGUMENT_NAMES`
  - Meaning: The non-removed arguments, comma separated.
- `%ARG1_TYPE` ...
  - Meaning: C++ type of argument n.
- `%RETURN_TYPE`, `%TYPE`, `%CPPTYPE`
  - Meaning: Return type, class name, class name without namespace.
- `%FUNCTION_NAME`
  - Meaning: The function name.
- `%CONVERTTOPYTHON[T](x)`
  - Meaning: C++ to Python. Returns a new reference. Pass a named variable; a cast expression has been rejected as its
    argument (`known-issues.md`, entry 3).
- `%CONVERTTOCPP[T](o)`
  - Meaning: Python to C++. The type in `[]` is the C++ type produced. Write a pointer as `[T *]`.
    Only `name = %CONVERTTOCPP[T](o);` with spaces around `=` is rewritten to the declared type.
    The variable is always declared with the type in `[]`, and a `*` next to the name is read as a dereference:
    `double *p = %CONVERTTOCPP[double](o);` compiles and crashes.
    Write `T * p = %CONVERTTOCPP[T *](o);`. In `return`, as a call argument or as `x=` the token stays
    unchanged and the code fails to compile.
- `%ISCONVERTIBLE[T](o)`, `%CHECKTYPE[T](o)`
  - Meaning: Implicit-conversion check, exact check.
- `%BEGIN_ALLOW_THREADS`, `%END_ALLOW_THREADS`
  - Meaning: Release and take the GIL. Counts must match.
- `%in`, `%out`, `%INTYPE_n`, `%OUTTYPE_n`
  - Meaning: Inside a `conversion-rule` only; expansion depends on conversion context.
    In a per-argument native rule, `%in` has expanded to a native parameter name, not the Python
    input (`known-issues.md`, entry 4). Use `%PYARG_1` for that Python argument and declare `%out`
    explicitly.

Rules that surprise people:

- If the injected text contains `%CPPSELF.%FUNCTION_NAME(`, shiboken does not write its own call.
  For a static function the same holds for `%TYPE::%FUNCTION_NAME(`. If you remove an argument that
  has no default and you do not inject a call, the generated code contains `#error`.
- Shiboken decides whether to write its own call by searching the injected text. It writes none
  if the text contains `%FUNCTION_NAME(` or the function's own name followed by `(`, even inside a
  string or a comment. A guard such as
  `PyErr_SetString(PyExc_ValueError, "addTask() needs a task that Python owns")` therefore removes
  the call without a warning: `addTask` does nothing, and the generator, the build and the import
  all pass. Either write the call yourself after the guard, `%CPPSELF.%FUNCTION_NAME(%1);`, or keep
  the name and an opening parenthesis out of the text. Open the generated wrapper and check that the
  call is there. Then check the effect in C++ (for example `taskCount()` after `addTask`).
- `$TYPE`, `%REPR_FORMAT` and similar tokens in a `<template>` are your own `<replace from= to=/>`
  tokens, not shiboken variables.
- `class="target"` code runs on the Python-to-C++ call path. `class="native"` code runs when C++
  calls a virtual function that Python overrides for `inject-code`. For argument conversion
  rules, `class="native"` means target-to-native conversion; do not interchange the two uses.

### Argument conversion and injected calls

Open the generated wrapper and check the order of argument conversion and the replacement call, then
compile it. An ordering defect has been seen (`known-issues.md`, entry 5). Do not assume
`<no-null-pointer/>` rejects None for value types (`known-issues.md`, entry 6). Test text inputs
explicitly and guard None if the Python contract disallows it.

## Pseudo-types for add-function

`PyCallable`, `PySequence`, `PyBuffer`, `PyBytes`, `PyUnicode`, `PyObject`, `PyTypeObject`,
`PyPathLike`. Write `@name@` after the type to give the argument a Python keyword name:
`add-function signature="start(PyCallable*@callback@)"`.

## Recipes

Read only the recipe files the API needs. Each file is under `patterns/`.

- `01-output-parameters.md`
  - Use when: a `T *`, `T &` or `bool *ok` argument returns a value.
- `02-pointer-and-length.md`
  - Use when: a function takes a pointer plus a length, a C array or raw memory.
- `03-callbacks.md`
  - Use when: a function takes a `std::function`, a functor or a function pointer.
- `04-virtual-overrides.md`
  - Use when: Python overrides a C++ virtual method. Includes the generated override caller.
- `05-plain-values-and-smart-pointers.md`
  - Use when: a type should act as a plain Python value, a value type needs extra input
    conversions, or an API uses `shared_ptr`, `unique_ptr` or `optional`.
- `06-protocol-methods.md`
  - Use when: a class needs `__len__`, `__getitem__` or another Python protocol method.
- `07-smaller-recipes.md`
  - Use when: blocking calls (GIL release), ownership that depends on run-time state, overloads
    that collapse in Python, names and deprecations, variadic functions, errors and exceptions,
    protected members, opaque handles and platform code, or module setup.

## Helpers to use instead of raw C API

`Shiboken::AutoDecRef`, `Shiboken::GilState`, `Shiboken::PyObjectHolder`,
`Shiboken::ArrayPointer<T>`, `Shiboken::listToArgcArgv`, `Shiboken::Buffer::{getPointer,newObject}`,
`Shiboken::String::*`, `Shiboken::Object::*`,
`Shiboken::Errors::{storeErrorOrPrint,setIndexOutOfBounds}`, `Shiboken::Warnings::warnDeprecated`.

They ship with `libshiboken` and have no ABI promise. The `libshiboken` version must match the
generator version.

## Do not

1. Call any Python API before taking the GIL. `PyCallable_Check` counts.
2. Capture a raw `PyObject *` in a lambda or `std::function`. It leaks, dangles or double-releases
   when the function is copied. Use `Shiboken::PyObjectHolder`.
3. `Py_INCREF` a callable and forget it when C++ rejects it or never calls it.
4. Return `nullptr` with no Python exception set. Set an exception and keep going.
5. Use the result of `PySequence_Fast`, `PyBytes_AsString`, `PyTuple_GetItem`, `PyLong_AsSsize_t` or
   `Shiboken::Buffer::getPointer` without checking it.
6. Leak a new reference: `PyList_Append` and `PyTuple_Pack` do not steal. An unfilled `PyTuple_New`
   slot is null.
7. Send binary data through a NUL-terminated string.
8. Write `%1 = 0` when you mean `*%1 = 0` for an output pointer.
9. Use names from generated code: `pyResult`, `cppSelf`, `self`, `args`, `kwds`, `errInfo`, `break;`
   to leave the generated block, or generated function names.
10. Call non-limited-API functions when the module targets the stable ABI (the standard wheels do).
    `PyObject_CallOneArg` is an example. If a snippet fails to
    compile with `use of undeclared identifier`, look for a stable-ABI replacement first.
11. Swallow a callback error without deciding to. Choose between `PyErr_Print()` and
    `Shiboken::Errors::storeErrorOrPrint()` on purpose. They behave differently (see `patterns/03-callbacks.md`).
12. Trust the shape of a value that Python returns to C++ (an override result). Check size and null,
    raise `ValueError`, never crash.
13. Allocate from a length that came from Python without catching `std::bad_alloc`.
14. Set a `pyi-type` that does not match the real return. A class inside a wrapped namespace needs
    its full path, for example `Optional[mymodule.ns.Item]`, not `Optional[Item]`.
15. Pass user text as a format string.

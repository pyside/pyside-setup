# Smaller recipes (7 to 15)

## 7. Blocking calls

Generated call: `<modify-function signature="wait(int)" allow-thread="yes"/>`. No code.

Hand-written call: wrap it.

```
%BEGIN_ALLOW_THREADS
bool _r = %CPPSELF.%FUNCTION_NAME(%1);
%END_ALLOW_THREADS
```

No Python API call is allowed between the two. Set a flag and act after `%END_ALLOW_THREADS`.

## 8. Ownership that depends on run-time state

Use code only when the declarative tags cannot say it. Examples: a setter that replaces an old
child, a `clear()` that destroys children, a factory that sometimes returns a new object.

- `Shiboken::Object::setParent(parent, child)` and `setParent(nullptr, child)`.
- `Shiboken::Object::releaseOwnership(obj)` and `getOwnership(obj)`.
- `Shiboken::Object::invalidate(obj)` before C++ deletes the object.
- `Shiboken::Object::keepReference(self, "key", obj)` to keep a Python object alive for as long as
  another lives.
- Look up an existing wrapper with `Shiboken::BindingManager::instance().retrieveWrapper(ptr)`.

Place code at `position="beginning"` to act before the call and `position="end"` to act on `%0` or
`%PYARG_0` after it. Quote the source evidence in a comment.

## 9. Overloads that collapse in Python

`int`, `float` and `unsigned` overloads can collide. First try `overload-number` on every overload
of the function. If that is not enough, remove one and add a differently named function with
`add-function`. A constructor from another Python type: `%0 = new %TYPE(...)` in the injected body
and `return -1` on error.

## 10. Names and deprecations

A name that is reserved in Python: `rename="name_"`. A deprecated alias: `add-function` whose body
warns and forwards.

```
if (PyErr_WarnEx(PyExc_DeprecationWarning, "use run() instead", 1) < 0)
    return nullptr;
```

## 11. Variadic and printf-style functions

Add a fixed-argument function that passes a literal format: `%FUNCTION_NAME("%s", %1);`. Never pass
user text as the format.

## 12. Errors and exceptions

- C++ exceptions thrown by the call shiboken generates: `exception-handling="auto-on"` on the
  function or the typesystem. No code. It does not cover code you write in `inject-code` or
  `add-function`. No `catch` is generated around injected code. Catch inside the injected code and
  set a Python exception.
- A failure signalled by a return value: inject at `position="end"`, test `%0`, set the error with
  `PyErr_SetString`, return the failure value.
- Failure value by context: `nullptr` for methods, `-1` for constructors and setters.

## 13. Protected members

Inject a `using` declaration into a subclass at `class="native" position="wrapper-declaration"`.
Handle both settings of `--avoid-protected-hack`.

## 14. Opaque handles and platform code

`void *` handles: `PyLong_FromVoidPtr` and `PyLong_AsVoidPtr`. Guard platform-only calls with the
preprocessor inside the snippet.

## 15. Module setup

Typesystem-level `inject-code class="target" position="end"`. A local named `module` is in scope.
Use it for module constants and atexit hooks.

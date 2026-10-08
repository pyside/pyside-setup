# Known issues

Each entry says which release it was seen in, what happened, a repro if one was recorded, and a
workaround.

Before you rely on an entry, re-run its repro. If it no longer reproduces, ignore the entry and
tell the user the defect may be fixed. Where "Repro recorded" says no, build a minimal typesystem
that uses the construct and look at the generated code or the runtime result.

## 1. An opaque container view outlives its owner

- Seen in: 6.12.0.
- Symptom: `view = owner.values(); del owner; len(view)` read freed memory and returned garbage.
  `parent` does not help, because the view is not a wrapped object.
- Repro recorded: the three statements above.
- Workaround: use the copy conversion unless aliasing is needed. If aliasing is needed, tell the
  user about the hazard and keep the owner alive in the user's code.

## 2. The getter for an opaque public field leaks memory

- Seen in: 6.12.0.
- Symptom: the generated getter leaked memory on every access.
- Repro recorded: no. Suggested: read the field in a loop and watch the process memory.
- Workaround: use a `property` with a getter function when the field is read often.

## 3. A cast expression is rejected as the argument of `%CONVERTTOPYTHON`

- Seen in: 6.12.0.
- Symptom: the generator rejected a cast expression as the argument.
- Repro recorded: no.
- Workaround: assign the value to a named variable and pass the variable.

## 4. `%in` in a per-argument native conversion rule

- Seen in: 6.12.0.
- Symptom: `%in` expanded to a native parameter name, not the Python input.
- Repro recorded: no.
- Workaround: use `%PYARG_1` for the Python argument and declare `%out` explicitly.

## 5. Native argument conversion runs after a beginning-position replacement call

- Seen in: 6.12.0, in a non-virtual output-parameter adaptation.
- Symptom: the conversion was emitted after the replacement call. The call then used an output
  local before its declaration, and the generated file did not compile.
- Repro recorded: no.
- Workaround: do not use generated local names to fix it. Keep ordinary argument conversion where
  possible, put the required validation inside the replacement call snippet, or use a
  conversion-only adaptation. Check the order in the generated code and compile it.

## 6. `<no-null-pointer/>` does not reject None for `std::string`

- Seen in: 6.12.0.
- Symptom: the built-in `std::string` converter accepted `None` as empty text despite the
  annotation.
- Repro recorded: no. Suggested: pass `None` to a `std::string` argument that carries the
  annotation.
- Workaround: test text inputs explicitly and add a guard if the Python contract excludes `None`.

## 7. Stub generation fails for a non-PySide module

- Seen in: 6.12.0.
- Symptom: generation failed with `NameError: name 'PySide6' is not defined`.
- Repro recorded: no.
- Workaround: preserve the traceback, check for earlier signature warnings, remove the incomplete
  generated stub and report the limitation. If complete stubs are a deliverable, this stays an
  unmet requirement.

## 8. A pointee wrapper dies with a temporary smart-pointer handle

- Seen in: 6.12.0.
- Symptom: `holder.shared().value()` raised
  `RuntimeError: libshiboken: Internal C++ object (Payload) already deleted.` while the holder still
  owned the object. `p = sp.get(); del sp; p.value()` raised the same. The pointee wrapper is
  invalidated when the handle it came from is destroyed, even when other C++ owners remain.
- Repro recorded: a class with `std::shared_ptr<Payload> shared() const`, a `smart-pointer-type` for
  `shared_ptr`, and the statement above.
- Workaround: bind the handle to a name (`sp = holder.shared(); sp.value()`). Do not keep the
  result of `get()` past the handle.

## 9. An empty `std::optional` value-handle aborts the interpreter

- Seen in: 6.12.0.
- Symptom: `value()`, `repr()`, `str()`, `dir()` and setting an attribute on an empty
  `optional_int` ended the process
  with `libc++abi: terminating due to uncaught exception of type std::bad_optional_access`. The
  generated `__repr__`, `__dir__` and attribute setter call the getter without checking
  `has_value()`. With `exception-handling="auto-on"` on the typesystem, `value()` raised
  `RuntimeError: bad_optional_access`, but `repr()` and `dir()` then raised `SystemError ...
  returned a result with an exception set`.
- Repro recorded: `repr(mymodule.optional_int())` in a child interpreter.
- Workaround: set `to-python="null-as-none"` so an empty result is `None`, set
  `exception-handling="auto-on"`, and check `bool(o)` before using a handle. For a scalar, prefer
  a `primitive-type` conversion to `None` or the value.

## 10. A missing `system-include` gives an unrelated error

- Seen in: 6.12.0, macOS libc++.
- Symptom: a `smart-pointer-type name="optional"` inside `namespace-type name="std"` stopped the
  generator with `shiboken error: Warning: Enclosing class "std" of class "std::optional" not
  found.` and exit code 1. `shared_ptr` and `unique_ptr` did not need it.
- Repro recorded: remove `<system-include file-name="optional"/>` and dry-run.
- Workaround: add `<system-include file-name="optional"/>` at typesystem level.

## 11. Signatures still list a conversion that `replace="yes"` removed

- Seen in: 6.12.0.
- Symptom: after `target-to-native` (default `replace="yes"`) on a value type with an implicit
  `Tag(int)` constructor, `describe(5)` was rejected, but the error message still showed the
  signature `describe(t: Tag | int, /)`. Added `None` and `str` conversions were not listed.
- Repro recorded: call the function with an `int` and read the `ValueError` text.
- Workaround: use `replace="no"` if the implicit conversions should stay. Set `pyi-type` on the
  arguments if stubs must be right.

## 12. `dir()` lists each wrapped class twice in a non-PySide module

- Seen in: 6.12.0 (`shiboken6 --version`), with the generator and runtime wheels both 6.12.0.
- Symptom: `dir(module)` contains every wrapped class twice. The module's `__dict__` has each class
  once. Stock `PySide6.QtCore` does not do this: 246 entries, all unique.
- Repro recorded: for a built module `jobs` with classes `Job` and `Runner`,
  `d = dir(jobs); len(d), len(set(d))` gave `(11, 9)`, and `Job` and `Runner` were the repeats.
- Workaround: none needed for use. Use `set(dir(module))` or `module.__dict__` when you compare the
  public inventory with the header, so duplicates do not look like extra API.

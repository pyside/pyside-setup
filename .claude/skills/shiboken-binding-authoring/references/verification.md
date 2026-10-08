# Verification loop

The generator and build can report success when the binding is wrong. Run the applicable checks
below, report exact commands and results, and explain any skipped or blocked check.
Version-specific failures below are diagnostic leads, not permission to ignore new failures.

## 1. Dry run

Run the generator without writing wrapper files, into a scratch directory.

```
shiboken6 --generator-set=shiboken --enable-parent-ctor-heuristic \
    --enable-return-value-heuristic --avoid-protected-hack \
    -I<each discovered library and dependency include dir> \
    -T<typesystem dir> \
    --output-directory=<scratch> --dry-run --log-unmatched \
    <wrapper header> <typesystem>
```

Notes:

- `--dry-run` skips the wrapper files. The reject logs are still written.
- `--log-unmatched` is accepted but missing from `--help`. It reports `suppress-warning` and
  `rejection` entries that match nothing.
- Add every include and framework path required by the wrapper header's dependency closure. For a
  Qt binding, reproduce the `QT_MODULES` expansion from the installed macro. In particular, add
  `--enable-pyside-extensions` when this dry run is not using the macro.
- Add `--diff` to compare the new wrappers with the ones already on disk. Use it to confirm a
  modification changed the output.
- The exit code is 0 for most mistakes: a missing class, a dropped function, a modification that
  matches nothing, an unknown type. It is not 0 for some modification errors, for example
  `Argument number N out of range 1..M` and
  `No way to generate a binding call ... There is no conversion rule.` Never use the exit code as
  the verdict. Read the output.
- Use the option list of the installed CMake macro, so the dry run matches the build. Its option
  `--use-isnull-as-nb_nonzero` is the current macro's spelling for a boolean conversion option that
  the generator's own help lists as `--use-isnull-as-nb-bool`.

## 2. Read the output

Standard error:

- `signature '...' for function modification in '...' not found.` followed by a list of the real
  member functions. Copy the correct signature from that list. A modification that matches nothing
  does nothing. If the function is missing from that list altogether, the signature is fine and the
  function was dropped because one of its types has no entry. Go to the reject log (step 3) before
  you touch the signature. `--log-unmatched` does not report this case.
- `type '...' is specified in typesystem, but not defined.` A typesystem entry names a class that
  does not exist.
- Skipped-function warnings. A function using a type with no entry is dropped.

Standard output: any progress line that ends in `WARNING` instead of `OK` needs a look.

## 3. Read the reject logs

shiboken writes `mjb_rejected_classes.log`, `mjb_rejected_functions.log`, `mjb_rejected_enums.log`
and `mjb_rejected_fields.log` into the output directory.

Example, after removing one class from the typesystem:

```
Not in type system
 - __darwin_sigaltstack
 - fd_set
 - shelf::Item
 - timeval
```

Platform types (names starting with `__`, `fd_set`, `timeval` and similar) are noise. Filter to the
library's own namespaces. Everything the user meant to expose must be absent from these files, or
you must be able to explain why it is there.

Functions dropped for an unmatched type appear under "Unmatched argument type" and "Unmatched return
type". This is the only place a dropped function is recorded. Fix each one: add the missing type
entry, or reject the function on purpose and tell the user.

## 3b. Audit coverage

A function or class you never declared appears in no log. After step 3, list the public free
functions, classes and enums in the headers, and compare them with `dir(<module>)` after the build.
Every difference must be a decision you can explain. Do this by script, not by eye, when the library
is large.

## 4. Check the wrapper list

Generate once without `--dry-run` into a scratch directory. Compare
`<scratch>/<package>/*_wrapper.cpp` with `GENERATED_SOURCES`. They must match exactly.

## 5. Build

Configure and build with the project's generator. A compile error in a `*_wrapper.cpp` file such as
`call to deleted constructor of '::ns::Item'` or `overload resolution selected deleted operator '='`
means a non-copyable class was declared as `value-type`. The generator and the dry run accept it.
Change it to `object-type`. It is the only step that catches this mistake.

## 6. Import and check stubs

Import the module from the build directory.

```
python -c "import <package>"
```

Stub generation: `shiboken6-genpyi <path to the extension file> --outpath <dir>`. Stub warnings also
appear at run time when a signature is parsed, for example in a `TypeError` message or `help()`.
Trigger that on purpose for each class (call a method with a wrong argument, call `help(<module>)`)
and read the `RuntimeWarning` lines, because the tool can fail before it lists them. Read its output
for `UNRECOGNIZED` lines. Each one names a type that needs `pyi-type` on the function that uses it.
A C++ default-value literal that the stub parser cannot read (`false`) is reported as
`UNRECOGNIZED: 'false'`. Fix it with `<replace-default-expression with="0"/>` on the argument. This
only removes the warning. The runtime signature then shows `None` as the default
(`bool | None = None`), which is cosmetic and wrong, and `False`, `bool()` and `true` do not work as
replacement text (`False` is invalid C++). Tell the user about it. An opaque container name needs
its module path (`mymodule.StdIntList`), and `Sequence[int]` needs `collections.abc.Sequence[int]`.
Check both returns and kept arguments: an argument whose C++ type is a custom primitive (such as
`std::size_t`) needs `<modify-argument index="N" pyi-type="int"/>`. A class inside a wrapped
namespace needs its full path, for example `Optional[mymodule.ns.Item]`. `Optional[Item]` does not
resolve. Generation for a non-PySide module has failed with
`NameError: name 'PySide6' is not defined` (`known-issues.md`, entry 7). If reproduced, preserve the traceback,
check for preceding signature warnings, remove the incomplete generated stub, and report the
limitation. Independently exercise runtime signature formatting with wrong arguments.
If complete stubs are a deliverable, this remains an unmet requirement until resolved; it is
not a reason to mark stub generation successful.

## 7. Behaviour test

Write a Python test with one check for each judgment call. A passing import proves nothing about
these.

- Object passed to C++ that keeps it
  - Check: Drop every Python name, run `gc.collect()`, use the object through C++ and expect it to
    work.
- Factory and Python-created objects
  - Check both creation paths through the composed lifecycle: create -> adopt -> use original
    wrapper -> lookup same wrapper -> take -> re-adopt -> destroy owner -> invalid wrapper.
    Separately take an object, destroy the former owner and use it successfully. A shell
    destructor can hide a native-factory lifetime bug if only Python construction is tested.
- Borrowed pointer return
  - Check: Delete the owner, run `gc.collect()`, use the pointer: expect a Python error such as
    `Internal C++ object already deleted`, never a crash.
- Output parameters
  - Check: Compare the returned tuple with the expected values, including the failure path.
- Buffers
  - Check: Compare `bytes` for equality, include an empty buffer and one with a zero byte inside.
- Callback
  - Check: Replace and clear it, then check `sys.getrefcount` returns to its old value. Make it
    raise and check the chosen error policy, not just process survival. Check a callback
    that is never called does not leak. Check argument-wrapper identity and invalidation
    after native owner destruction if the callback retains that argument.
- Blocking call
  - Check: Run a Python thread that increments a counter while the call blocks. The counter must
    advance.
- Virtual override
  - Check: Subclass in Python and call a C++ function that calls the virtual. Check the value
    reaches C++. Test `None`, wrong types and values outside scalar bounds. For tuple results,
    also test a short tuple. A Python exception must surface where the contract requires one,
    rather than a warning plus a fabricated zero/null result.
- Huge or negative sizes
  - Check: Pass a very large and a negative length to every length-taking function. Expect
    `MemoryError` or `OverflowError`, never an abort. Run such cases in a child interpreter so a
    crash is visible as a return code.
- Null and `None`
  - Check: Pass `None` for every pointer argument the library does not accept as null. Shiboken
    passes `None` as a null pointer. Also test value-type inputs whose Python contract excludes
    None: std::string has accepted it as empty text despite no-null-pointer (`known-issues.md`, entry 6).
- Several output parameters
  - Check: Check each element of the tuple, not only the first.
- Optional values
  - Check: Check `None` in and out.
- Python protocols
  - Check: Exercise each added dunder.
- Guard in an `inject-code`
  - Check: Open the generated wrapper and check that the call is still there. Then call the function and check the effect in C++.

Rules for the test:

- Every check must use the object after the risky step. A check that only creates the object and
  stops passes even when the binding is broken. After a bad override return, call something that
  dereferences what the override gave to C++.
- Run the complete relevant deterministic suite in two fresh interpreters, not just selected
  passing tests, and preserve both results. Fix failing own tests before reporting completion.
  Run a script with random or timing-dependent behaviour 20 times or more. A crash on one
  branch out of two looks fine after two runs.
- For conversion/callback code used repeatedly, add a warmed repeated-operation memory check
  with explicit thresholds. Check retained Python allocations and native/process memory;
  Python-only tracing does not detect native leaks. State the workload and measurement limits.
- Hand the same object to a keep-and-delete API twice, to one owner and to two owners. Two owners
  give a double delete.
- Check a container view after its owner is deleted, in a child interpreter. Expect a Python error,
  not garbage. If the binding cannot give one, say so in the report.
- Check a fixed-size container with a sequence that is too short.
- Prove opaque containers are wired: change the view and check the owner.

## 8. Report

Say which steps ran. Say which judgment calls the user decided. Say that ownership rules were not
checked by any tool, and name the evidence each one relies on.

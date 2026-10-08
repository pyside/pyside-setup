# Judgment calls

Headers alone do not establish every Python API or lifetime rule. Resolve choices from existing
requirements and native implementation first; ask only when consequential uncertainty remains.

## Resolve once per behaviour

- Do not ask again about an API shape or safety requirement already specified by the user.
- For an unresolved choice, ask one focused question with a recommendation and source evidence.
  Use the host's question tool when available.
- In unattended or explicitly delegated work, group related unresolved choices in `decisions.md`.
  One row per behaviour is enough: **UNCONFIRMED**, question, evidence, recommendation used and
  validation. Do not create an approval entry for each template or XML element.
- Keep lifetime evidence beside the XML rule. Permission to decide does not supply missing
  ownership evidence: leave an unsupported annotation out and report the gap.

## Ownership and lifetime

Read the implementation, not only the header. Ask when the implementation is not available.

- Does the callee keep a pointer argument?
  - Evidence that answers it: It stores the pointer in a member or container
  - Rule: If it also deletes it (destructor, `delete`, `unique_ptr`):
    ownership transfers to C++. Use `parent` when there is a real owner/child destruction
    relationship; otherwise consider `define-ownership class="target" owner="c++"`.
    The latter can invalidate a native factory wrapper immediately. Test continued use and
    destruction for every creation path. If the callee keeps but does not delete the object,
    use `reference-count`, not an invented destruction relationship.
- Does the callee only use the pointer during the call?
  - Evidence that answers it: No store, no copy of the pointer
  - Rule: No rule.
- Does a returned pointer belong to the caller?
  - Evidence that answers it: Factory name, `new` in the body, documented transfer
  - Rule: Python owns it. Write `define-ownership class="target" owner="target"` explicitly. Do not
    rely on the default: the build macro enables the return-value heuristic, which parents the
    result to `self`, and the result then dies with `self`.
- Does the function return its own argument or an object it did not create?
  - Evidence that answers it: Returns a parameter, a member or an existing object
  - Rule: `define-ownership class="target" owner="default"` so the heuristic does not parent it.
- Does C++ store or delete what a Python override of a virtual returns?
  - Evidence that answers it: A virtual that returns a pointer, and the caller wraps it in a smart
    pointer or deletes it
  - Rule: `define-ownership class="native" owner="c++"` on the return. Without it Python still owns
    the object that C++ deletes, and the process crashes.
- Does the callee give each pointer its own owner?
  - Evidence that answers it: `shared_ptr` or `unique_ptr` built from the raw pointer on every call,
    no duplicate check
  - Rule: Handing the same object over twice makes two owners and a double delete. Guard with
    `Shiboken::Object::hasOwnership` in an `inject-code` at `position="beginning"` and raise
    `ValueError`. Keep the function name followed by `(` out of the snippet, even in the message
    text, or write the call yourself: shiboken drops its own call when it finds that text. Reject unsafe duplicate adoption; do not make crash prevention an
    optional API choice when the source demonstrates this risk.
- Is a returned pointer borrowed?
  - Evidence that answers it: Returns a member, a container element or a singleton
  - Rule: `define-ownership class="target" owner="default"` to suppress the owner guess, or
    `parent index="this"` if the wrapper must not outlive the owner. Ask which.
- Does a Python subclass override get C++-created objects as arguments?
  - Evidence that answers it: Virtual function takes a pointer or reference to something C++ creates
    and destroys
  - Rule: `invalidate-after-use="yes"` on that argument.
- Can the receiver share the argument with others?
  - Evidence that answers it: Several owners can hold the same object
  - Rule: `reference-count`, not `parent`.
- Is a callback stored?
  - Evidence that answers it: `std::function`, function pointer or functor kept after the call
  - Rule: Keep the Python callable alive for as long as C++ may call it. See
    `injection-patterns.md`.
- Does a callback pass Python a pointer or reference to a C++-created object?
  - Evidence that answers it: Callback signature and the object's creation and ownership path
  - Rule: Decide whether Python owns it, borrows it from a live owner, or may use it only during the
    callback. Never assume the wrapper remains valid after the callback.
- Can the callback be cleared?
  - Evidence that answers it: API accepts an empty function or null
  - Rule: Ask whether Python `None` must clear it. If yes, add an overload.

Distinguish generated shells from native factory objects. A generated shell's virtual destructor
can notify Shiboken; a native object does not acquire that destructor merely by being wrapped.
A real `parent` relationship can invalidate child wrappers when the owner dies. A
`reference-count` only retains a Python reference; it does not itself track native destruction.
Test factory -> adopt -> use original wrapper -> lookup identity -> take -> re-adopt ->
destroy owner -> invalid wrapper, as well as survival after taking and destroying the former
owner. Repeat with Python-constructed objects. Isolated ownership operations are not enough.

A plausible guess is the dangerous one. For a returned `T *` the natural-looking `owner="target"`
makes Python delete an object C++ still holds.

## API shape

Resolve these from requirements first. Ask only about choices that remain open.

- **Output parameters.** Python return shape: a tuple of `(ret, out1, out2)` (recommended), or an
  exception on failure, or `T | None` for APIs that return a success flag plus a value.
- **Success flag.** Whether a failure should raise or return a falsy first element.
- **Callbacks.** Whether exceptions inside a callback propagate to the caller (when the caller is
  Python), are printed and swallowed, or are stored for later. Ask whether invocation is synchronous
  or asynchronous, one-shot or repeated, and what thread or context invokes it.
- **Buffers.** Whether pointer-plus-length APIs take and return `bytes`, `bytearray` or
  `memoryview`. For input buffers, ask whether C++ retains or writes to the memory and whether it
  requires writable or contiguous storage. For returned buffers, ask whether the result is a copy
  (safe) or a view (fast, lifetime tied to the owner).
- **C strings.** Whether a `char *` is text or bytes. For text, ask which encoding to use and what
  to do when encoding or decoding fails; do not assume every C string is UTF-8.
- **Optional values.** `std::optional<T>` maps to `T | None`. Confirm.
- **Python protocols.** Which of `__len__`, `__getitem__`, `__iter__`, `__repr__`, `__eq__`,
  `__hash__`, `__enter__`/`__exit__`, `__bool__` the user wants. Propose from the C++ API (`size()`
  and `at()` suggest a sequence).
- **Python names.** Renames for reserved words and for overloaded names that collapse in Python.
- **Overloads.** Which overload wins when Python types are ambiguous (`int` versus `float`).
- **Containers that alias the owner.** A function returns a reference or pointer to a container the
  owner keeps. A plain conversion returns a copy. An opaque container returns a live view. Recommend
  the copy unless the user needs to change the owner's data through the view. An opaque view is not
  tied to the owner's lifetime: using it after the owner died reads freed memory. See
  `typesystem-pitfalls.md`.
- **Null pointers.** Shiboken passes Python `None` as a null pointer for pointer arguments,
  including `const char *`. Check whether the implementation accepts null. Where it does not,
  start with `<no-null-pointer/>` and test that it raises TypeError. This is not a general
  non-null constraint on value types: std::string has accepted None as empty text despite that
  annotation (`known-issues.md`, entry 6). If the Python contract excludes None, add a tested guard.
- **Sizes from Python.** Whether very large lengths must raise `MemoryError` (recommended) instead
  of aborting.

## Threading and errors

- **`allow-thread`.** Evaluate GIL release for blocking, waiting or I/O calls. A virtual Python
  override alone does not imply release: short synchronous calls can keep the GIL. Check
  callback thread entry, GIL acquisition and shared-state safety. A wrong policy can deadlock
  or race; test the actual threaded path when one exists.
- **`exception-handling`.** Whether C++ exceptions become Python exceptions. A C++ exception
  crossing into Python unhandled terminates the process.

## Visibility

- **Removed or rejected API.** Everything excluded from the binding is an API decision. List it for
  the user.
- **Class templates, unions, anonymous structs.** shiboken skips them. List each one.
- **Protected members.** Whether Python subclasses may call them. By default shiboken exposes a
  protected member on the wrapped class and a plain instance can call it from Python too, not only a
  subclass. Say so and ask whether to hide it with `modify-function ... access="private"` or
  `remove="all"`.
- **Limited API (stable ABI).** Whether the module targets the stable ABI. See `cmake.md`.

## Code injection

Group `add-function`, `inject-code`, `conversion-rule` and `template` choices by the behaviour
they implement:

1. Name the C++ shape that forced it (output parameter, buffer, callback, protocol, custom type).
2. State the Python signature you will expose.
3. Confirm only unresolved semantics, or record the unattended recommendation as above.
4. Use the relevant recipe from `injection-patterns.md`, then verify its generated placement
   and runtime effect on the installed version.

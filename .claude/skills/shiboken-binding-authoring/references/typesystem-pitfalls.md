# Typesystem pitfalls and decisions

A typesystem is one XML file. It tells shiboken which C++ types to expose and how.

This file holds the decisions and the silent failures. It does not list elements or attributes.
For syntax, fetch the docs as described in `SKILL.md` ("Typesystem syntax"). Whatever the docs
say, confirm each tag and attribute with a `--dry-run`: an unknown attribute produces a warning
such as `attributes(s) unused`.

## Skeleton

```xml
<?xml version="1.0"?>
<typesystem package="mymodule">
    <object-type name="Widget"/>
    <value-type name="Point"/>
    <enum-type name="Mode"/>
</typesystem>
```

`package` is the Python module name. It must equal the extension target name in CMake.

## Type declarations

Pick the element for each C++ type: `object-type`, `value-type`, `enum-type`, `namespace-type`,
`primitive-type`, `container-type`, `opaque-container`, `smart-pointer-type`, `typedef-type`,
`custom-type`. Which ones need a decision is in "Derive or decide" below.

### object-type or value-type

Decide per class, in this order:

1. Non-copyable (deleted or private copy constructor): `object-type`.
2. Has virtual functions and users will subclass it in Python: `object-type`. Ask if unsure.
3. Plain data with a public copy constructor and no identity: `value-type`.
4. Anything else: ask.

Declaring a non-copyable class as `value-type` generates code that copies it. shiboken accepts this
silently and the C++ compiler rejects the generated file. Treat a compile error mentioning a deleted
copy constructor in a `*_wrapper.cpp` file as this mistake.

### enum-type

`<enum-type name="Mode"/>` is enough for a plain enum or `enum class`. An anonymous enum has no
usable name, so name it by one of its values. A function that uses an enum with no entry is dropped
from the binding with a warning.

### Warning: object type has default and copy constructors

For an `object-type` that has both a default constructor and a copy constructor, shiboken prints
`Object type "X" has default and copy constructors; consider using value-type.` It is a hint, not an
error. Decide on purpose: use `value-type` if the class is plain data, or keep `object-type` when
identity or a destructor side effect matters, and then silence the hint with
`<suppress-warning text="..."/>` using the exact message text. Record the decision.

### Names

`name` is the C++ name without the enclosing namespace when the class sits in a `namespace-type`
that wraps it, otherwise the qualified name. When a namespace is wrapped, nest the class elements
inside the `namespace-type` element and the generated Python module exposes them as
`module.namespace.Class`.

### Base pointer to a hierarchy without virtual functions

Without a virtual function shiboken cannot find the real type of a returned base pointer. Python
gets the base class: `makeShape()` returned `Shape` for a `Circle` and a `Square`, and
`radius()` was missing. Give each derived class a check on its type entry.

```xml
<object-type name="Shape">
    <enum-type name="Kind"/>
</object-type>
<object-type name="Circle"
             polymorphic-id-expression="%B-&gt;kind() == Shape::KindCircle"/>
<object-type name="Square"
             polymorphic-id-expression="%B-&gt;kind() == Shape::KindSquare"/>
```

When to use: the base has a type tag (an enum, a name) and no virtual destructor or functions.

- `%B` expands to the pointer cast to the base class. `%1` also compiled, but casts to the derived
  class before the check. Use `%B`.
- No log reports a missing expression. Test `type(obj)` or `isinstance` on what a factory returns,
  for each derived class.
- The expression is plain C++ in the generated file. Escape `->` as `-&gt;`.

## Function and argument modification

`modify-function signature` is the C++ signature without the return type, with a trailing `const`
where the function has one, and with `<`, `>` and `&` XML-escaped. A signature that matches nothing
is a silent no-op. Check each one with `--diff` (see `verification.md`).

`replace-type` changes the Python-side type. `pyi-type` changes only what stub files show. Set
`pyi-type` whenever the real return differs from what the stub generator would guess, for example
`Optional[...]` or a tuple.

A `<property>` is never derived. Write it by hand as a child of the class. Consider it when
properties fit the requested API; preserve existing callable getters and do not shadow them with a
same-named property. Without a property, `obj.label = "x"` may only create a Python attribute
rather than update C++.

## Lifetime

None of these four is checked by the generator, the compiler or an import test.

- `define-ownership class="target|native" owner="target|c++|default"`. `target`: Python deletes the
  object. `c++`: C++ deletes it; wrapper invalidation depends on shell/destruction tracking
  and may occur immediately for native factory objects. `default`: leave the heuristic
  alone, which in practice suppresses the return-value heuristic. `class` chooses which generated
  function receives the code: `target` is the Python-call side, `native` is the C++-virtual-override
  side. They are not interchangeable.
- `parent index="N|this|return" action="add|remove"`. Child dies with the parent. Removing a parent
  hands ownership back to Python.
- `reference-count action="add|remove|set|ignore" variable-name="..."`. The receiver keeps the
  argument alive without owning it. Use it instead of `parent` when several receivers can share the
  argument. Retaining the wrapper does not itself detect native destruction.
- `invalidate-after-use="yes"` on `modify-argument`. The wrapper becomes invalid when a virtual call
  returns. For C++-created arguments passed to a Python override.

Two heuristics apply unless you override them: a constructor argument named `parent` of pointer type
becomes the parent, and a returned pointer gets an owner guess. Pass
`--enable-parent-ctor-heuristic` and `--enable-return-value-heuristic` to shiboken to enable them.
Do not rely on them for anything you have not verified.

## Code and conversions

`inject-code`, `conversion-rule`, `add-function` and the template elements are the last rung of the
ladder. See `injection-patterns.md` for when each is needed.

## Root attributes

Set `allow-thread` per function, not globally, unless the whole library blocks.

## Derive or decide

- Which classes, enums, namespaces exist
  - Decide with the user: Ownership, parent, reference-count, invalidate-after-use
- Copy constructor presence
  - Decide with the user: Anything removed or rejected
- Enum and flags names
  - Decide with the user: `add-function`, `inject-code`, `conversion-rule`
- Free function signatures
  - Decide with the user: `allow-thread`, `exception-handling`
- Getter and setter pairs (propose `property`)
  - Decide with the user: Containers and smart pointers
- `extra-includes` implied by types used
  - Decide with the user: Python shape of output parameters and callbacks

## Opaque containers

A normal container conversion copies. An `opaque-container` gives Python a live view of the C++
container.

```xml
<opaque-container name="std::list" opaque-containers="int:StdIntList"/>
<opaque-container name="std::array" opaque-containers="int,3:StdIntArray3"/>
```

The attribute is `element-type:PythonName`. For a template with a fixed extent write `type,N:Name`.

Declaring it does nothing by itself. Wire each use:

- Function return (not virtual):
  `<modify-argument index="return"><replace-type modified-type="StdIntList"/></modify-argument>`.
- Public field: `<modify-field name="m_values" opaque-container="yes"/>`.
- `opaque-container` is not valid on `modify-argument`. The generator reports `attributes(s) unused`
  and carries on.
- `replace-type` to an opaque name fails on a virtual function:
  `Cannot find type entry for "StdIntList"`.

No reject log reports a declared but unwired opaque container. Prove the wiring with a test: change
the view and check that the owner's container changed.

The view is not tied to the owner's lifetime, and the getter for an opaque public field has
leaked memory (`known-issues.md`, entries 1 and 2). Prefer the copy conversion unless aliasing is
needed. If aliasing is needed, tell the user about the lifetime hazard and keep the owner alive in
the user's code.

## Standard containers

Standard sequences and maps (`std::vector`, `std::list`, `std::map` and friends) already convert.
These do not:

- `std::span` has no built-in container. Add a `container-type type="span"` with only
  `native-to-target` and convert span arguments with a per-function `conversion-rule` that copies
  into a local `std::vector`. A `target-to-native` on the span container generated invalid code.
- A fixed-size `std::array` reads uninitialised elements when Python passes a shorter sequence.
  Check the length in a conversion rule.
- A C++20 header needs `--language-level=c++20` (the help text lists up to c++17, c++20 worked).

## Typesystem details that trip people

- Comments cannot contain two hyphens. `<!-- uses --enable-x -->` is a parse error. Write option
  names without the leading `--` or spell them in prose.
- `function` signatures use the resolved type, not a typedef alias: write `std::vector<int>` not
  `MyArrayInt`. The generator reports
  `Global function '...' is specified in typesystem, but not defined`.
- A free function you do not declare is not bound and no log mentions it. See the coverage audit in
  `verification.md`.
- Free functions inside a wrapped namespace are bound without any entry. Change one with a
  `modify-function` placed inside the `namespace-type`. `modify-argument` is not allowed inside
  `<function>`. Do not also add a root `<function>` for them: it only prints
  `Global function '...' is specified in typesystem, but not defined`. Use `<function>` for free
  functions outside a wrapped namespace.
- A root `exception-handling` attribute applies to class members. It did not apply to global
  `<function>` entries. Set it on each function.
- A nested namespace (`namespace A::B`) is two nested `namespace-type` elements. Ask whether an
  internal namespace should appear in Python or be hidden with `visible="no"`.
- Any `<property>` on a class made the generator add `*, name=None` to the constructor signature in
  the stub for a non-Qt library, while `Class(name=...)` raised
  `AttributeError: unsupported keyword`. No attribute that removes it was found. Treat it as a known
  cosmetic defect, tell the user, and do not promise the keyword.
- `conversion-rule class="native"` on a `modify-argument` is the usual form for declaring a local
  for a removed argument and for virtual-override conversions. Its `class` is not the same choice as
  the `class` of an `inject-code`.

## Names shiboken skips on purpose

Unions, class templates and anonymous structs are not bound. Class templates need an explicit
instantiation through a `typedef-type`, a `container-type` or a `smart-pointer-type`. Do not drop
them silently: list each one for the user.

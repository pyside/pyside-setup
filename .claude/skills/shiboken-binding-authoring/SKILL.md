---
name: shiboken-binding-authoring
description: >-
  Use when creating Python bindings for a C++ library with shiboken, writing or extending a shiboken
  typesystem XML file, or debugging a shiboken binding that builds but drops classes or functions,
  crashes on object lifetime, or fails to import.
---

# Binding C++ to Python with shiboken

Generator success and a clean build do not prove API completeness or lifetime safety.
Audit the public surface and test behaviour after ownership changes.

## Core workflow

Open a reference at the step that names it. Do not read the others up front.

1. **Discover and inventory.** Locate Python, shiboken, CMake helpers and `dumpcodemodel`.
   Read public headers and the implementation of pointer, reference, callback and buffer APIs.
   Use the dumper if available; otherwise inventory the headers directly.
   - Open [cmake.md](./references/cmake.md): installed helpers, source lists, platform constraints.
2. **Choose semantics from evidence.** Classify types, identify owners and define Python return
   shapes. Follow existing requirements; ask only about unresolved behaviour or safety decisions.
   In unattended work, record those decisions with evidence and a recommendation in `decisions.md`,
   mark them **UNCONFIRMED**, then proceed where safe. Group related adaptations; do not seek
   approval for each XML element. Do not invent ownership when evidence is missing.
   - Open [judgment-calls.md](./references/judgment-calls.md): lifetime evidence and unresolved
     API choices.
   - Open [typesystem-pitfalls.md](./references/typesystem-pitfalls.md): type classification,
     lifetime behaviour and silent failures. It is not an element reference.
3. **Author the smallest adaptation.** Prefer declarations and annotations to injected code.
   Put source evidence beside lifetime rules. Use documented placeholders such as `%CPPSELF`,
   `%PYARG_1` and `%0`, not generated local names. Treat injected code as trusted native code.
   - Look up syntax as described under "Typesystem syntax" below.
   - Open [injection-patterns.md](./references/injection-patterns.md) only if a declaration cannot
     express the API. It holds the ladder, placeholders and an index of recipe files under
     `references/patterns/`. Open only the recipe files the API needs.
   - Open [worked-example.md](./references/worked-example.md) only if you need a complete set of
     files as a starting shape. It is not a drop-in template.
4. **Verify completeness and behaviour.** Dry-run with unmatched diagnostics; inspect all four
   rejection logs, filtered to the library. Compare the public inventory with the runtime API.
   Obtain the wrapper source list from actual generation, then compile and import.
   Test wrong arguments, errors, callbacks and composed lifecycles for both Python-created and
   factory-created objects. Run the complete relevant deterministic suite in two fresh interpreters.
   - Open [verification.md](./references/verification.md): checks and test cases for the change.
   - When a check fails or a construct behaves oddly, open
     [known-issues.md](./references/known-issues.md). These defects are tied to a release. Re-run
     an entry's repro before you trust it.
5. **Report evidence.** State decisions, exact commands, passing and failing checks, and remaining
   limitations. No generator or compiler check proves an ownership rule correct.

## Typesystem syntax

This skill does not list typesystem elements or attributes. They change between releases. Look
them up in this order.

1. **Docs.** Fetch the subpage you need from `https://doc.qt.io/qtforpython-6/shiboken6_generator/`.
   The index `typesystem.html` only links to them.
   - `typesystem_specifying_types.html`: type elements and their attributes.
   - `typesystem_arguments.html`: function and argument modification.
   - `typesystem_ownership.html`: object ownership.
   - `typesystem_codeinjection.html` and `typesystem_variables.html`: injected code, placeholders.
   - `typesystem_converters.html` and `typesystem_conversionrule.html`: conversions.
   - `typesystem_containers.html`, `typesystem_templates.html`, `typesystem_overloads.html`,
     `typesystem_manipulating_objects.html`: containers, templates, overloads, object types.
2. **GitHub.** If the docs fetch fails, read a precedent from `https://github.com/pyside/pyside-setup`.
   A precedent is a real typesystem or glue file. Run `shiboken6 --version`. Use the tag `vX.Y.Z`,
   or the branch `X.Y` if the tag does not exist. Do not use `dev`.
   - Clone that ref: `git clone --depth 1 --branch <ref> https://github.com/pyside/pyside-setup`.
   - Typesystem files are named `typesystem_*.xml`. Glue files are `.cpp` files in folders named
     `glue`. Find them with `find`. Do not rely on a fixed folder path.
   - Without git, browse the tree at `https://github.com/pyside/pyside-setup/tree/<ref>`.
3. **Both fail.** Tell the user the syntax lookup failed. Continue with the judgment calls and the
   injection patterns, and verify every tag and attribute with `--dry-run`.

A fetch has failed if it returns an error, or if the text contains none of the element names you
looked for. A failed fetch often returns only navigation text and no error.

## Evidence takes precedence over recipes

When the docs and the installed generator disagree, trust the installed generator. A `--dry-run`
shows which tags and attributes it accepts. Requirements and native source establish intended
semantics. Installed documentation, generated code and runtime tests establish what the current
toolchain actually does. Version-specific observations in the references are regression leads,
not universal guarantees. If a recipe conflicts with observed behaviour, preserve the failing
evidence, adapt it and rerun the check. Never count an absent rejection warning, successful
import or isolated creation test as proof that a missing API or a composed lifetime works.

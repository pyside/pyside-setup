# CMake, tools and build

## Discover the environment

Do not assume paths. Find these at run time and tell the user what you found.

- Python
  - How to find it: The interpreter that has the wheels installed. Check
    `python -c "import shiboken6, shiboken6_generator, PySide6"`.
- Generator
  - How to find it: `shiboken6` executable next to the interpreter (`bin` on Linux and macOS,
    `Scripts` on Windows), or `shiboken6_generator` package. Run `shiboken6 --version`.
- CMake package
  - How to find it: `<shiboken6_generator package dir>/lib/cmake/Shiboken6Tools`
- `dumpcodemodel`
  - How to find it: Look on `PATH`, next to `shiboken6`, or in a known local generator test build.
    Packaging varies; it is not normally installed by the open-source build. If absent, read
    the headers yourself rather than building extra tooling solely for an inventory.
- CMake and a generator
  - How to find it: `cmake --version`, `ninja --version`.

With the wheel-based setup, both `shiboken6` and `shiboken6-generator` are needed. The inspected
6.12 `Shiboken6Tools` config also locates PySide6 even for a non-Qt library. If configuration
fails, check the installed config and packages for the selected Python.

Prefer matching releases, particularly for the generator and libshiboken runtime. Record both
distribution metadata and imported runtime versions when they disagree: a metadata mismatch alone
does not prove ABI incompatibility. Establish which libraries the extension actually links, then
validate generation, compilation, fresh import and behaviour. Do not silently ignore a mismatch
or alter a shared environment without permission.

## The CMake macro

Make the package visible from the `CMakeLists.txt` itself, so a plain `cmake` call works without
extra flags. A project that relies on the caller passing `-DCMAKE_PREFIX_PATH` fails to configure
with `Could not find a package configuration file provided by "Shiboken6Tools"`.

```cmake
find_package(Python REQUIRED COMPONENTS Interpreter Development.Module)
execute_process(
    COMMAND "${Python_EXECUTABLE}" -c
            "import shiboken6_generator, os; print(os.path.dirname(shiboken6_generator.__file__))"
    OUTPUT_VARIABLE SHIBOKEN_GENERATOR_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE)
list(APPEND CMAKE_PREFIX_PATH "${SHIBOKEN_GENERATOR_DIR}/lib/cmake")
find_package(Shiboken6Tools REQUIRED)
```

`find_package(Shiboken6Tools REQUIRED)` defines `shiboken_generator_create_binding`. Read the
installed macro file before you write the call, and use the argument names it actually has.
Documentation has disagreed with the macro in the past.

Arguments in the 6.12 macro:

- `EXTENSION_TARGET`
  - Meaning: Name of the Python extension target. Must equal the typesystem `package`. Required.
- `TYPESYSTEM_FILE`
  - Meaning: Path to the typesystem XML. Required.
- `LIBRARY_TARGET`
  - Meaning: CMake target of the wrapped C++ library. Required.
- `GENERATED_SOURCES`
  - Meaning: The `*_wrapper.cpp` files the generator will write. Required.
- `HEADERS`
  - Meaning: The wrapper header (see below). Required.
- `FORCE_LIMITED_API`
  - Meaning: Define `Py_LIMITED_API` for the module. Option, no value. Usually redundant, see
    "Stable ABI".
- `QT_MODULES`
  - Meaning: Qt modules, only for Qt code.
- `SHIBOKEN_EXTRA_OPTIONS`
  - Meaning: Extra shiboken command-line options, such as `-I<dir>`.

The 6.12 macro passes `--generator-set=shiboken`, `--enable-parent-ctor-heuristic`,
`--enable-return-value-heuristic`, `--use-isnull-as-nb_nonzero`, `--avoid-protected-hack`, `-I` and
`-T` for the current source directory, and `--output-directory` set to the current binary directory.
Read the installed macro and use its exact option list when you run the dry run by hand (see
`verification.md`), so the dry run sees what the build sees. Add only what is missing through
`SHIBOKEN_EXTRA_OPTIONS`.

## Find the parser's include paths

Shiboken needs every include path required to parse the wrapper header; linking `LIBRARY_TARGET`
does not provide them.

Discover them in this order:

1. Read the library's CMake package or `CMakeLists.txt`. Inspect `INTERFACE_INCLUDE_DIRECTORIES`
   and recursively inspect public dependency targets (`INTERFACE_LINK_LIBRARIES`).
2. If needed, create a target that includes the wrapper header and export a
   `compile_commands.json`. Copy its effective `-I`, `-isystem` and `-F` flags.
3. Dry-run Shiboken. For each missing-header error, trace the `#include` to its provider and add
   that path.

Pass each path with `SHIBOKEN_EXTRA_OPTIONS -I<dir>`. Apply any required compile definitions too.

- For Qt, detect used `Qt6::*` targets or headers and list their modules in `QT_MODULES`. The macro
  adds their include paths, framework paths and `--enable-pyside-extensions`.
- For a direct Shiboken command, add `--enable-pyside-extensions` manually.
- If library headers include Python headers, find `Python` and add `Python_INCLUDE_DIRS`.

## Wrapper header

A header that only `#include`s the headers to wrap. It is the first positional argument to shiboken.

```cpp
#ifndef BINDINGS_H
#define BINDINGS_H
#include "shelf.h"
#endif
```

The generated code includes each class's own header, not this file. Put extra types into the
typesystem with `<extra-includes>` or `<include>` if the class header is not enough.

## The wrapper source list

`GENERATED_SOURCES` is not computed. List every file or the module links without those types. On
macOS and Linux the missing symbols are not reported at link time, so the build passes and the
import or first use fails.

Names follow one rule, observed in generated output:

- `<package>/<package lowercase>_module_wrapper.cpp` (always). The file name is lowercase even when
  the package name is not: package `Universe` gives `Universe/universe_module_wrapper.cpp`.
- One `<package>/<qualified name, lowercase, :: and . replaced by _>_wrapper.cpp` for every wrapped
  namespace and class, including nested ones.

Do not write the list from this rule alone. Run the generator once into a scratch directory and list
what it wrote:

```
shiboken6 <same options as the macro> --output-directory=<scratch> <wrapper header> <typesystem>
```

then list `<scratch>/<package>/*_wrapper.cpp` and copy the names. Redo this whenever the typesystem
adds or removes a type.

## Platform notes

- **Windows.** A library compiled into a DLL needs an export macro on every public class, set to
  `dllexport` while building the library and `dllimport` otherwise. Debug and Release must match
  across Python, the wheels and the library. The extension suffix and Python library linking are
  handled by the macro.
- **macOS.** The macro links the module with `-undefined dynamic_lookup`. That is why a missing
  wrapper file does not fail the link. Frameworks need `--framework-include-paths`, handled when
  `QT_MODULES` is used.
- **Linux.** Install libclang for the generator if the wheel does not bundle it. The generator needs
  it to parse headers.
- **C++ standard.** Compile with the standard the library needs. If the generator mis-parses a
  header, pass `--language-level=c++17` (or the right level) through `SHIBOKEN_EXTRA_OPTIONS`. The
  help text lists up to c++17. c++20 worked for a header using `std::span`.
- **Where the files land.** The extension and the wrapped library must end up where the test runner
  or the user puts on `sys.path` and the dynamic loader path. Set `CMAKE_LIBRARY_OUTPUT_DIRECTORY`
  (and the runtime output directory on Windows) if they do not.
- **Export macro.** Read how the library's own header decides between export and import
  (`#if BUILD_FLAG` and `#ifdef BUILD_FLAG` differ). Define the flag on the library target the same
  way, with a value if the header tests the value.
- **Include paths.** Follow **Find the parser's include paths**: inspect the library's CMake
  target and its dependency targets, then use a compile database or diagnostic include-error loop
  to identify the effective parser include paths. `LIBRARY_TARGET`'s transitive include directories
  are not passed automatically to Shiboken. Add each resulting path with
  `SHIBOKEN_EXTRA_OPTIONS -I<dir>` and verify it by dry-running the exact option list.
- **Stable ABI.** The inspected 6.12 wheel target `Shiboken6::libshiboken` propagates
  `Py_LIMITED_API=0x030a0000`, independent of `FORCE_LIMITED_API`. Confirm the installed target
  definitions and compile command; an `.abi3` suffix alone is not proof of limited-API compliance.
  When the target imposes that API floor, it is not a user-configurable choice. Injected code
  must use functions available at that floor (for example `PyObject_CallFunctionObjArgs`,
  not `PyObject_CallOneArg`).

## Running without the macro

For a custom build, run shiboken yourself as the macro does: the options above,
`--output-directory`, the wrapper header and the typesystem, then compile the generated files with
the Python and `libshiboken` include and library paths. Prefer the macro unless the user needs
something it cannot do.

# Worked example

A small library, bound end to end. This project was built and its test passed. Use it as a shape to
start from. Do not copy rules into another project without the evidence for them.

Library `shelf`: a value type, an enum, a non-copyable `Item`, and a `Shelf` that stores items.

## Layout

```
lib/shelf.h        library header
lib/shelf.cpp      library implementation
bindings.h         wrapper header
bindings.xml       typesystem
CMakeLists.txt
test_shelf.py
```

## lib/shelf.h

```cpp
#pragma once

#include <string>
#include <vector>

#if defined(_WIN32)
#  if defined(SHELF_BUILD)
#    define SHELF_API __declspec(dllexport)
#  else
#    define SHELF_API __declspec(dllimport)
#  endif
#else
#  define SHELF_API
#endif

namespace shelf {

enum class Color { Red, Green, Blue };

class SHELF_API Size
{
public:
    Size() = default;
    Size(int w, int h) : m_w(w), m_h(h) {}
    int width() const { return m_w; }
    int height() const { return m_h; }
private:
    int m_w = 0;
    int m_h = 0;
};

class SHELF_API Item
{
public:
    explicit Item(std::string name) : m_name(std::move(name)) {}
    Item(const Item &) = delete;
    Item &operator=(const Item &) = delete;
    const std::string &name() const { return m_name; }
private:
    std::string m_name;
};

class SHELF_API Shelf
{
public:
    Shelf() = default;
    Shelf(const Shelf &) = delete;
    Shelf &operator=(const Shelf &) = delete;
    ~Shelf();

    void add(Item *item);                     // stores the pointer
    Item *at(int index) const;                // returns a stored element
    int count() const { return int(m_items.size()); }
    Size size() const { return Size(count(), 1); }
    // Reports the first index and how many items have this name
    bool find(const std::string &name, int *index, int *copies) const;

private:
    std::vector<Item *> m_items;
};

} // namespace shelf
```

## lib/shelf.cpp (abridged: `find()` omitted)

```cpp
Shelf::~Shelf()
{
    for (Item *item : m_items)
        delete item;
}

void Shelf::add(Item *item) { m_items.push_back(item); }

Item *Shelf::at(int index) const
{
    return index >= 0 && index < count() ? m_items[index] : nullptr;
}
```

`find()` sets `*index` to the first match and `*copies` to the match count, then returns whether any
item matched. The lines above are the evidence behind the ownership rules below: `add()` stores the
pointer, `~Shelf()` deletes it, `at()` returns an element that is still owned by `m_items`.

## Decisions that were made

| Decision | Choice | Evidence or question |
|---|---|---|
| `Size` type | `value-type` | Public implicit copy, plain data. |
| `Item`, `Shelf` type | `object-type` | Copy constructor deleted. |
| `Shelf::add(Item*)` | C++ owns the item | Pointer stored, destructor deletes it. |
| `Shelf::at(int)` | borrowed, can be `None` | Returns a stored element, null for a bad index. |
| `Shelf::find(name, int*, int*)` | Python gets `(found, index, copies)` | The user chose a tuple. |

## bindings.xml

```xml
<?xml version="1.0"?>
<typesystem package="shelf_py">
    <template name="find_index">
        int _index_local = -1;
        int *%2 = &amp;_index_local;
    </template>
    <template name="find_copies">
        int _copies_local = 0;
        int *%3 = &amp;_copies_local;
    </template>
    <template name="find_to_python">
        %PYARG_0 = PyTuple_New(3);
        PyTuple_SetItem(%PYARG_0, 0, %CONVERTTOPYTHON[bool](%0));
        PyTuple_SetItem(%PYARG_0, 1, %CONVERTTOPYTHON[int](*%2));
        PyTuple_SetItem(%PYARG_0, 2, %CONVERTTOPYTHON[int](*%3));
    </template>

    <namespace-type name="shelf">
        <enum-type name="Color"/>
        <value-type name="Size"/>
        <object-type name="Item"/>
        <object-type name="Shelf">
            <modify-function signature="add(shelf::Item*)">
                <!-- Evidence: Shelf::add() stores the pointer and ~Shelf() deletes it. -->
                <modify-argument index="1">
                    <define-ownership class="target" owner="c++"/>
                </modify-argument>
            </modify-function>
            <modify-function signature="at(int)const">
                <!-- Evidence: at() returns an element still owned by m_items. -->
                <modify-argument index="return" pyi-type="Optional[shelf_py.shelf.Item]">
                    <define-ownership class="target" owner="default"/>
                </modify-argument>
            </modify-function>
            <!-- Two output parameters: Python gets (found, index, copies).
                 Each removed argument has its own remove-argument and its own
                 conversion rule. Indexes count the original C++ arguments. -->
            <modify-function signature="find(const std::string&amp;,int*,int*)const">
                <modify-argument index="2">
                    <remove-argument/>
                    <conversion-rule class="native">
                        <insert-template name="find_index"/>
                    </conversion-rule>
                </modify-argument>
                <modify-argument index="3">
                    <remove-argument/>
                    <conversion-rule class="native">
                        <insert-template name="find_copies"/>
                    </conversion-rule>
                </modify-argument>
                <modify-argument index="return" pyi-type="Tuple[bool, int, int]">
                    <replace-type modified-type="PySequence"/>
                    <conversion-rule>
                        <target-to-native>
                            <add-conversion>
                            bool %out = false;
                            if (PySequence_Size(%PYARG_0) != 3) {
                                PyErr_SetString(PyExc_ValueError,
                                                "find() must return (bool, int, int)");
                                Shiboken::Errors::storeErrorOrPrint();
                            } else {
                                Shiboken::AutoDecRef _py_found_(PySequence_GetItem(%PYARG_0, 0));
                                Shiboken::AutoDecRef _py_index_(PySequence_GetItem(%PYARG_0, 1));
                                Shiboken::AutoDecRef _py_copies_(PySequence_GetItem(%PYARG_0, 2));
                                if (!_py_found_.isNull() &amp;&amp; !_py_index_.isNull()
                                    &amp;&amp; !_py_copies_.isNull()) {
                                    *%2 = %CONVERTTOCPP[int](_py_index_);
                                    *%3 = %CONVERTTOCPP[int](_py_copies_);
                                    %out = %CONVERTTOCPP[bool](_py_found_);
                                }
                            }
                            </add-conversion>
                        </target-to-native>
                        <native-to-target>
                            <insert-template name="find_to_python"/>
                        </native-to-target>
                    </conversion-rule>
                </modify-argument>
            </modify-function>
        </object-type>
    </namespace-type>
</typesystem>
```

The namespace is wrapped, so Python sees `shelf_py.shelf.Shelf`, and a stub type that names a class
in it needs the full path.

Points to copy: each removed output argument has its own `remove-argument` and its own native
`conversion-rule`. `index` and `%N` count the original C++ arguments (`%2` and `%3` here). The
`target-to-native` half checks the tuple a Python override would return.

## bindings.h

```cpp
#ifndef BINDINGS_H
#define BINDINGS_H
#include "shelf.h"
#endif
```

## CMakeLists.txt

```cmake
cmake_minimum_required(VERSION 3.22)
project(shelf_py LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Python REQUIRED COMPONENTS Interpreter Development.Module)

# Make the installed Shiboken6Tools package visible. Its config file adds
# the Shiboken6 and PySide6 package directories itself.
execute_process(
    COMMAND "${Python_EXECUTABLE}" -c
            "import shiboken6_generator, os; print(os.path.dirname(shiboken6_generator.__file__))"
    OUTPUT_VARIABLE SHIBOKEN_GENERATOR_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE)
list(APPEND CMAKE_PREFIX_PATH "${SHIBOKEN_GENERATOR_DIR}/lib/cmake")
find_package(Shiboken6Tools REQUIRED)

add_library(shelf SHARED lib/shelf.cpp)
target_include_directories(shelf PUBLIC lib)
target_compile_definitions(shelf PRIVATE SHELF_BUILD)

# One wrapper file per wrapped class or namespace, plus the module file.
# Names come from a real generator run, see the verification steps.
set(gen "${CMAKE_CURRENT_BINARY_DIR}/shelf_py")
set(generated_sources
    ${gen}/shelf_py_module_wrapper.cpp
    ${gen}/shelf_wrapper.cpp
    ${gen}/shelf_size_wrapper.cpp
    ${gen}/shelf_item_wrapper.cpp
    ${gen}/shelf_shelf_wrapper.cpp)

shiboken_generator_create_binding(
    EXTENSION_TARGET shelf_py
    TYPESYSTEM_FILE "${CMAKE_CURRENT_SOURCE_DIR}/bindings.xml"
    LIBRARY_TARGET shelf
    GENERATED_SOURCES ${generated_sources}
    HEADERS "${CMAKE_CURRENT_SOURCE_DIR}/bindings.h"
    SHIBOKEN_EXTRA_OPTIONS -I${CMAKE_CURRENT_SOURCE_DIR}/lib)
```

Build: `cmake -S . -B build -G Ninja -DPython_EXECUTABLE=<python>` then `cmake --build build`.

## test_shelf.py

```python
import gc
import shelf_py as m

s = m.shelf
shelf = s.Shelf()
item = s.Item("lamp")
shelf.add(item)
del item
gc.collect()
assert shelf.count() == 1
assert shelf.at(0).name() == "lamp"
assert shelf.at(9) is None
assert shelf.find("lamp") == (True, 0, 1)
found, index, copies = shelf.find("none")
assert found is False and copies == 0
assert s.Color.Red != s.Color.Blue
assert shelf.size().width() == 1
del shelf
gc.collect()
print("example OK")
```

Run it with the build directory on `PYTHONPATH`.

## What this example shows

- After the build the reject logs held no entry from the library, which is the target state.
- When the `Item` entry was removed on purpose, `shelf::Item` appeared under "Not in type system"
  and `Shelf::add` under "Unmatched argument type". The exit code stayed 0.
- A `modify-function` with a wrong signature printed `signature '...' ... not found` and listed the
  real member signatures. The exit code stayed 0.

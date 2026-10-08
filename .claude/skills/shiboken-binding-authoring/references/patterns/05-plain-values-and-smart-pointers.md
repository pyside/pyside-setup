# 5. Types that should be plain Python values

`std::optional<T>`, handles, string-like types, chrono durations. Declare a `primitive-type` with a
target type and both conversions.

```xml
<primitive-type name="std::optional&lt;double&gt;" target-lang-api-name="PyFloat">
    <include file-name="optional" location="global"/>
    <conversion-rule>
        <native-to-target>
            if (%in.has_value())
                return PyFloat_FromDouble(%in.value());
            Py_RETURN_NONE;
        </native-to-target>
        <target-to-native>
            <add-conversion type="PyFloat" check="PyFloat_Check(%in)">
                %out = std::optional&lt;double&gt;(PyFloat_AsDouble(%in));
            </add-conversion>
            <add-conversion type="Py_None" check="%in == Py_None">
                %out = std::nullopt;
            </add-conversion>
        </target-to-native>
    </conversion-rule>
</primitive-type>
```

Stub files show an unknown name for such a type. Put `pyi-type="Optional[float]"` on each function
argument or return that uses it. Check the stub generator output (see `verification.md`).

A `size_t`-like typedef that has no entry needs
`<primitive-type name="std::size_t" target-lang-api-name="PyLong"/>`. See "Types with no entry"
below.

A wrapper class that must look like a Python builtin (a class around a `bool`) is a `primitive-type`
with both conversions. If it has no default constructor and sits in a container, add
`default-constructor="MinBool(false)"`: container conversion default-constructs elements and the
generated code does not compile without it.

```xml
<primitive-type name="Flag" default-constructor="Flag(false)">
    <conversion-rule>
        <native-to-target>return PyBool_FromLong(%in.value());</native-to-target>
        <target-to-native>
            <add-conversion type="PyBool">%out = Flag(%in == Py_True);</add-conversion>
        </target-to-native>
    </conversion-rule>
</primitive-type>
```

Standard sequences and maps already have conversions. Add a `container-type` only for a custom
container. `std::span` and live views are covered in `typesystem-pitfalls.md` (Opaque containers, Standard
containers).

Extra input conversions for a value type: when a function taking `const Tag &` should also accept
`None` and `str`, add conversions on the `value-type` itself.

```xml
<value-type name="Tag">
    <conversion-rule>
        <target-to-native replace="no">
            <add-conversion type="Py_None">
            SBK_UNUSED(%in)
            %out = %OUTTYPE();
            </add-conversion>
            <add-conversion type="PyUnicode" check="Shiboken::String::check(%in)">
            %out = %OUTTYPE(std::string(Shiboken::String::toCString(%in)), 0);
            </add-conversion>
        </target-to-native>
    </conversion-rule>
</value-type>
```

- `replace` defaults to `yes`. That drops the implicit conversions shiboken derived from the
  class, such as one from an implicit `Tag(int)` constructor. With `replace="yes"`, `describe(5)`
  raised `ValueError ... called with wrong argument values`; with `replace="no"` it worked. A `Tag`
  argument and `Tag(5)` still worked in both. Use `replace="no"` unless you mean to remove them.
- The signature and error text still listed `Tag | int` after `replace="yes"` dropped `int`, and
  listed neither `None` nor `str` in both cases. Set `pyi-type` on the arguments if stubs matter.

## Smart pointers

`smart-pointer-type` binds each instantiation as a handle class, such as `shared_ptr_Payload`. Use
it when Python must hold the smart pointer itself: shared ownership or a move into C++.

```xml
<system-include file-name="memory"/>
<system-include file-name="optional"/>
<namespace-type name="std" generate="no">
    <smart-pointer-type name="shared_ptr" type="shared" getter="get"
                        value-check-method="operator bool" ref-count-method="use_count"
                        reset-method="reset" to-python="null-as-none" instantiations="Payload">
        <include file-name="memory" location="global"/>
    </smart-pointer-type>
    <smart-pointer-type name="unique_ptr" type="unique" getter="get"
                        value-check-method="operator bool" reset-method="reset"
                        to-python="null-as-none" instantiations="Payload">
        <include file-name="memory" location="global"/>
    </smart-pointer-type>
    <smart-pointer-type name="optional" type="value-handle" getter="value"
                        value-check-method="has_value" to-python="null-as-none"
                        instantiations="int">
        <include file-name="optional" location="global"/>
        <conversion-rule>
            <target-to-native>
                <add-conversion type="Py_None">
                SBK_UNUSED(%in)
                %out = std::nullopt;
                </add-conversion>
                <add-conversion type="InstType" check="%CHECKTYPE[%OUTTYPE_0](%in)">
                %OUTTYPE_0 v = %CONVERTTOCPP[%OUTTYPE_0](%in);
                %out = %OUTTYPE(v);
                </add-conversion>
            </target-to-native>
        </conversion-rule>
    </smart-pointer-type>
</namespace-type>
```

- `to-python="null-as-none"` returns `None` for an empty result. Without it Python gets a falsy
  handle. `None` is accepted as an empty argument either way.
- Methods forward to the pointee (`sp.value()`). Each returned handle is a copy, so it counts in
  `use_count()`. A `unique_ptr` passed by value moves: the Python handle becomes falsy.
- A bare `Payload` argument is rejected. Wrap it: `shared_ptr_Payload(Payload(9))`. The handle
  takes ownership, and the old `Payload` wrapper is invalidated when C++ deletes the object.
- A pointee wrapper lives only as long as its handle (`known-issues.md`, entry 8). Bind the
  handle to a name before calling methods.
- An empty `std::optional` handle aborts the process on `value()` or `repr()` (`known-issues.md`,
  entry 9). `<optional>` needs the `system-include` (`known-issues.md`, entry 10).

Value-handle or plain value: `std::optional<int>` as a value-handle gives Python an
`optional_int` object, not an `int`. `o + 1` raised `TypeError` and `o == 42` was `False`. The
`primitive-type` form above gives a plain number or `None` but needs both conversions per type.
Prefer it for scalars.

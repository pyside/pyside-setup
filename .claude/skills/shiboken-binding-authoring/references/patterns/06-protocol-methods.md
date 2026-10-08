# 6. Python protocol methods

Add `add-function` entries with the Python name. Documented locals for sequence methods: `_i`
(index), `_key`, `_value`. Return `nullptr` from methods and `-1` from setters on error.

```xml
<add-function signature="__len__" return-type="int">
    <inject-code class="target" position="beginning">
        return %CPPSELF.size();
    </inject-code>
</add-function>
<add-function signature="__getitem__">
    <inject-code class="target" position="beginning">
        if (_i &lt; 0 || _i &gt;= %CPPSELF.size()) {
            Shiboken::Errors::setIndexOutOfBounds(_i, 0, %CPPSELF.size());
            return nullptr;
        }
        int _item = %CPPSELF.at(_i);
        return %CONVERTTOPYTHON[int](_item);
    </inject-code>
</add-function>
```

Type rules, checked against the generator:

- `Py_ssize_t` has no type entry in the typesystem. Use `int` (or another type the typesystem knows).
- `%CPPTYPE::value_type` has no type entry. Name the element type.
- `%CONVERTTOPYTHON[...]` takes a named variable. A call expression such as `at(_i)` is rejected.
  Store the value in a local first, as shown.

For `__repr__`, `__reduce__`, `__enter__` and `__exit__` the shape is the same: one `add-function`,
one injected body. A hash needs only `hash-function="..."` on the type. Comparison with a foreign
type: `add-function signature="operator==(PyUnicode)" return-type="bool"`.

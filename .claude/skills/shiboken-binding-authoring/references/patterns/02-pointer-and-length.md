# 2. Pointer plus length, C arrays, raw memory

Python shape: `bytes` or a buffer in, `bytes` or `memoryview` out.

- Pointer to a fixed or described array and nothing else:
  `<modify-argument index="2"><array/></modify-argument>`. No code.
- Caller-allocated output buffer (`fill(char *buf, size_t len)`): remove the pointer argument, keep
  the length as a Python argument, allocate, call, return a copy.

```xml
<modify-function signature="fill(char*,std::size_t)const">
    <modify-argument index="return" pyi-type="bytes">
        <replace-type modified-type="PyObject"/>
    </modify-argument>
    <modify-argument index="1"><remove-argument/></modify-argument>
    <inject-code class="target" position="beginning">
        std::vector&lt;char&gt; _buf;
        try {
            _buf.resize(%2);
        } catch (const std::exception &amp;) {
            PyErr_NoMemory();
            return nullptr;
        }
        int _n = %CPPSELF.%FUNCTION_NAME(_buf.data(), _buf.size());
        %PYARG_0 = PyBytes_FromStringAndSize(_buf.data(), _n);
    </inject-code>
</modify-function>
```

The length comes from Python, so a huge value must not terminate the process. `std::vector` throws
`std::bad_alloc` and the uncaught exception aborts the interpreter. Catch it inside the injected
code. `exception-handling` does not help here: it wraps only the call shiboken generates, not code
you inject. Check that the stub generator knows the kept length argument's type: add
`pyi-type="int"` on it when it is a custom primitive such as `std::size_t`.

- Buffer input: `replace-type modified-type="PyBuffer"` on the pointer, `remove-argument` on the
  length, and a `class="native"` conversion rule that calls `Shiboken::Buffer::getPointer` and
  `PyObject_Length`. Check the pointer for null.
- Returned raw memory: `Shiboken::Buffer::newObject(ptr, size, Shiboken::Buffer::ReadWrite)`. The
  view is only valid while the owner lives. Say so.
- Binary data: never go through a NUL-terminated string. It truncates and returns `str`. Use
  `PyBytes_FromStringAndSize`.
- A 64-bit length must not be narrowed to `int` or `unsigned int` without a check.

// Copyright (C) 2022 The Qt Company Ltd.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
// Qt-Security score:significant reason:default

#ifndef SBKNUMPYVIEW_H
#define SBKNUMPYVIEW_H

#include <sbkpython.h>
#include <shibokenmacros.h>

#include <iosfwd>

namespace Shiboken::Numpy
{

/*!
    \brief Check whether the object \a pyIn is a PyArrayObject
*/
LIBSHIBOKEN_API bool check(PyObject *pyIn);

/*!
    \class Shiboken::Numpy::View

    \brief A simple view of an up to 2 dimensional, C-contiguous array of a standard
    type. It can be passed to compilation units that do not include the
    numpy headers.

    \inmodule libshiboken
*/
struct LIBSHIBOKEN_API View
{
    enum Type { Int, Unsigned, Float, Double, Int16, Unsigned16, Int64, Unsigned64 };

    static View fromPyObject(PyObject *pyIn);

    explicit operator bool() const { return ndim > 0; }

    /*!
        Returns whether \a rhs is of the same type and dimensionality.
    */
    bool sameLayout(const View &rhs) const;
    /*!
        Returns whether \a rhs is of the same type, dimensionality and size.
    */
    bool sameSize(const View &rhs) const;

    int ndim = 0;
    Py_ssize_t dimensions[2]{0, 0};
    Py_ssize_t stride[2]{0, 0};
    void *data = nullptr;
    Type type = Int;
};

LIBSHIBOKEN_API std::ostream &operator<<(std::ostream &, const View &v);

} //namespace Shiboken::Numpy

#endif // SBKNUMPYVIEW_H

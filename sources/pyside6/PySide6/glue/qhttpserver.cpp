// Copyright (C) 2022 The Qt Company Ltd.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
// Qt-Security score:significant reason:default

/*********************************************************************
 * INJECT CODE
 ********************************************************************/

// @snippet qhttpserver-functor-classes
struct QHttpServerRouteHandler: public Shiboken::PyObjectHolder
{
    using Shiboken::PyObjectHolder::PyObjectHolder;

    QString operator()(const QHttpServerRequest &request) const
    {
        Shiboken::GilState state;
        auto *requestPtr = &request;
        Shiboken::AutoDecRef arglist(PyTuple_New(1));
        PyTuple_SetItem(arglist, 0,
                        %CONVERTTOPYTHON[QHttpServerRequest *](requestPtr));
        Shiboken::AutoDecRef ret(PyObject_CallObject(object(), arglist));
        if (PyErr_Occurred())
            PyErr_Print();
        if (ret.isNull())
            return QString{};
        QString cppResult = %CONVERTTOCPP[QString](ret);
        return cppResult;
    }
};

struct QHttpServerAddAfterRequestHandler : public Shiboken::PyObjectHolder
{
    using Shiboken::PyObjectHolder::PyObjectHolder;

    void operator()(const QHttpServerRequest &request, QHttpServerResponse &response)
    {
        Shiboken::GilState state;
        Shiboken::AutoDecRef arglist(PyTuple_New(2));
        auto *responsePtr = &response;
        auto *requestPtr = &request;
        PyTuple_SetItem(arglist, 0,
                        %CONVERTTOPYTHON[QHttpServerRequest *](requestPtr));
        PyTuple_SetItem(arglist, 1,
                        %CONVERTTOPYTHON[QHttpServerResponse *](responsePtr));
        Shiboken::AutoDecRef ret(PyObject_CallObject(object(), arglist));
        if (PyErr_Occurred())
            PyErr_Print();
    }
};
// @snippet qhttpserver-functor-classes

// @snippet qhttpserver-route
QString rule = %CONVERTTOCPP[QString](%PYARG_1);
auto *callable = %PYARG_2;
const bool cppResult = %CPPSELF.%FUNCTION_NAME(rule, QHttpServerRouteHandler(callable));
%PYARG_0 = %CONVERTTOPYTHON[bool](cppResult);
// @snippet qhttpserver-route

// @snippet qhttpserver-addafterrequesthandler
auto *callable = %PYARG_2;
%CPPSELF.%FUNCTION_NAME(%1, QHttpServerAddAfterRequestHandler(callable));
// @snippet qhttpserver-addafterrequesthandler

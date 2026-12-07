# Copyright (C) 2025 Ford Motor Company
# SPDX-License-Identifier: BSD-3-Clause

PYSIDE_TEST(repfile_test.py)
PYSIDE_TEST(dynamic_types_test.py)
PYSIDE_TEST(integration_test.py)

add_subdirectory(cpp_interop)
# Free-threaded builds only
if(SHIBOKEN_PYTHON_FREE_THREADED)
    PYSIDE_TEST(remoteobjects_freethreading_test.py)
endif()

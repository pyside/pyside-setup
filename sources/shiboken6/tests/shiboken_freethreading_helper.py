# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0

'''Helper classes and functions for free-threaded builds.
   Import *after* the test path setup for shiboken6 to be found.'''

import sys
import sysconfig
import time

from shiboken6 import Shiboken


def suppress_crash_dialogs() -> None:
    '''A crash on Windows reports to stderr instead of opening a dialog that blocks the run.
       The error mode is inherited by child processes, the CRT report mode is not.'''
    if sys.platform != "win32":
        return
    import ctypes
    import msvcrt
    kernel32 = ctypes.windll.kernel32
    # SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX
    kernel32.SetErrorMode(kernel32.GetErrorMode() | 0x8003)
    if hasattr(msvcrt, "CrtSetReportMode"):     # debug CRT only
        for mode in (msvcrt.CRT_WARN, msvcrt.CRT_ERROR, msvcrt.CRT_ASSERT):
            msvcrt.CrtSetReportMode(mode, msvcrt.CRTDBG_MODE_FILE)
            msvcrt.CrtSetReportFile(mode, msvcrt.CRTDBG_FILE_STDERR)


suppress_crash_dialogs()


def is_free_threaded() -> bool:
    return bool(sysconfig.get_config_var("Py_GIL_DISABLED"))


def has_failpoint_hooks() -> bool:
    return hasattr(Shiboken, "armFailpoint")


def child_tail(output: bytes | str, lines=20) -> None:
    '''The last lines of a child process, for a failure message.'''
    if isinstance(output, bytes):
        output = output.decode(errors="replace")
    return "\n".join((output or "").splitlines()[-lines:])


def wait_reached(name: str, timeout=5.0) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if Shiboken.failpointReached(name):
            return True
        time.sleep(0.001)
    return False

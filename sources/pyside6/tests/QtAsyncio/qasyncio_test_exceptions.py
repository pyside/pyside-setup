# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
from __future__ import annotations

"""Exception reporting tests for QtAsyncio."""

import gc
import os
import sys
import unittest
import weakref
from unittest.mock import patch

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths
init_test_paths(False)

import asyncio
import PySide6.QtAsyncio as QtAsyncio


class QAsyncioTestCaseExceptions(unittest.TestCase):

    def test_default_exception_handler_accepts_sparse_contexts(self):
        async def main():
            loop = asyncio.get_running_loop()
            error = RuntimeError("boom")
            handle = loop.call_soon(lambda: None)

            with patch("asyncio.base_events.logger.error") as log_error:
                loop.default_exception_handler({
                    "message": "message and exception",
                    "exception": error,
                })
                loop.default_exception_handler({
                    "message": "message and handle",
                    "handle": handle,
                })

            self.assertEqual(log_error.call_count, 2)
            self.assertTrue(any(call.args[0].startswith("message and exception")
                                for call in log_error.call_args_list))
            self.assertTrue(any(call.args[0].startswith("message and handle")
                                for call in log_error.call_args_list))

        QtAsyncio.run(main(), keep_running=False)

    def test_message_exception_context(self):
        reported = []

        async def main():
            loop = asyncio.get_running_loop()
            loop.set_exception_handler(lambda context: reported.append(context))
            error = RuntimeError("boom")
            loop.call_exception_handler({
                "message": "message only",
                "exception": error,
            })
            await asyncio.sleep(0)

        QtAsyncio.run(main(), keep_running=False)
        self.assertEqual(len(reported), 1)
        self.assertEqual(reported[0]["message"], "message only")
        self.assertIsInstance(reported[0]["exception"], RuntimeError)

    def test_handle_context(self):
        reported = []

        async def main():
            loop = asyncio.get_running_loop()
            loop.set_exception_handler(lambda context: reported.append(context))

            def callback():
                raise RuntimeError("callback")

            loop.call_soon(callback)
            await asyncio.sleep(0)
            await asyncio.sleep(0)

        QtAsyncio.run(main(), keep_running=False)
        self.assertEqual(len(reported), 1)
        self.assertIn("handle", reported[0])
        self.assertIsInstance(reported[0]["exception"], RuntimeError)

    def test_future_callbacks_run_once_after_completion(self):
        async def main():
            loop = asyncio.get_running_loop()
            future = loop.create_future()
            completed = []
            future.add_done_callback(completed.append)
            future.set_result("result")

            with self.assertRaises(asyncio.InvalidStateError):
                future.set_result("replacement")
            with self.assertRaises(asyncio.InvalidStateError):
                future.set_exception(RuntimeError("replacement"))

            await asyncio.sleep(0)
            self.assertEqual(completed, [future])

        QtAsyncio.run(main(), keep_running=False)

    def test_awaited_and_caught_failure_is_not_reported(self):
        reported = []

        async def main():
            loop = asyncio.get_running_loop()
            loop.set_exception_handler(lambda context: reported.append(context))

            async def fail():
                raise RuntimeError("caught")

            task = asyncio.create_task(fail())
            try:
                await task
            except RuntimeError:
                pass
            await asyncio.sleep(0)
            gc.collect()

        QtAsyncio.run(main(), keep_running=False)
        self.assertEqual(reported, [])

    def test_unretrieved_failure_is_reported_once_after_gc(self):
        reported = []

        async def main():
            loop = asyncio.get_running_loop()
            loop.set_exception_handler(lambda context: reported.append(context))

            async def fail():
                raise RuntimeError("unretrieved")

            task = asyncio.create_task(fail())
            await asyncio.sleep(0)
            task_ref = weakref.ref(task)
            del task
            gc.collect()
            await asyncio.sleep(0)
            gc.collect()
            self.assertIsNone(task_ref())

        QtAsyncio.run(main(), keep_running=False)
        self.assertEqual(len(reported), 1)
        self.assertIsInstance(reported[0]["exception"], RuntimeError)


if __name__ == "__main__":
    unittest.main()

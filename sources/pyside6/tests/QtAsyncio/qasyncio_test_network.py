# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR GPL-3.0-only WITH Qt-GPL-exception-1.0
from __future__ import annotations

"""Network I/O tests for QtAsyncio."""

import os
import socket
import sys
import threading
import unittest

from pathlib import Path
sys.path.append(os.fspath(Path(__file__).resolve().parents[1]))
from init_paths import init_test_paths
init_test_paths(False)

import asyncio
import PySide6.QtAsyncio as QtAsyncio


def tcp_listening_socket():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    sock.setblocking(False)
    return sock


class QAsyncioTestCaseDNS(unittest.TestCase):

    def test_localhost_dns(self):
        async def main():
            loop = asyncio.get_running_loop()
            infos = await loop.getaddrinfo(
                "localhost", 80, family=socket.AF_UNSPEC,
                type=socket.SOCK_STREAM)
            names = await loop.getnameinfo(infos[0][4], 0)
            self.assertTrue(infos)
            self.assertTrue(names[0])

        QtAsyncio.run(main(), keep_running=False)


@unittest.skipIf(os.name == "nt", "socketpair() is not available on Windows")
class QAsyncioTestCaseSelectors(unittest.TestCase):

    def test_read_write_replace_remove_and_fd_reuse(self):
        async def main():
            loop = asyncio.get_running_loop()
            left, right = socket.socketpair()
            left.setblocking(False)
            right.setblocking(False)
            calls = []

            loop.add_reader(left.fileno(), lambda: calls.append("first"))
            left_fileno = left.fileno()
            loop.add_reader(left.fileno(),
                            lambda: calls.append("replacement"))
            right.sendall(b"x")
            await asyncio.sleep(0.01)
            self.assertIn("replacement", calls)
            self.assertNotIn("first", calls)

            loop.remove_reader(left.fileno())
            right.sendall(b"y")
            await asyncio.sleep(0.01)
            calls_before = len(calls)
            loop.add_writer(left.fileno(),
                            lambda: calls.append("writable"))
            await asyncio.sleep(0.01)
            self.assertGreaterEqual(len(calls), calls_before)

            loop.remove_writer(left.fileno())
            loop.add_reader(left.fileno(), lambda: (
                loop.remove_reader(left.fileno()),
                calls.append("removed_inside")))
            right.sendall(b"z")
            await asyncio.sleep(0.01)
            self.assertIn("removed_inside", calls)
            count = calls.count("removed_inside")
            right.sendall(b"q")
            await asyncio.sleep(0.01)
            self.assertEqual(calls.count("removed_inside"), count)

            left.close()
            right.close()
            replacement_left, replacement_right = socket.socketpair()
            replacement_left.setblocking(False)
            replacement_right.setblocking(False)
            loop.add_reader(replacement_left.fileno(),
                            lambda: calls.append("fd_reuse"))
            replacement_right.sendall(b"r")
            await asyncio.sleep(0.01)
            if replacement_left.fileno() == left_fileno:
                self.assertIn("fd_reuse", calls)
            loop.remove_reader(replacement_left.fileno())
            replacement_left.close()
            replacement_right.close()

        QtAsyncio.run(main(), keep_running=False)

    def test_socket_objects_are_accepted_like_file_descriptors(self):
        async def main():
            loop = asyncio.get_running_loop()
            left, right = socket.socketpair()
            left.setblocking(False)
            calls = []

            loop.add_reader(left, lambda: calls.append("first"))
            loop.add_reader(left, lambda: calls.append("replacement"))
            right.sendall(b"x")
            await asyncio.sleep(0.01)
            self.assertIn("replacement", calls)
            self.assertNotIn("first", calls)

            self.assertTrue(loop.remove_reader(left))
            calls_before = len(calls)
            right.sendall(b"y")
            await asyncio.sleep(0.01)
            self.assertEqual(len(calls), calls_before)

            loop.add_writer(left, lambda: calls.append("writable"))
            await asyncio.sleep(0.01)
            self.assertIn("writable", calls)
            self.assertTrue(loop.remove_writer(left))
            calls_before = len(calls)
            await asyncio.sleep(0.01)
            self.assertEqual(len(calls), calls_before)

            left.close()
            right.close()

        QtAsyncio.run(main(), keep_running=False)

    def test_callback_exception_reaches_exception_handler(self):
        reported = []

        async def main():
            loop = asyncio.get_running_loop()
            loop.set_exception_handler(lambda context: reported.append(context))
            left, right = socket.socketpair()
            left.setblocking(False)

            def fail():
                raise RuntimeError("selector callback")

            loop.add_reader(left.fileno(), fail)
            right.sendall(b"x")
            await asyncio.sleep(0.02)
            loop.remove_reader(left.fileno())
            left.close()
            right.close()

        QtAsyncio.run(main(), keep_running=False)
        self.assertTrue(reported)
        self.assertIsInstance(reported[0]["exception"], RuntimeError)


class QAsyncioTestCaseTCP(unittest.TestCase):

    def test_sock_connect_recv_recv_into_sendall_accept(self):
        async def main():
            loop = asyncio.get_running_loop()
            server = tcp_listening_socket()
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.setblocking(False)
            await loop.sock_connect(client, server.getsockname())

            accepted, _ = await loop.sock_accept(server)
            accepted.setblocking(False)
            await loop.sock_sendall(client, b"hello")
            self.assertEqual(await loop.sock_recv(accepted, 5), b"hello")

            await loop.sock_sendall(accepted, b"world")
            first = bytearray(5)
            received = await loop.sock_recv_into(client, first)
            self.assertEqual(received, 5)
            self.assertEqual(bytes(first), b"world")

            accepted.close()
            client.close()
            server.close()

        QtAsyncio.run(main(), keep_running=False)

    def test_create_connection_protocol_and_open_connection_echo(self):
        async def main():
            loop = asyncio.get_running_loop()
            server = tcp_listening_socket()
            address = server.getsockname()
            order = []
            payload = b"protocol echo"

            class EchoProtocol(asyncio.Protocol):
                def connection_made(self, transport):
                    order.append("connection_made")
                    transport.write(payload)

                def data_received(self, data):
                    order.append("data_received")
                    self.data = data
                    transport = getattr(self, "transport", None)
                    if transport is not None:
                        transport.close()

            server_thread_done = threading.Event()

            def serve():
                server.setblocking(True)
                conn, _ = server.accept()
                conn.settimeout(2)
                data = conn.recv(len(payload))
                conn.sendall(data)
                conn.close()
                server_thread_done.set()

            thread = threading.Thread(target=serve)
            thread.start()
            protocol = EchoProtocol()
            transport, returned = await loop.create_connection(
                lambda: protocol, *address)
            protocol.transport = transport
            await asyncio.sleep(0.02)
            self.assertIs(returned, protocol)
            transport.close()
            thread.join(timeout=2)
            server.close()
            self.assertTrue(server_thread_done.is_set())
            self.assertEqual(order[:2], ["connection_made", "data_received"])

            echo_server = tcp_listening_socket()
            echo_address = echo_server.getsockname()

            async def server_side():
                client, _ = await loop.sock_accept(echo_server)
                client.setblocking(False)
                data = await loop.sock_recv(client, 6)
                await loop.sock_sendall(client, b"hello:" + data)
                client.close()

            server_task = asyncio.create_task(server_side())
            reader, writer = await asyncio.open_connection(*echo_address)
            writer.write(b"world!")
            await writer.drain()
            self.assertEqual(await reader.read(12), b"hello:world!")
            await server_task
            writer.close()
            await writer.wait_closed()
            echo_server.close()

        QtAsyncio.run(main(), keep_running=False)

    def test_refused_cancel_eof_and_large_write(self):
        async def main():
            loop = asyncio.get_running_loop()

            unused = tcp_listening_socket()
            refused_address = unused.getsockname()
            unused.close()
            with self.assertRaises(ConnectionRefusedError):
                await asyncio.open_connection(*refused_address)

            server = tcp_listening_socket()
            address = server.getsockname()
            cancel_task = asyncio.create_task(
                asyncio.open_connection(*address))
            await asyncio.sleep(0)
            cancel_task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await cancel_task
            server.close()

            eof_server = tcp_listening_socket()
            eof_address = eof_server.getsockname()

            async def close_side():
                client, _ = await loop.sock_accept(eof_server)
                client.close()

            eof_task = asyncio.create_task(close_side())
            reader, writer = await asyncio.open_connection(*eof_address)
            await eof_task
            self.assertEqual(await reader.read(), b"")
            writer.close()
            await writer.wait_closed()
            eof_server.close()

            large_server = tcp_listening_socket()
            large_address = large_server.getsockname()
            receive_done = threading.Event()
            start_reading = threading.Event()
            received = bytearray()

            def receive_large():
                large_server.setblocking(True)
                conn, _ = large_server.accept()
                conn.settimeout(5)
                # Read only after the writer pauses. The kernel buffer
                # size decides how much data that takes, so the test
                # must not assume a fixed size.
                start_reading.wait(timeout=10)
                while True:
                    part = conn.recv(65536)
                    if not part:
                        break
                    received.extend(part)
                conn.close()
                receive_done.set()

            thread = threading.Thread(target=receive_large)
            thread.start()

            class FlowProtocol(asyncio.Protocol):
                def __init__(self):
                    self.paused = False
                    self.resumed = False

                def connection_made(self, transport):
                    self.transport = transport

                def pause_writing(self):
                    self.paused = True

                def resume_writing(self):
                    self.resumed = True

            protocol = FlowProtocol()
            transport, _ = await loop.create_connection(
                lambda: protocol, *large_address)
            block = b"x" * (64 * 1024)
            total = 0
            # Write until the transport pauses. The cap stops the loop
            # if pause_writing() never comes.
            while not protocol.paused and total < 64 * 1024 * 1024:
                transport.write(block)
                total += len(block)
            self.assertTrue(protocol.paused)
            start_reading.set()
            transport.close()
            # Await instead of join(): a blocking join would stop the
            # loop from flushing the transport buffer.
            await loop.run_in_executor(None, receive_done.wait, 10)
            thread.join(timeout=5)
            large_server.close()
            self.assertTrue(receive_done.is_set())
            self.assertEqual(len(received), total)

        QtAsyncio.run(main(), keep_running=False)

    def test_out_of_scope_apis_remain_unimplemented(self):
        async def main():
            loop = asyncio.get_running_loop()
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setblocking(False)

            calls = [
                lambda: loop.sock_recvfrom(sock, 1),
                lambda: loop.sock_recvfrom_into(sock, bytearray(1)),
                lambda: loop.sock_sendto(sock, b"x", ("127.0.0.1", 9)),
                lambda: loop.sock_sendfile(sock, None),
                lambda: loop.create_datagram_endpoint(asyncio.DatagramProtocol),
                lambda: loop.connect_read_pipe(asyncio.Protocol, None),
                lambda: loop.connect_write_pipe(asyncio.Protocol, None),
                lambda: loop.create_server(asyncio.Protocol, "127.0.0.1", 0),
                lambda: loop.create_unix_server(asyncio.Protocol, "/unused"),
                lambda: loop.create_unix_connection(
                    asyncio.Protocol, "/unused"),
                lambda: loop.connect_accepted_socket(
                    asyncio.Protocol, sock),
                lambda: loop.start_tls(sock, asyncio.Protocol,
                                       None),
                lambda: loop.create_connection(
                    asyncio.Protocol, "127.0.0.1", 443, ssl=True),
            ]
            for call in calls:
                try:
                    result = call()
                    if hasattr(result, "__await__"):
                        await result
                except NotImplementedError:
                    pass
                else:
                    self.fail("out-of-scope API did not raise NotImplementedError")
            sock.close()

        QtAsyncio.run(main(), keep_running=False)


if __name__ == "__main__":
    unittest.main()

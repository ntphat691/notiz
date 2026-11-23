"""Tests for the native messaging host. Run with: npm run test:host"""

from __future__ import annotations

import io
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import install  # noqa: E402
import notiz_host as host  # noqa: E402


def frame(message: object) -> bytes:
    body = json.dumps(message).encode("utf-8")
    return struct.pack("=I", len(body)) + body


def unframe_all(data: bytes) -> list[dict]:
    messages, offset = [], 0
    while offset < len(data):
        (length,) = struct.unpack("=I", data[offset : offset + 4])
        offset += 4
        messages.append(json.loads(data[offset : offset + length].decode("utf-8")))
        offset += length
    return messages


class WorkspaceTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "workspace"
        self.ws = host.Workspace(self.root)
        self.ws.ensure_exists()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def call(self, op: str, **params: object) -> dict:
        return host.handle_request(self.ws, {"id": "1", "op": op, "params": params})


class PathSafetyTests(WorkspaceTestCase):
    def test_relative_path_resolves_inside_root(self) -> None:
        self.assertEqual(self.ws.resolve("topics/a.md"), self.ws.root / "topics" / "a.md")

    def test_empty_path_is_root(self) -> None:
        self.assertEqual(self.ws.resolve(""), self.ws.root)

    def test_rejects_escaping_and_absolute_paths(self) -> None:
        for bad in ("../x", "topics/../../x", "C:\\Windows\\x", "C:x", "/etc/x", "\\x", "\\\\srv\\share\\x"):
            with self.subTest(path=bad), self.assertRaises(host.HostError):
                self.ws.resolve(bad)

    def test_dotdot_that_stays_inside_is_allowed(self) -> None:
        self.assertEqual(self.ws.resolve("a/../b.md"), self.ws.root / "b.md")


class OperationTests(WorkspaceTestCase):
    def test_ping_reports_versions_and_root(self) -> None:
        result = self.call("ping")["result"]
        self.assertEqual(result["protocol_version"], host.PROTOCOL_VERSION)
        self.assertEqual(result["workspace_root"], str(self.ws.root))

    def test_write_then_read_round_trip_with_unicode(self) -> None:
        content = "Ghi chú tiếng Việt\nline 2\n"
        written = self.call("write_text", path="topics/t/notes/n.md", content=content)
        self.assertTrue(written["ok"], written)
        self.assertEqual(written["result"]["bytes"], len(content.encode("utf-8")))
        self.assertEqual(self.call("read_text", path="topics/t/notes/n.md")["result"]["content"], content)

    def test_write_leaves_no_temp_files(self) -> None:
        self.call("write_text", path="a.txt", content="one")
        self.call("write_text", path="a.txt", content="two")
        self.assertEqual(sorted(p.name for p in self.ws.root.iterdir()), [".notiz", "a.txt"])
        self.assertEqual((self.ws.root / "a.txt").read_text(encoding="utf-8"), "two")

    def test_read_missing_file(self) -> None:
        self.assertEqual(self.call("read_text", path="nope.md")["error"]["code"], "not_found")

    def test_write_outside_workspace_is_refused(self) -> None:
        response = self.call("write_text", path="../evil.txt", content="x")
        self.assertEqual(response["error"]["code"], "path_outside_workspace")
        self.assertFalse((self.root.parent / "evil.txt").exists())

    def test_list_dir_and_make_dir(self) -> None:
        self.assertTrue(self.call("make_dir", path="topics/b")["ok"])
        self.call("write_text", path="topics/a.md", content="abc")
        entries = self.call("list_dir", path="topics")["result"]["entries"]
        self.assertEqual(
            [(e["name"], e["kind"], e["size"]) for e in entries],
            [("a.md", "file", 3), ("b", "dir", 0)],
        )

    def test_invalid_requests(self) -> None:
        self.assertEqual(self.call("delete_everything")["error"]["code"], "unknown_op")
        self.assertEqual(self.call("read_text")["error"]["code"], "invalid_params")
        self.assertEqual(host.handle_request(self.ws, "junk")["error"]["code"], "invalid_request")


class WireProtocolTests(WorkspaceTestCase):
    def test_serve_answers_each_request_in_order(self) -> None:
        stdin = io.BytesIO(
            frame({"id": "a", "op": "ping", "params": {}})
            + frame({"id": "b", "op": "read_text", "params": {"path": "missing"}})
        )
        stdout = io.BytesIO()
        host.serve(stdin, stdout, self.ws)
        replies = unframe_all(stdout.getvalue())
        self.assertEqual([(r["id"], r["ok"]) for r in replies], [("a", True), ("b", False)])

    def test_oversized_response_becomes_error(self) -> None:
        big = {"id": "x", "ok": True, "result": {"content": "a" * (host.MAX_OUTGOING_BYTES + 1)}}
        (reply,) = unframe_all(host.encode_message(big))
        self.assertEqual(reply["error"]["code"], "response_too_large")
        self.assertEqual(reply["id"], "x")


class StartupTests(unittest.TestCase):
    def test_broken_config_is_reported_on_every_request(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "host-config.json"
            config.write_text('{"workspace_root": "C:\\bad\\escape"}', encoding="utf-8")
            ws = host.open_workspace(config)
        self.assertIsInstance(ws, host.HostError)
        reply = host.handle_request(ws, {"id": "1", "op": "ping", "params": {}})
        self.assertEqual(reply["error"]["code"], "config_error")

    def test_valid_config_creates_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ws"
            config = Path(tmp) / "host-config.json"
            config.write_text(json.dumps({"workspace_root": str(root)}), encoding="utf-8")
            ws = host.open_workspace(config)
            self.assertIsInstance(ws, host.Workspace)
            self.assertTrue((root / host.INTERNAL_DIR).is_dir())


class InstallTests(unittest.TestCase):
    def test_extension_id_has_32_letters_a_to_p(self) -> None:
        extension_id = install.extension_id_from_key("AAAA")
        self.assertRegex(extension_id, r"^[a-p]{32}$")

    def test_launcher_runs_host_script_next_to_it(self) -> None:
        content = install.launcher_content(r"C:\Python\python.exe")
        self.assertIn(r'"C:\Python\python.exe" "%~dp0notiz_host.py" %*', content)


if __name__ == "__main__":
    unittest.main()

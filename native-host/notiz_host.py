"""Native messaging host for the notiz extension.

The browser starts this script and talks to it over stdin/stdout.
Each message is UTF-8 JSON prefixed by its length as a 4-byte native-endian
unsigned integer.

The host is a thin file access layer:
- every path is relative to the workspace root,
- nothing outside the workspace can be read or written,
- only the Python standard library is used.

Keep the operations in sync with src/shared/host-protocol.ts.
"""

from __future__ import annotations

import json
import os
import struct
import sys
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, BinaryIO, Callable

HOST_VERSION = "0.1.0"
PROTOCOL_VERSION = 1

DEFAULT_WORKSPACE = r"D:\notiz-workspace"
CONFIG_FILE = Path(__file__).with_name("host-config.json")
INTERNAL_DIR = ".notiz"

# Chrome rejects messages from the host larger than 1 MB.
MAX_OUTGOING_BYTES = 1024 * 1024
# Chrome never sends more than 64 MB; anything larger means a broken stream.
MAX_INCOMING_BYTES = 64 * 1024 * 1024


class HostError(Exception):
    """Error reported back to the extension with a stable code."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


# ---------------------------------------------------------------------------
# Configuration and path safety
# ---------------------------------------------------------------------------


def load_workspace_root(config_file: Path = CONFIG_FILE) -> Path:
    """Read the workspace root from host-config.json, falling back to the default."""
    root = DEFAULT_WORKSPACE
    if config_file.is_file():
        config = json.loads(config_file.read_text(encoding="utf-8"))
        root = config.get("workspace_root") or DEFAULT_WORKSPACE
    return Path(root)


class Workspace:
    """File operations confined to one root directory."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def ensure_exists(self) -> None:
        """Create the workspace root and its internal folder if missing."""
        (self.root / INTERNAL_DIR).mkdir(parents=True, exist_ok=True)

    def resolve(self, relative: str) -> Path:
        """Turn a workspace-relative path into an absolute path inside the root.

        Raises HostError for absolute paths, drive letters, and anything that
        escapes the root after resolving "..", symlinks, or junctions.
        """
        if not isinstance(relative, str):
            raise HostError("invalid_path", "Path must be a string.")
        if "\x00" in relative:
            raise HostError("invalid_path", "Path contains a NUL character.")

        windows_view = PureWindowsPath(relative)
        if windows_view.drive or windows_view.root or PurePosixPath(relative).is_absolute():
            raise HostError("invalid_path", "Path must be relative to the workspace.")

        target = (self.root / relative).resolve()
        if target != self.root and self.root not in target.parents:
            raise HostError("path_outside_workspace", "Path points outside the workspace.")
        return target

    def display(self, path: Path) -> str:
        """Return a path relative to the root with forward slashes, for messages."""
        return path.relative_to(self.root).as_posix() or "."


# ---------------------------------------------------------------------------
# Operations
# ---------------------------------------------------------------------------


def op_ping(ws: Workspace, _params: dict[str, Any]) -> dict[str, Any]:
    return {
        "host_version": HOST_VERSION,
        "protocol_version": PROTOCOL_VERSION,
        "workspace_root": str(ws.root),
    }


def op_read_text(ws: Workspace, params: dict[str, Any]) -> dict[str, Any]:
    path = ws.resolve(require_str(params, "path"))
    if not path.is_file():
        raise HostError("not_found", f"File not found: {ws.display(path)}")
    return {"content": path.read_text(encoding="utf-8")}


def op_write_text(ws: Workspace, params: dict[str, Any]) -> dict[str, Any]:
    path = ws.resolve(require_str(params, "path"))
    content = require_str(params, "content")
    if path == ws.root or path.is_dir():
        raise HostError("is_directory", f"Path is a directory: {ws.display(path)}")

    data = content.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(path, data)
    return {"bytes": len(data)}


def op_list_dir(ws: Workspace, params: dict[str, Any]) -> dict[str, Any]:
    path = ws.resolve(require_str(params, "path"))
    if not path.is_dir():
        raise HostError("not_found", f"Directory not found: {ws.display(path)}")

    entries = []
    for child in sorted(path.iterdir(), key=lambda p: p.name.lower()):
        stat = child.stat()
        is_dir = child.is_dir()
        entries.append(
            {
                "name": child.name,
                "kind": "dir" if is_dir else "file",
                "size": 0 if is_dir else stat.st_size,
                "mtime": int(stat.st_mtime * 1000),
            }
        )
    return {"entries": entries}


def op_make_dir(ws: Workspace, params: dict[str, Any]) -> dict[str, Any]:
    path = ws.resolve(require_str(params, "path"))
    if path.exists() and not path.is_dir():
        raise HostError("is_file", f"A file already exists at: {ws.display(path)}")
    path.mkdir(parents=True, exist_ok=True)
    return {}


OPERATIONS: dict[str, Callable[[Workspace, dict[str, Any]], dict[str, Any]]] = {
    "ping": op_ping,
    "read_text": op_read_text,
    "write_text": op_write_text,
    "list_dir": op_list_dir,
    "make_dir": op_make_dir,
}


def require_str(params: dict[str, Any], name: str) -> str:
    value = params.get(name)
    if not isinstance(value, str):
        raise HostError("invalid_params", f'Parameter "{name}" must be a string.')
    return value


def write_atomic(path: Path, data: bytes) -> None:
    """Write to a temp file in the same folder, then replace the target.

    A crash mid-write leaves either the old file or the new one, never a
    truncated file.
    """
    fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except BaseException:
        Path(temp_name).unlink(missing_ok=True)
        raise


# ---------------------------------------------------------------------------
# Request handling and wire protocol
# ---------------------------------------------------------------------------


def handle_request(ws: Workspace | HostError, request: Any) -> dict[str, Any]:
    """Run one request and build the response. Never raises.

    `ws` is a HostError when startup failed (e.g. broken config); every request
    then gets that error so the extension can show the reason.
    """
    request_id = request.get("id") if isinstance(request, dict) else None
    try:
        if not isinstance(request, dict) or not isinstance(request_id, str):
            raise HostError("invalid_request", "Request must be an object with a string id.")
        if isinstance(ws, HostError):
            raise ws
        operation = OPERATIONS.get(request.get("op"))
        if operation is None:
            raise HostError("unknown_op", f"Unknown operation: {request.get('op')!r}")
        params = request.get("params") or {}
        if not isinstance(params, dict):
            raise HostError("invalid_params", "Params must be an object.")
        return {"id": request_id, "ok": True, "result": operation(ws, params)}
    except HostError as error:
        return error_response(request_id, error.code, error.message)
    except UnicodeDecodeError:
        return error_response(request_id, "not_utf8", "File is not valid UTF-8 text.")
    except OSError as error:
        return error_response(request_id, "os_error", f"{type(error).__name__}: {error.strerror or error}")
    except Exception as error:  # Last resort so one bad request cannot kill the host.
        return error_response(request_id, "internal_error", f"{type(error).__name__}: {error}")


def error_response(request_id: Any, code: str, message: str) -> dict[str, Any]:
    return {"id": request_id, "ok": False, "error": {"code": code, "message": message}}


def read_message(stream: BinaryIO) -> Any | None:
    """Read one framed message. Returns None when the browser closes the pipe."""
    header = stream.read(4)
    if len(header) < 4:
        return None
    (length,) = struct.unpack("=I", header)
    if length > MAX_INCOMING_BYTES:
        raise HostError("message_too_large", f"Incoming message of {length} bytes is too large.")
    body = stream.read(length)
    if len(body) < length:
        return None
    return json.loads(body.decode("utf-8"))


def encode_message(message: dict[str, Any]) -> bytes:
    """Frame a response, replacing it with an error if it exceeds Chrome's limit."""
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    if len(body) > MAX_OUTGOING_BYTES:
        fallback = error_response(
            message.get("id"),
            "response_too_large",
            f"Response of {len(body)} bytes exceeds the 1 MB limit.",
        )
        body = json.dumps(fallback).encode("utf-8")
    return struct.pack("=I", len(body)) + body


def serve(stdin: BinaryIO, stdout: BinaryIO, ws: Workspace | HostError) -> None:
    """Answer requests until the browser closes stdin."""
    while True:
        try:
            request = read_message(stdin)
        except (HostError, ValueError):
            # The stream is corrupt; there is no safe way to resynchronize.
            return
        if request is None:
            return
        stdout.write(encode_message(handle_request(ws, request)))
        stdout.flush()


def open_workspace(config_file: Path = CONFIG_FILE) -> Workspace | HostError:
    """Load the config and prepare the workspace, turning failures into a HostError.

    The host keeps serving even when this fails, so the side panel can show
    the reason instead of a bare "disconnected".
    """
    try:
        ws = Workspace(load_workspace_root(config_file))
    except (OSError, ValueError) as error:
        return HostError("config_error", f"Cannot read {config_file}: {error}")
    try:
        ws.ensure_exists()
    except OSError as error:
        # Not fatal: ping still reports the root and file operations return os_error.
        # stderr goes to the browser log; stdout is reserved for the protocol.
        print(f"notiz host: cannot create workspace {ws.root}: {error}", file=sys.stderr)
    return ws


def main() -> int:
    serve(sys.stdin.buffer, sys.stdout.buffer, open_workspace())
    return 0


if __name__ == "__main__":
    sys.exit(main())

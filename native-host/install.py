"""Register the notiz native messaging host for Chrome and Edge on Windows.

What it does (current user only, no administrator rights needed):
1. Compute the extension ID from the "key" in public/manifest.json.
2. Write host-config.json with the workspace root.
3. Write notiz_host.cmd, which starts notiz_host.py with this Python.
4. Write the host manifest com.ntphat691.notiz.json.
5. Point the browser registry keys at that manifest.

Generated files live next to this script and are ignored by git because
they contain machine-specific absolute paths.

Usage:
    python native-host/install.py [--workspace D:\\notiz-workspace] [--dry-run]
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path

HOST_NAME = "com.ntphat691.notiz"
HOST_DESCRIPTION = "notiz workspace file access"

HOST_DIR = Path(__file__).resolve().parent
REPO_ROOT = HOST_DIR.parent
EXTENSION_MANIFEST = REPO_ROOT / "public" / "manifest.json"

HOST_SCRIPT = HOST_DIR / "notiz_host.py"
HOST_CONFIG = HOST_DIR / "host-config.json"
HOST_LAUNCHER = HOST_DIR / "notiz_host.cmd"
HOST_MANIFEST = HOST_DIR / f"{HOST_NAME}.json"

DEFAULT_WORKSPACE = r"D:\notiz-workspace"

# Registry keys under HKEY_CURRENT_USER, one per supported browser.
REGISTRY_KEYS = {
    "chrome": rf"Software\Google\Chrome\NativeMessagingHosts\{HOST_NAME}",
    "edge": rf"Software\Microsoft\Edge\NativeMessagingHosts\{HOST_NAME}",
}


def extension_id_from_key(public_key_base64: str) -> str:
    """Compute a Chromium extension ID from its base64 DER public key.

    The ID is the first 16 bytes of SHA-256 in hex, with 0-f mapped to a-p.
    """
    digest = hashlib.sha256(base64.b64decode(public_key_base64)).hexdigest()[:32]
    return "".join(chr(ord("a") + int(char, 16)) for char in digest)


def read_extension_id() -> str:
    manifest = json.loads(EXTENSION_MANIFEST.read_text(encoding="utf-8"))
    key = manifest.get("key")
    if not key:
        raise SystemExit(
            f'No "key" in {EXTENSION_MANIFEST}. Run "npm run generate:key" first.'
        )
    return extension_id_from_key(key)


def current_workspace() -> str:
    """Keep the workspace from a previous install unless a new one is given."""
    if HOST_CONFIG.is_file():
        config = json.loads(HOST_CONFIG.read_text(encoding="utf-8"))
        if config.get("workspace_root"):
            return str(config["workspace_root"])
    return DEFAULT_WORKSPACE


def default_python() -> str:
    """Pick the interpreter the browser will use to run the host.

    When the installer runs inside a virtual environment, use the base
    installation instead: the host needs only the standard library, and a venv
    of another project may be deleted later, which would break the host.
    """
    base = getattr(sys, "_base_executable", "") or sys.executable
    return str(Path(base).resolve())


def launcher_content(python_exe: str) -> str:
    # %~dp0 is the folder of the .cmd file; %* forwards the browser's arguments.
    return f'@echo off\r\n"{python_exe}" "%~dp0{HOST_SCRIPT.name}" %*\r\n'


def host_manifest(extension_id: str) -> dict[str, object]:
    return {
        "name": HOST_NAME,
        "description": HOST_DESCRIPTION,
        "path": str(HOST_LAUNCHER),
        "type": "stdio",
        "allowed_origins": [f"chrome-extension://{extension_id}/"],
    }


def write_registry(manifest_path: Path) -> None:
    import winreg  # Windows only; imported here so the module loads elsewhere.

    for browser, key_path in REGISTRY_KEYS.items():
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, str(manifest_path))
        print(f"  registry [{browser}]: HKCU\\{key_path}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install the notiz native messaging host.")
    parser.add_argument("--workspace", help=f"workspace root (default: {DEFAULT_WORKSPACE})")
    parser.add_argument("--python", help="python.exe used to run the host (default: base Python)")
    parser.add_argument(
        "--dry-run", action="store_true", help="print what would be written, change nothing"
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    if sys.platform != "win32":
        raise SystemExit("Only Windows is supported for now.")

    extension_id = read_extension_id()
    workspace = args.workspace or current_workspace()
    python_exe = args.python or default_python()
    if not Path(python_exe).is_file():
        raise SystemExit(f"Python interpreter not found: {python_exe}")

    files = {
        HOST_CONFIG: json.dumps({"workspace_root": workspace}, indent=2) + "\n",
        HOST_LAUNCHER: launcher_content(python_exe),
        HOST_MANIFEST: json.dumps(host_manifest(extension_id), indent=2) + "\n",
    }

    print(f"Extension ID : {extension_id}")
    print(f"Workspace    : {workspace}")
    print(f"Python       : {python_exe}")

    if args.dry_run:
        for path, content in files.items():
            print(f"\n--- {path} ---\n{content}")
        for browser, key_path in REGISTRY_KEYS.items():
            print(f"registry [{browser}]: HKCU\\{key_path} = {HOST_MANIFEST}")
        print("\nDry run: nothing was written.")
        return 0

    for path, content in files.items():
        # newline="" keeps the CRLF endings of the .cmd file as written.
        path.write_text(content, encoding="utf-8", newline="")
        print(f"  wrote {path}")
    write_registry(HOST_MANIFEST)

    print("\nDone. Reload the extension in chrome://extensions or edge://extensions.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

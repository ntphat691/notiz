"""Remove the notiz native messaging host registration on Windows.

Deletes the registry keys and the generated files written by install.py.
The workspace folder and its content are never touched.

Usage:
    python native-host/uninstall.py
"""

from __future__ import annotations

import sys

from install import HOST_CONFIG, HOST_LAUNCHER, HOST_MANIFEST, REGISTRY_KEYS


def remove_registry() -> None:
    import winreg

    for browser, key_path in REGISTRY_KEYS.items():
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)
            print(f"  removed registry [{browser}]: HKCU\\{key_path}")
        except FileNotFoundError:
            print(f"  registry [{browser}] was not set")


def main() -> int:
    if sys.platform != "win32":
        raise SystemExit("Only Windows is supported for now.")

    remove_registry()
    for path in (HOST_MANIFEST, HOST_LAUNCHER, HOST_CONFIG):
        if path.exists():
            path.unlink()
            print(f"  deleted {path}")

    print("\nDone. The workspace folder was left unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

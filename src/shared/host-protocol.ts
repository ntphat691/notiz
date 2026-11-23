/**
 * Message contract between the extension and the native messaging host.
 *
 * Keep this file in sync with native-host/notiz_host.py.
 * All paths are relative to the workspace root and use forward slashes.
 */

/** Native messaging host name registered in the Windows registry. */
export const HOST_NAME = "com.ntphat691.notiz";

/** Bumped when the request/response shape changes incompatibly. */
export const PROTOCOL_VERSION = 1;

export interface DirEntry {
  name: string;
  kind: "file" | "dir";
  /** Size in bytes; 0 for directories. */
  size: number;
  /** Last modification time in milliseconds since the Unix epoch. */
  mtime: number;
}

/** Parameters and result of every operation the host supports. */
export interface HostOperations {
  ping: {
    params: Record<string, never>;
    result: { host_version: string; protocol_version: number; workspace_root: string };
  };
  read_text: {
    params: { path: string };
    result: { content: string };
  };
  write_text: {
    params: { path: string; content: string };
    result: { bytes: number };
  };
  list_dir: {
    params: { path: string };
    result: { entries: DirEntry[] };
  };
  make_dir: {
    params: { path: string };
    result: Record<string, never>;
  };
}

export type HostOp = keyof HostOperations;
export type HostParams<Op extends HostOp> = HostOperations[Op]["params"];
export type HostResult<Op extends HostOp> = HostOperations[Op]["result"];

export interface HostRequest<Op extends HostOp = HostOp> {
  id: string;
  op: Op;
  params: HostParams<Op>;
}

export interface HostErrorInfo {
  /** Stable machine-readable code, e.g. "path_outside_workspace". */
  code: string;
  message: string;
}

export type HostResponse<Op extends HostOp = HostOp> =
  | { id: string; ok: true; result: HostResult<Op> }
  | { id: string; ok: false; error: HostErrorInfo };

/** Error raised on the extension side when a host call fails. */
export class HostError extends Error {
  constructor(
    readonly code: string,
    message: string,
  ) {
    super(message);
    this.name = "HostError";
  }

  toInfo(): HostErrorInfo {
    return { code: this.code, message: this.message };
  }
}

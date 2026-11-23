/**
 * Messages between extension pages (side panel, options) and the service worker.
 *
 * Pages cannot talk to the native host directly in a robust way, so they ask
 * the service worker, which owns the single native port.
 */
import type { HostErrorInfo, HostOp, HostParams, HostResult } from "./host-protocol";

export const HOST_CALL = "notiz/host-call";

export interface HostCallMessage<Op extends HostOp = HostOp> {
  type: typeof HOST_CALL;
  op: Op;
  params: HostParams<Op>;
}

export type HostCallReply<Op extends HostOp = HostOp> =
  | { ok: true; result: HostResult<Op> }
  | { ok: false; error: HostErrorInfo };

export function isHostCallMessage(value: unknown): value is HostCallMessage {
  return (
    typeof value === "object" &&
    value !== null &&
    (value as { type?: unknown }).type === HOST_CALL &&
    typeof (value as { op?: unknown }).op === "string"
  );
}

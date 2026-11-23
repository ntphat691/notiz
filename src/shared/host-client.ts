/**
 * Host client for extension pages. Forwards calls to the service worker.
 */
import { HostError, type HostOp, type HostParams, type HostResult } from "./host-protocol";
import { HOST_CALL, type HostCallMessage, type HostCallReply } from "./runtime-messages";

/**
 * Call a native host operation through the service worker.
 * @throws HostError when the host or the connection reports a failure.
 */
export async function callHost<Op extends HostOp>(
  op: Op,
  params: HostParams<Op>,
): Promise<HostResult<Op>> {
  const message: HostCallMessage<Op> = { type: HOST_CALL, op, params };
  const reply = (await chrome.runtime.sendMessage(message)) as HostCallReply<Op> | undefined;

  if (!reply) {
    throw new HostError("no_reply", "Service worker did not reply.");
  }
  if (!reply.ok) {
    throw new HostError(reply.error.code, reply.error.message);
  }
  return reply.result;
}

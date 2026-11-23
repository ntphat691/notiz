/**
 * Connection to the native messaging host, owned by the service worker.
 *
 * One port is shared by all requests. Responses are matched to requests by id.
 * The port is closed after a period of inactivity because an open native port
 * keeps the service worker alive.
 */
import {
  HOST_NAME,
  HostError,
  type HostOp,
  type HostParams,
  type HostRequest,
  type HostResponse,
  type HostResult,
} from "../shared/host-protocol";

const REQUEST_TIMEOUT_MS = 15_000;
const IDLE_DISCONNECT_MS = 30_000;

interface PendingRequest {
  resolve: (result: unknown) => void;
  reject: (error: HostError) => void;
  timer: ReturnType<typeof setTimeout>;
}

export class NativeHostClient {
  private port: chrome.runtime.Port | null = null;
  private readonly pending = new Map<string, PendingRequest>();
  private idleTimer: ReturnType<typeof setTimeout> | null = null;

  /** Send one request to the host and wait for its response. */
  request<Op extends HostOp>(op: Op, params: HostParams<Op>): Promise<HostResult<Op>> {
    const id = crypto.randomUUID();
    const message: HostRequest<Op> = { id, op, params };

    return new Promise<HostResult<Op>>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new HostError("timeout", `Host did not answer "${op}" in time.`));
        this.scheduleIdleDisconnect();
      }, REQUEST_TIMEOUT_MS);

      this.pending.set(id, { resolve: resolve as (result: unknown) => void, reject, timer });
      this.cancelIdleDisconnect();

      try {
        this.ensurePort().postMessage(message);
      } catch (error) {
        this.settle(id, { id, ok: false, error: { code: "send_failed", message: String(error) } });
      }
    });
  }

  private ensurePort(): chrome.runtime.Port {
    if (this.port) {
      return this.port;
    }
    const port = chrome.runtime.connectNative(HOST_NAME);
    port.onMessage.addListener((message: HostResponse) => this.settle(message.id, message));
    port.onDisconnect.addListener(() => this.handleDisconnect());
    this.port = port;
    return port;
  }

  private settle(id: string, response: HostResponse): void {
    const entry = this.pending.get(id);
    if (!entry) {
      return; // Late answer after a timeout; nothing is waiting for it.
    }
    this.pending.delete(id);
    clearTimeout(entry.timer);

    if (response.ok) {
      entry.resolve(response.result);
    } else {
      entry.reject(new HostError(response.error.code, response.error.message));
    }
    this.scheduleIdleDisconnect();
  }

  private handleDisconnect(): void {
    // lastError explains why, e.g. "Specified native messaging host not found."
    const reason = chrome.runtime.lastError?.message ?? "Native host disconnected.";
    this.port = null;
    this.cancelIdleDisconnect();

    for (const [id, entry] of this.pending) {
      clearTimeout(entry.timer);
      entry.reject(new HostError("disconnected", reason));
      this.pending.delete(id);
    }
  }

  private scheduleIdleDisconnect(): void {
    if (this.pending.size > 0) {
      return;
    }
    this.cancelIdleDisconnect();
    this.idleTimer = setTimeout(() => {
      this.port?.disconnect();
      this.port = null;
    }, IDLE_DISCONNECT_MS);
  }

  private cancelIdleDisconnect(): void {
    if (this.idleTimer !== null) {
      clearTimeout(this.idleTimer);
      this.idleTimer = null;
    }
  }
}

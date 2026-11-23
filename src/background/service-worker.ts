/**
 * Service worker entry point.
 *
 * Responsibilities for now:
 * - Open the side panel when the toolbar icon is clicked.
 * - Relay host calls from extension pages to the native host.
 */
import { HostError } from "../shared/host-protocol";
import { isHostCallMessage, type HostCallReply } from "../shared/runtime-messages";
import { NativeHostClient } from "./native-host";

const host = new NativeHostClient();

chrome.sidePanel
  .setPanelBehavior({ openPanelOnActionClick: true })
  .catch((error: unknown) => console.error("Failed to set side panel behavior:", error));

chrome.runtime.onMessage.addListener((message: unknown, sender, sendResponse) => {
  // Only pages of this extension may use the host.
  if (sender.id !== chrome.runtime.id || !isHostCallMessage(message)) {
    return false;
  }

  host
    .request(message.op, message.params)
    .then((result) => sendResponse({ ok: true, result } satisfies HostCallReply))
    .catch((error: unknown) => {
      const info =
        error instanceof HostError
          ? error.toInfo()
          : { code: "unexpected", message: String(error) };
      sendResponse({ ok: false, error: info } satisfies HostCallReply);
    });

  // Keep the message channel open for the asynchronous reply.
  return true;
});

/**
 * Side panel entry point.
 *
 * Current scope: verify that the native host is reachable and that the
 * workspace can be written and read. Real features come later.
 */
import { callHost } from "../shared/host-client";
import { HostError } from "../shared/host-protocol";
import { applyI18n, t } from "../shared/i18n";

/** Scratch file used by the connection test, inside the internal folder. */
const TEST_FILE = ".notiz/connection-test.txt";

type HostState = "checking" | "connected" | "failed";

function byId<T extends HTMLElement>(id: string): T {
  const element = document.getElementById(id);
  if (!element) {
    throw new Error(`Missing element #${id}`);
  }
  return element as T;
}

const ui = {
  status: byId<HTMLParagraphElement>("host-status"),
  statusText: byId<HTMLSpanElement>("host-status-text"),
  details: byId<HTMLDListElement>("host-details"),
  version: byId<HTMLElement>("host-version"),
  workspace: byId<HTMLElement>("workspace-root"),
  error: byId<HTMLParagraphElement>("host-error"),
  help: byId<HTMLParagraphElement>("host-help"),
  retryButton: byId<HTMLButtonElement>("retry-button"),
  testButton: byId<HTMLButtonElement>("test-button"),
  testResult: byId<HTMLParagraphElement>("test-result"),
};

function errorText(error: unknown): string {
  return error instanceof HostError ? `${error.code}: ${error.message}` : String(error);
}

function showState(state: HostState, error?: unknown): void {
  ui.status.dataset.state = state;
  const textKey = {
    checking: "hostStatusChecking",
    connected: "hostStatusConnected",
    failed: "hostStatusFailed",
  }[state];
  ui.statusText.textContent = t(textKey);

  ui.details.hidden = state !== "connected";
  ui.testButton.disabled = state !== "connected";
  ui.error.hidden = state !== "failed";
  ui.help.hidden = state !== "failed";
  ui.error.textContent = state === "failed" ? errorText(error) : "";
}

async function checkHost(): Promise<void> {
  showState("checking");
  ui.testResult.textContent = "";
  try {
    const info = await callHost("ping", {});
    ui.version.textContent = `${info.host_version} (protocol ${info.protocol_version})`;
    ui.workspace.textContent = info.workspace_root;
    showState("connected");
  } catch (error) {
    showState("failed", error);
  }
}

async function runWriteReadTest(): Promise<void> {
  ui.testButton.disabled = true;
  ui.testResult.textContent = "";
  ui.testResult.dataset.state = "";
  try {
    const content = `notiz connection test ${new Date().toISOString()}\n`;
    await callHost("write_text", { path: TEST_FILE, content });
    const read = await callHost("read_text", { path: TEST_FILE });
    if (read.content !== content) {
      throw new Error("Content read back differs from content written.");
    }
    ui.testResult.textContent = t("testPassed");
    ui.testResult.dataset.state = "ok";
  } catch (error) {
    ui.testResult.textContent = t("testFailed", errorText(error));
    ui.testResult.dataset.state = "error";
  } finally {
    ui.testButton.disabled = false;
  }
}

applyI18n();
ui.retryButton.addEventListener("click", () => void checkHost());
ui.testButton.addEventListener("click", () => void runWriteReadTest());
void checkHost();

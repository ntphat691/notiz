#!/usr/bin/env node
/**
 * Generate a stable extension ID for unpacked installs.
 *
 * Chrome derives the ID of an unpacked extension from its folder path unless
 * manifest.json contains a "key" (base64 DER public key). A fixed ID is needed
 * because the native messaging host manifest must list it in "allowed_origins".
 *
 * Only the public key is kept. The private key is discarded because it is only
 * needed to sign .crx packages, which this project does not produce.
 *
 * Usage:
 *   node scripts/generate-extension-key.mjs          # print ID of current key
 *   node scripts/generate-extension-key.mjs --new    # create a new key (changes the ID!)
 */
import { createHash, generateKeyPairSync } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MANIFEST_PATH = resolve(dirname(fileURLToPath(import.meta.url)), "../public/manifest.json");

/**
 * Compute the extension ID from a base64 DER public key.
 * The ID is the first 16 bytes of SHA-256, hex-encoded, with digits 0-f mapped to a-p.
 * @param {string} publicKeyBase64
 * @returns {string}
 */
function extensionIdFromKey(publicKeyBase64) {
  const digest = createHash("sha256").update(Buffer.from(publicKeyBase64, "base64")).digest("hex");
  return [...digest.slice(0, 32)]
    .map((hex) => String.fromCharCode("a".charCodeAt(0) + parseInt(hex, 16)))
    .join("");
}

function createPublicKey() {
  const { publicKey } = generateKeyPairSync("rsa", { modulusLength: 2048 });
  return publicKey.export({ type: "spki", format: "der" }).toString("base64");
}

function main() {
  const manifest = JSON.parse(readFileSync(MANIFEST_PATH, "utf8"));

  if (process.argv.includes("--new") || !manifest.key) {
    manifest.key = createPublicKey();
    writeFileSync(MANIFEST_PATH, JSON.stringify(manifest, null, 2) + "\n", "utf8");
    console.error(`Wrote new key to ${MANIFEST_PATH}`);
  }

  console.log(extensionIdFromKey(manifest.key));
}

main();

/**
 * Thin wrapper around chrome.i18n. All user-facing text comes from public/_locales.
 */

/** Return the localized message for `key`, or the key itself if it is missing. */
export function t(key: string, substitutions?: string | string[]): string {
  return chrome.i18n.getMessage(key, substitutions) || key;
}

/**
 * Fill every element that has a `data-i18n` attribute with its localized text.
 * Also sets the document language so screen readers pick the right voice.
 */
export function applyI18n(root: ParentNode = document): void {
  document.documentElement.lang = chrome.i18n.getUILanguage();
  for (const element of root.querySelectorAll<HTMLElement>("[data-i18n]")) {
    const key = element.dataset.i18n;
    if (key) {
      element.textContent = t(key);
    }
  }
}

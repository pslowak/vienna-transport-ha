import type { HomeAssistant } from "./ha.ts";
import en from "./translations/en.json";
import de from "./translations/de.json";

type TranslationVal = string | { [key: string]: TranslationVal };

/** Dotted paths to the texts of a translation bundle. */
type Paths<T> = {
    [K in keyof T & string]: T[K] extends string ? K : `${K}.${Paths<T[K]>}`;
}[keyof T & string];

/** A key of a text in the English bundle, e.g. "card.time.now". */
export type TranslationKey = Paths<typeof en>;

const LOCALE_REGISTRY: Record<string, TranslationVal> = {
    en,
    de,
};

const DEFAULT_LANG = "en";

function resolveRegistryKey(lang: string): string {
    const subtags = lang.toLowerCase().split("-");
    const candidates = subtags.map((_, i) =>
        subtags.slice(0, subtags.length - i).join("-"),
    );
    return (
        candidates.find((candidate) => candidate in LOCALE_REGISTRY) ??
        DEFAULT_LANG
    );
}

function lookup(lang: string, key: string): string | undefined {
    const value = key
        .split(".")
        .reduce<TranslationVal | undefined>(
            (node, segment) =>
                (node as Record<string, TranslationVal>)?.[segment],
            LOCALE_REGISTRY[lang],
        );
    return typeof value === "string" ? value : undefined;
}

export function t(
    key: TranslationKey,
    lang: string = DEFAULT_LANG,
    replacements?: Record<string, string | number>,
): string {
    const registryKey = resolveRegistryKey(lang);
    // A key missing in the user's language falls back to English.
    const value = lookup(registryKey, key) ?? lookup(DEFAULT_LANG, key);

    if (value === undefined) {
        console.warn(`[i18n] Missing key "${key}" in locale "${registryKey}"`);
        return key;
    }

    if (!replacements) {
        return value;
    }

    return value.replace(/\{(\w+)}/g, (match, name) =>
        replacements[name] !== undefined ? String(replacements[name]) : match,
    );
}

export function getHassLanguage(hass?: HomeAssistant): string {
    return hass?.locale?.language ?? hass?.language ?? DEFAULT_LANG;
}

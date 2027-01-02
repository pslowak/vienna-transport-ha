import type { TRANSPORT_CARD_TYPE } from "./constants.ts";
import type { LovelaceCardConfig } from "./ha.ts";
import type { TranslationKey } from "./i18n.ts";

export const DEFAULT_SHOW_TRAFFIC_INFOS = true;

// YAML writes an option without a value as null, so null means the option is not set.
export interface TransportCardConfig extends LovelaceCardConfig {
    type: typeof TRANSPORT_CARD_TYPE;
    entity: string;
    lines?: Array<string> | null;
    max_departures?: number | null;
    show_traffic_infos?: boolean | null;
}

/** Card config with each option resolved to the value the card uses. */
export interface ResolvedTransportCardConfig {
    entity: string;
    /** Lines to show, empty to show all lines. */
    lines: string[];
    /** Maximum departures per line, undefined to show all departures. */
    max_departures?: number;
    show_traffic_infos: boolean;
}

/** Translation key of the error per invalid option. */
export type ConfigErrors = Partial<
    Record<keyof ResolvedTransportCardConfig, TranslationKey>
>;

/** Checks each option of a config, empty if the config is valid. */
export function validateConfig(config: TransportCardConfig): ConfigErrors {
    const errors: ConfigErrors = {};
    if (!config.entity) {
        errors.entity = "card.config.entity_required";
    }
    if (
        !isUnset(config.max_departures) &&
        !isPositiveInteger(config.max_departures)
    ) {
        errors.max_departures = "card.config.max_departures_invalid";
    }
    if (!isUnset(config.lines) && !isStringArray(config.lines)) {
        errors.lines = "card.config.lines_invalid";
    }
    if (
        !isUnset(config.show_traffic_infos) &&
        typeof config.show_traffic_infos !== "boolean"
    ) {
        errors.show_traffic_infos = "card.config.show_traffic_infos_invalid";
    }
    return errors;
}

function isUnset(value: unknown): value is null | undefined {
    return value === null || value === undefined;
}

function isPositiveInteger(value: unknown): boolean {
    return Number.isInteger(value) && (value as number) >= 1;
}

function isStringArray(value: unknown): boolean {
    return (
        Array.isArray(value) && value.every((item) => typeof item === "string")
    );
}

/** Resolves the options a config leaves out to their defaults. */
export function resolveConfig(
    config: TransportCardConfig,
): ResolvedTransportCardConfig {
    return {
        entity: config.entity,
        lines: Array.isArray(config.lines) ? config.lines : [],
        max_departures: config.max_departures ?? undefined,
        show_traffic_infos:
            config.show_traffic_infos ?? DEFAULT_SHOW_TRAFFIC_INFOS,
    };
}

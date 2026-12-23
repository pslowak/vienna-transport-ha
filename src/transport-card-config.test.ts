import { describe, expect, it } from "vitest";
import {
    resolveConfig,
    type TransportCardConfig,
    validateConfig,
} from "./transport-card-config.ts";

const minimal: TransportCardConfig = {
    type: "custom:transport-card",
    entity: "sensor.mock_station",
};

const defaults = {
    entity: "sensor.mock_station",
    lines: [],
    max_departures: undefined,
    show_traffic_infos: true,
};

describe("resolveConfig", () => {
    it("resolves missing options to their defaults", () => {
        expect(resolveConfig(minimal)).toEqual(defaults);
    });

    it("resolves options without a value to their defaults", () => {
        const config: TransportCardConfig = {
            ...minimal,
            lines: null,
            max_departures: null,
            show_traffic_infos: null,
        };
        expect(resolveConfig(config)).toEqual(defaults);
    });

    it("keeps options that are set", () => {
        const config: TransportCardConfig = {
            ...minimal,
            lines: ["U4", "13A"],
            max_departures: 3,
            show_traffic_infos: false,
        };
        expect(resolveConfig(config)).toEqual({
            entity: "sensor.mock_station",
            lines: ["U4", "13A"],
            max_departures: 3,
            show_traffic_infos: false,
        });
    });

    it("shows all lines when lines is not a list", () => {
        const config = {
            ...minimal,
            lines: "U4",
        } as unknown as TransportCardConfig;
        expect(resolveConfig(config).lines).toEqual([]);
    });
});

describe("validateConfig", () => {
    it("accepts a minimal config", () => {
        expect(validateConfig(minimal)).toEqual({});
    });

    it.each([[undefined], [null], [""]])("rejects entity %j", (value) => {
        const config = {
            ...minimal,
            entity: value,
        } as unknown as TransportCardConfig;
        expect(validateConfig(config)).toEqual({
            entity: "card.config.entity_required",
        });
    });

    it.each([null, 1, 15])("accepts max_departures %j", (value) => {
        expect(validateConfig({ ...minimal, max_departures: value })).toEqual(
            {},
        );
    });

    it.each([0, -1, 2.5, "3"])("rejects max_departures %j", (value) => {
        const config = {
            ...minimal,
            max_departures: value,
        } as unknown as TransportCardConfig;
        expect(validateConfig(config)).toEqual({
            max_departures: "card.config.max_departures_invalid",
        });
    });

    it.each([[null], [[]], [["U4", "13A"]]])("accepts lines %j", (value) => {
        expect(validateConfig({ ...minimal, lines: value })).toEqual({});
    });

    it.each([[[71]], [["U4", 13]], ["U4"]])("rejects lines %j", (value) => {
        const config = {
            ...minimal,
            lines: value,
        } as unknown as TransportCardConfig;
        expect(validateConfig(config)).toEqual({
            lines: "card.config.lines_invalid",
        });
    });

    it.each([[null], [true], [false]])(
        "accepts show_traffic_infos %j",
        (value) => {
            expect(
                validateConfig({ ...minimal, show_traffic_infos: value }),
            ).toEqual({});
        },
    );

    it.each([["false"], ["yes"], [0]])(
        "rejects show_traffic_infos %j",
        (value) => {
            const config = {
                ...minimal,
                show_traffic_infos: value,
            } as unknown as TransportCardConfig;
            expect(validateConfig(config)).toEqual({
                show_traffic_infos: "card.config.show_traffic_infos_invalid",
            });
        },
    );
});

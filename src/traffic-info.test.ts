import { nothing } from "lit";
import { describe, expect, it } from "vitest";
import type { Line, Stop, TrafficInfo } from "./api.ts";
import {
    collectTrafficInfos,
    groupTrafficInfos,
    renderTrafficInfoChips,
    renderTrafficInfoPanel,
} from "./traffic-info.ts";

const stopInfo: TrafficInfo = {
    category: "elevator",
    description: "Stop elevator out of service",
};
const lineInfo: TrafficInfo = {
    category: "elevator",
    description: "Line elevator out of service",
};

const line: Line = { name: "U4", departures: [], traffic_infos: [lineInfo] };
const stop = {
    props: {},
    lines: [line],
    traffic_infos: [stopInfo],
} as unknown as Stop;

describe("collectTrafficInfos", () => {
    it("collects infos of the stop and the shown lines", () => {
        expect(collectTrafficInfos(stop, [line], true)).toEqual([
            stopInfo,
            lineInfo,
        ]);
    });

    it("leaves out infos of lines that are not shown", () => {
        expect(collectTrafficInfos(stop, [], true)).toEqual([stopInfo]);
    });

    it("collects nothing when disabled", () => {
        expect(collectTrafficInfos(stop, [line], false)).toEqual([]);
    });
});

describe("groupTrafficInfos", () => {
    it("groups infos by category", () => {
        expect(groupTrafficInfos([stopInfo, lineInfo])).toEqual(
            new Map([["elevator", [stopInfo, lineInfo]]]),
        );
    });

    it("groups nothing without infos", () => {
        expect(groupTrafficInfos([]).size).toBe(0);
    });
});

describe("renderTrafficInfoChips", () => {
    it("renders chips for infos", () => {
        const groups = groupTrafficInfos([stopInfo]);
        expect(
            renderTrafficInfoChips(groups, undefined, () => {}, "en"),
        ).not.toBe(nothing);
    });

    it("renders nothing without infos", () => {
        expect(
            renderTrafficInfoChips(new Map(), undefined, () => {}, "en"),
        ).toBe(nothing);
    });
});

describe("renderTrafficInfoPanel", () => {
    it("renders the infos", () => {
        expect(renderTrafficInfoPanel([stopInfo])).not.toBe(nothing);
    });

    it("renders nothing without infos", () => {
        expect(renderTrafficInfoPanel([])).toBe(nothing);
    });
});

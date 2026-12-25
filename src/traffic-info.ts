import { type CSSResult, html, nothing, unsafeCSS } from "lit";
import { t } from "./i18n.ts";
import type { Line, Stop, TrafficInfo, TrafficInfoCategory } from "./api.ts";
import infoStyles from "./traffic-info.css?inline";

export const trafficInfoStyles: CSSResult = unsafeCSS(infoStyles);

const TRAFFIC_INFO_ICONS = {
    elevator: "mdi:elevator-passenger",
} satisfies Record<TrafficInfoCategory, string>;

const DEFAULT_TRAFFIC_INFO_ICON = "mdi:alert";

function trafficInfoIcon(category: TrafficInfoCategory): string {
    const icons: Record<string, string | undefined> = TRAFFIC_INFO_ICONS;
    return icons[category] ?? DEFAULT_TRAFFIC_INFO_ICON;
}

export function collectTrafficInfos(
    stop: Stop,
    lines: Line[],
    enabled: boolean,
): TrafficInfo[] {
    if (!enabled) {
        return [];
    }
    return [...stop.traffic_infos, ...lines.flatMap((l) => l.traffic_infos)];
}

export function groupTrafficInfos(
    infos: TrafficInfo[],
): Map<TrafficInfoCategory, TrafficInfo[]> {
    return infos.reduce(
        (groups, info) =>
            groups.set(info.category, [
                ...(groups.get(info.category) ?? []),
                info,
            ]),
        new Map<TrafficInfoCategory, TrafficInfo[]>(),
    );
}

export function renderTrafficInfoChips(
    groups: Map<TrafficInfoCategory, TrafficInfo[]>,
    open: TrafficInfoCategory | undefined,
    onToggle: (category: TrafficInfoCategory) => void,
    lang: string,
) {
    if (groups.size === 0) {
        return nothing;
    }
    return html`
        <div class="traffic-info-chips">
            ${[...groups].map(
                ([category, infos]) => html`
                    <button
                        class="traffic-info-chip"
                        aria-expanded="${category === open}"
                        @click=${() => onToggle(category)}
                    >
                        <ha-icon
                            icon="${trafficInfoIcon(category)}"
                            aria-hidden="true"
                        ></ha-icon>
                        ${t(`card.traffic_info.category.${category}`, lang)}
                        ${
                            infos.length > 1
                                ? html`<span class="traffic-info-count"
                                      >${infos.length}</span
                                  >`
                                : nothing
                        }
                        <ha-icon
                            class="traffic-info-chevron"
                            icon="mdi:chevron-down"
                            aria-hidden="true"
                        ></ha-icon>
                    </button>
                `,
            )}
        </div>
    `;
}

export function renderTrafficInfoPanel(infos: TrafficInfo[]) {
    if (infos.length === 0) {
        return nothing;
    }
    return html`
        <div class="traffic-info-panel">
            ${infos.map(
                (info) => html`
                    <div class="traffic-info">${info.description}</div>
                `,
            )}
        </div>
    `;
}

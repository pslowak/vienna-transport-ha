import { html, LitElement, nothing, unsafeCSS, type PropertyValues } from "lit";
import { customElement, property, state } from "lit/decorators.js";
import { type Line, type Stop, type TrafficInfoCategory } from "./api.ts";
import {
    INTEGRATION_DOMAIN,
    TRANSPORT_CARD_EDITOR_NAME,
    TRANSPORT_CARD_NAME,
    TRANSPORT_CARD_TYPE,
} from "./constants.ts";
import type { HomeAssistant, LovelaceCard } from "./ha.ts";
import {
    DEFAULT_SHOW_TRAFFIC_INFOS,
    resolveConfig,
    type ResolvedTransportCardConfig,
    type TransportCardConfig,
    validateConfig,
} from "./transport-card-config.ts";
import "./registration.ts";
import "./transport-card-editor.ts";
import { getHassLanguage, t } from "./i18n.ts";
import {
    collectTrafficInfos,
    groupTrafficInfos,
    renderTrafficInfoChips,
    renderTrafficInfoPanel,
    trafficInfoStyles,
} from "./traffic-info.ts";
import { departureRowStyles, renderDepartureRow } from "./departure-row.ts";
import { selectLines, visibleDepartures } from "./departures.ts";
import cardStyles from "./transport-card.css?inline";

@customElement(TRANSPORT_CARD_NAME)
export class TransportCard extends LitElement implements LovelaceCard {
    @property({ attribute: false }) hass?: HomeAssistant;

    @state() private _lang: string = "en";

    @state() private config?: ResolvedTransportCardConfig;

    @state() private _now: Date = new Date();

    @state() private _openTrafficInfo?: TrafficInfoCategory;

    private _timer?: ReturnType<typeof setInterval>;

    static getConfigElement(): HTMLElement {
        return document.createElement(TRANSPORT_CARD_EDITOR_NAME);
    }

    static getStubConfig(
        hass: HomeAssistant,
        entities: string[],
        entitiesFallback: string[],
    ): TransportCardConfig {
        const entity = [...entities, ...entitiesFallback].find(
            (id) => hass.entities[id]?.platform === INTEGRATION_DOMAIN,
        );
        return {
            type: TRANSPORT_CARD_TYPE,
            entity: entity ?? "",
            max_departures: 3,
            show_traffic_infos: DEFAULT_SHOW_TRAFFIC_INFOS,
        };
    }

    connectedCallback(): void {
        super.connectedCallback();
        this._now = new Date();
        this._timer = setInterval(() => {
            this._now = new Date();
        }, 20_000);
    }

    disconnectedCallback(): void {
        super.disconnectedCallback();
        clearInterval(this._timer);
        this._timer = undefined;
    }

    willUpdate(changedProps: PropertyValues): void {
        if (changedProps.has("hass")) {
            this._lang = getHassLanguage(this.hass);
        }
    }

    static styles = [
        unsafeCSS(cardStyles),
        trafficInfoStyles,
        departureRowStyles,
    ];

    setConfig(config: TransportCardConfig): void {
        const [error] = Object.values(validateConfig(config));
        if (error) {
            throw new Error(t(error, this._lang));
        }
        this.config = resolveConfig(config);
    }

    getCardSize(): number {
        return 3;
    }

    render() {
        if (!this.config || !this.hass) {
            return nothing;
        }

        const entity = this.hass.states[this.config.entity];
        if (!entity) {
            return html`
                <ha-card
                    >${t("card.errors.entity_not_found", this._lang, {
                        entity: this.config.entity,
                    })}</ha-card
                >
            `;
        }

        const stop = entity.attributes as unknown as Stop;
        const config = this.config;
        const lines: Line[] = selectLines(stop, config.lines);
        const trafficInfos = groupTrafficInfos(
            collectTrafficInfos(stop, lines, config.show_traffic_infos),
        );
        const openTrafficInfos = this._openTrafficInfo
            ? (trafficInfos.get(this._openTrafficInfo) ?? [])
            : [];

        return html`
            <ha-card>
                <div class="stop">
                    <div class="stop-header">
                        <span>${stop.props.name}</span>
                        ${renderTrafficInfoChips(
                            trafficInfos,
                            this._openTrafficInfo,
                            this.toggleTrafficInfo,
                            this._lang,
                        )}
                    </div>
                    ${renderTrafficInfoPanel(openTrafficInfos)}
                    ${
                        lines.length === 0
                            ? t("card.state.no_departures", this._lang)
                            : lines.map((line: Line) =>
                                  this.renderLine(line, config, this._now),
                              )
                    }
                </div>
            </ha-card>
        `;
    }

    private toggleTrafficInfo = (category: TrafficInfoCategory) => {
        this._openTrafficInfo =
            this._openTrafficInfo === category ? undefined : category;
    };

    private renderLine(
        line: Line,
        config: ResolvedTransportCardConfig,
        now: Date,
    ) {
        const departures = visibleDepartures(line, config.max_departures, now);

        return html`
            <div class="line">
                ${departures.map((dep) =>
                    renderDepartureRow(dep, line, this._lang, now),
                )}
            </div>
        `;
    }
}

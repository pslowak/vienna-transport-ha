import { html, LitElement, nothing, unsafeCSS, type PropertyValues } from "lit";
import { customElement, property, state } from "lit/decorators.js";
import { type Line, type Stop } from "./api.ts";
import {
    INTEGRATION_DOMAIN,
    TRANSPORT_CARD_EDITOR_NAME,
    TRANSPORT_CARD_NAME,
} from "./constants.ts";
import type { HomeAssistant, LovelaceCard } from "./ha.ts";
import {
    resolveConfig,
    type ResolvedTransportCardConfig,
    type TransportCardConfig,
    validateConfig,
} from "./transport-card-config.ts";
import "./registration.ts";
import "./transport-card-editor.ts";
import { getHassLanguage, t } from "./i18n.ts";
import { renderTrafficInfos, trafficInfoStyles } from "./traffic-info.ts";
import { departureRowStyles, renderDepartureRow } from "./departure-row.ts";
import { selectLines, visibleDepartures } from "./departures.ts";
import cardStyles from "./transport-card.css?inline";

@customElement(TRANSPORT_CARD_NAME)
export class TransportCard extends LitElement implements LovelaceCard {
    @property({ attribute: false }) hass?: HomeAssistant;

    @state() private _lang: string = "en";

    @state() private config?: ResolvedTransportCardConfig;

    @state() private _now: Date = new Date();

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
            type: "custom:transport-card",
            entity: entity ?? "",
            max_departures: 3,
            show_traffic_infos: true,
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

        if (lines.length === 0) {
            return html`
                <ha-card>
                    ${renderTrafficInfos(stop.traffic_infos, this._lang, config.show_traffic_infos)}
                    ${t("card.state.no_departures", this._lang)}
                </ha-card>
            `;
        }

        return html`
            <ha-card>
                ${renderTrafficInfos(stop.traffic_infos, this._lang, config.show_traffic_infos)}
                <div class="stop">
                    <span>${stop.props.name}</span>
                    ${lines.map((line: Line) =>
                        this.renderLine(line, config, this._now),
                    )}
                </div>
            </ha-card>
        `;
    }

    private renderLine(
        line: Line,
        config: ResolvedTransportCardConfig,
        now: Date,
    ) {
        const departures = visibleDepartures(line, config.max_departures, now);

        return html`
            <div class="line">
                ${renderTrafficInfos(
                    line.traffic_infos,
                    this._lang,
                    config.show_traffic_infos,
                )}
                ${departures.map((dep) =>
                    renderDepartureRow(dep, line, this._lang, now),
                )}
            </div>
        `;
    }
}

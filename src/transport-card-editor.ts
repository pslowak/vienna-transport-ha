import { html, LitElement, nothing, type PropertyValues, unsafeCSS } from "lit";
import { customElement, property, state } from "lit/decorators.js";
import { TRANSPORT_CARD_EDITOR_NAME } from "./constants.ts";
import type { HomeAssistant, LovelaceCardEditor } from "./ha.ts";
import {
    type ConfigErrors,
    resolveConfig,
    type TransportCardConfig,
    validateConfig,
} from "./transport-card-config.ts";
import { getHassLanguage, t } from "./i18n.ts";
import type en from "./translations/en.json";
import editorStyles from "./transport-card-editor.css?inline";

interface EditorSchema {
    name: keyof typeof en.editor.fields;
}

@customElement(TRANSPORT_CARD_EDITOR_NAME)
export class TransportCardEditor
    extends LitElement
    implements LovelaceCardEditor
{
    @property({ attribute: false }) hass?: HomeAssistant;

    @state() private _lang: string = "en";
    @state() private _config?: TransportCardConfig;
    @state() private _errors: ConfigErrors = {};

    willUpdate(changedProps: PropertyValues): void {
        if (changedProps.has("hass")) {
            this._lang = getHassLanguage(this.hass);
        }
    }

    static styles = unsafeCSS(editorStyles);

    setConfig(config: TransportCardConfig): void {
        this._config = {
            ...config,
            show_traffic_infos: resolveConfig(config).show_traffic_infos,
        };
        this._errors = validateConfig(config);
    }

    render() {
        if (!this.hass) {
            return nothing;
        }

        return html`
            <ha-form
                .hass=${this.hass}
                .data=${this._config}
                .error=${this.translatedErrors}
                .schema=${this.schema}
                .computeLabel=${this.computeLabel}
                .computeHelper=${this.computeHelper}
                @value-changed=${this.onValueChanged}
            ></ha-form>
        `;
    }

    private get schema() {
        return [
            {
                name: "entity",
                selector: {
                    entity: { domain: "sensor" },
                },
            },
            {
                name: "max_departures",
                selector: {
                    number: { min: 1, max: 15, mode: "box" },
                },
            },
            {
                name: "show_traffic_infos",
                selector: {
                    boolean: {},
                },
            },
            {
                name: "lines",
                selector: {
                    text: { multiple: true },
                },
            },
        ];
    }

    private get translatedErrors(): Record<string, string> {
        return Object.fromEntries(
            Object.entries(this._errors).map(([field, key]) => [
                field,
                t(key, this._lang),
            ]),
        );
    }

    private computeLabel = (schema: EditorSchema) =>
        t(`editor.fields.${schema.name}.label`, this._lang);

    private computeHelper = (schema: EditorSchema) =>
        t(`editor.fields.${schema.name}.helper`, this._lang);

    private onValueChanged(ev: CustomEvent) {
        const value = ev.detail.value as Partial<TransportCardConfig>;

        // The form keeps empty lines, e.g. the one "add line" just added,
        // so their text fields stay visible. Only the sent config drops them.
        const formConfig: TransportCardConfig = {
            type: "custom:transport-card",
            entity: "",
            ...this._config,
            ...value,
        };
        const newConfig: TransportCardConfig = {
            ...formConfig,
            lines: withoutEmptyLines(formConfig.lines ?? []),
        };

        // Show the error on the field and only send valid configs.
        // A missing entity does not block sending yet.
        this._config = formConfig;
        this._errors = validateConfig(newConfig);
        const blocking = Object.keys(this._errors).some(
            (field) => field !== "entity",
        );
        if (blocking) {
            return;
        }

        this.dispatchEvent(
            new CustomEvent("config-changed", {
                detail: { config: newConfig },
                bubbles: true,
                composed: true,
            }),
        );
    }
}

function withoutEmptyLines(lines: unknown): TransportCardConfig["lines"] {
    if (!Array.isArray(lines)) {
        return lines as TransportCardConfig["lines"];
    }
    return lines.filter(
        (line) => typeof line !== "string" || line.trim().length > 0,
    );
}

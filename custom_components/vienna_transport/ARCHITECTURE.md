# Architecture

This document describes how the backend of the Vienna Transport integration is
structured and what each component is responsible for.

## Overview

The integration adds real-time departures for Vienna's public transport to Home
Assistant. Users create one or more config entries through the Config Flow,
each with a set of stop IDs, and get one Sensor per stop ID.

Architecture is split into four layers plus an external service, as shown in
the diagram below:

* **HA Platform** — Config Flow, Integration Setup and Sensor interface with
  Home Assistant. Manages config entry lifecycle and entity creation.
* **Orchestration** — Hub, Stop Registry, Data Coordinator and Cache coordinate
  polling and state. The Hub is the integration singleton: `async_setup` builds
  it once, and every entry registers and unregisters its stops with it.
  The Registry tracks the union of stop IDs per entry.
* **Infrastructure** — Departure Service, Client, Validator and Parser handle
  I/O. The Departure Service runs the other three in order and is shared by the
  Data Coordinator and the Config Flow. The Client talks to the external Wiener
  Linien API, the Validator checks the raw response and returns it as schema
  models, the Parser maps those to the domain model.
* **Domain** — Data model. 

## Components

```mermaid
flowchart LR
    subgraph Platform ["HA Platform"]
        CF2["Config Flow"]
        S2["Sensor"]
    end

    subgraph Orchestration ["Orchestration"]
        H2["Hub"]
        C2["Data Coordinator"]
        R2["Stop Registry"]
        K2["Cache"]
    end

    subgraph Infrastructure ["Infrastructure"]
        DS2["Departure Service"]
        CL2["Client"]
        V2["Validator"]
        P2["Parser"]
    end

    subgraph Domain ["Domain"]
        M2["Model"]
    end

    API2{{"Wiener Linien API"}}

    CF2 --> H2
    CF2 --> DS2
    H2 --> C2
    H2 --> R2
    R2 --> C2
    C2 --> DS2
    DS2 --> CL2
    CL2 <--> API2
    CL2 --> V2
    V2 --> P2
    P2 --> M2
    M2 --> C2
    C2 --> S2
    C2 --> K2
    K2 -.-> C2
```

| Layer          | Name                         | File                   | Responsibility                                                                                                                              |
|----------------|------------------------------|------------------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| HA Platform    | `ViennaTransportConfigFlow`  | `config_flow.py`       | Setup wizard: validates stop IDs, rejects duplicates across entries, probes API connectivity.                                               |
| HA Platform    | `async_setup_entry`          | `__init__.py`          | Lifecycle glue: `async_setup` builds Hub and registers frontend once, entries delegate register/unregister to Hub.                          |
| HA Platform    | `ViennaTransportSensor`      | `sensor.py`            | One entity per stop ID. Reads `Model` from coordinator's `TransportData`.                                                                   |
| HA Platform    | `async_register_card`        | `frontend.py`          | Serves Lovelace card and registers it as a module resource.                                                                                 |
| Orchestration  | `ViennaTransportHub`         | `hub.py`               | Integration singleton. Holds Registry and Coordinator, registers entry stops and refreshes, not ready if the refresh fails.                 |
| Orchestration  | `StopRegistry`               | `registry.py`          | Tracks which stop IDs belong to which config entry. Exposes the union of all stops.                                                         |
| Orchestration  | `ViennaTransportCoordinator` | `coordinator.py`       | Polls the registered stops every 60s and dispatches `TransportData` to sensors. Falls back to Cache on client, validation or parser errors. |
| Orchestration  | `ExpiringCache`              | `cache.py`             | TTL cache of last good `Stop` per stop ID for resilience during API outages.                                                                |
| Infrastructure | `DepartureService`           | `service.py`           | Runs Client, Validator and Parser for a list of stops. Shared by the Data Coordinator and the Config Flow.                                   |
| Infrastructure | `ViennaTransportClient`      | `client.py`            | Fetches raw departure data from the Wiener Linien API for all registered stops.                                                             |
| Infrastructure | `Response`                   | `schema.py`            | Pydantic models of the API response format, shared by the validator and parser.                                                             |
| Infrastructure | `ViennaTransportValidator`   | `validator.py`         | Checks the structure of raw API responses with pydantic, before they are parsed.                                                            |
| Infrastructure | `ViennaTransportParser`      | `parser.py`            | Maps the validated schema models to the domain `Model`.                                                                                     |
| Infrastructure | `StopListLoader`             | `setup_flow/loader.py` | Loads the stop list for the Config Flow.                                                                                                    |
| External       | `Wiener Linien API`          | —                      | External HTTPS service. Contract in [`docs/wl-api.md`](../../docs/wl-api.md).                                                               |
| Domain         | `Model`                      | `model.py`             | Domain Model.                                                                                                                               |
| Domain         | `StopListEntry`              | `setup_flow/model.py`  | Stop, line and direction selectable during setup.                                                                                           |
| Domain         | `StopListQuery`              | `setup_flow/query.py`  | Lines, directions and stops of the stop list for picking a stop.                                                                            |

"""Coordinator for Vienna Transport data updates."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from custom_components.vienna_transport.cache import ExpiringCache
from custom_components.vienna_transport.client import ViennaTransportClient
from custom_components.vienna_transport.exceptions import (
    ClientError,
    ParserError,
    ValidationError,
)
from custom_components.vienna_transport.model import Stop, TransportData
from custom_components.vienna_transport.parser import ViennaTransportParser
from custom_components.vienna_transport.registry import StopRegistry
from custom_components.vienna_transport.validator import ViennaTransportValidator

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class PlatformData:
    """Per-config-entry data handed to the sensor platform."""

    coordinator: ViennaTransportCoordinator
    stop_ids: list[str]


class ViennaTransportCoordinator(DataUpdateCoordinator[TransportData]):
    """Coordinator for fetching and caching transport data.

    Fetches data via API client, validates and parses it, and caches results.
    Falls back to cached data on client, validation or parser errors.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        client: ViennaTransportClient,
        validator: ViennaTransportValidator,
        parser: ViennaTransportParser,
        cache: ExpiringCache,
        registry: StopRegistry,
    ) -> None:
        """Initialize coordinator.

        Args:
            hass: Home Assistant instance.
            client: API client for fetching data.
            validator: Validator for API responses.
            parser: Parser for API responses.
            cache: Cache for transport data.
            registry: Registry of stop IDs.

        """
        # Shared by all config entries, so it must not be bound to the entry
        # that happens to be set up when it is created.
        super().__init__(
            hass,
            _LOGGER,
            config_entry=None,
            name="Vienna Transport Data Coordinator",
            update_interval=timedelta(seconds=60),
        )
        self._client = client
        self._validator = validator
        self._parser = parser
        self._cache = cache
        self._registry = registry

    async def _async_update_data(self) -> TransportData:
        stop_ids = self._registry.stop_ids
        if not stop_ids:
            _LOGGER.debug("No stop IDs registered, skipping data fetching")
            return TransportData(stops={})

        try:
            raw_batches = await self._client.fetch(stop_ids)
            self._validator.validate(raw_batches)
            parsed = self._parser.parse(raw_batches)
        except (ClientError, ValidationError, ParserError) as e:
            cached = self._cached_stops(stop_ids)
            if cached:
                _LOGGER.info(
                    "Cache hit: Using %d stop(s) due to %s: %s",
                    len(cached),
                    type(e).__name__,
                    e,
                    exc_info=True,
                )
                return TransportData(stops=cached)
            _LOGGER.debug("Cache miss")
            raise UpdateFailed(str(e)) from e

        for stop in parsed.stops.values():
            self._cache.set(stop)
        _LOGGER.debug("Cache updated")
        return parsed

    def _cached_stops(self, stop_ids: list[str]) -> dict[int, Stop]:
        cached: dict[int, Stop] = {}
        for stop_id in stop_ids:
            stop = self._cache.get(int(stop_id))
            if stop is not None:
                cached[int(stop_id)] = stop
        return cached

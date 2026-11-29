"""Hub for coordinating Vienna Transport data and registry."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import aiohttp_client

from custom_components.vienna_transport.cache import ExpiringCache
from custom_components.vienna_transport.client import ViennaTransportClient
from custom_components.vienna_transport.coordinator import (
    PlatformData,
    ViennaTransportCoordinator,
)
from custom_components.vienna_transport.parser import ViennaTransportParser
from custom_components.vienna_transport.registry import StopRegistry
from custom_components.vienna_transport.validator import ViennaTransportValidator

_LOGGER = logging.getLogger(__name__)


class ViennaTransportHub:
    """Hub owning shared coordinator and stop registry.

    Lives as long as the integration. Config entries only add and remove
    their stops.
    """

    def __init__(
        self,
        registry: StopRegistry,
        coordinator: ViennaTransportCoordinator,
    ) -> None:
        """Initialize hub.

        Args:
            registry: Stop registry.
            coordinator: Data coordinator.

        """
        self._registry = registry
        self._coordinator = coordinator

    def platform_data(self, entry_id: str) -> PlatformData:
        """Return the per-config-entry data handed to the sensor platform."""
        return PlatformData(
            coordinator=self._coordinator,
            stop_ids=self._stop_ids_for_entry(entry_id),
        )

    async def async_register_shutdown(self) -> None:
        """Shut down the coordinator when Home Assistant stops."""
        await self._coordinator.async_register_shutdown()

    async def async_register_entry(self, entry: ConfigEntry) -> None:
        """Register an entry's stops and refresh.

        Args:
            entry: Config entry to register.

        Raises:
            ConfigEntryNotReady: If the refresh failed. The entry's stops are
                unregistered again, so a retry starts clean.

        """
        self._registry.register(entry.entry_id, list(entry.data["stop_ids"]))
        await self._coordinator.async_refresh()
        if not self._coordinator.last_update_success:
            self._registry.unregister(entry.entry_id)
            error = self._coordinator.last_exception
            raise ConfigEntryNotReady(str(error)) from error

    def unregister_entry(self, entry: ConfigEntry) -> None:
        """Remove an entry's stops.

        Args:
            entry: Config entry to unregister.

        """
        self._registry.unregister(entry.entry_id)

    def _stop_ids_for_entry(self, entry_id: str) -> list[str]:
        return self._registry.stop_ids_for(entry_id)


def build_hub(hass: HomeAssistant) -> ViennaTransportHub:
    """Build hub with dependencies.

    Args:
        hass: Home Assistant instance.

    Returns:
        Configured ViennaTransportHub.

    """
    client = ViennaTransportClient(session=aiohttp_client.async_get_clientsession(hass))
    validator = ViennaTransportValidator()
    parser = ViennaTransportParser()
    cache = ExpiringCache()
    registry = StopRegistry()
    coordinator = ViennaTransportCoordinator(
        hass=hass,
        client=client,
        validator=validator,
        parser=parser,
        cache=cache,
        registry=registry,
    )
    return ViennaTransportHub(registry=registry, coordinator=coordinator)

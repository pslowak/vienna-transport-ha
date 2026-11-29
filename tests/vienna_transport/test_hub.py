from typing import cast
from unittest.mock import MagicMock, create_autospec

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.vienna_transport.coordinator import ViennaTransportCoordinator
from custom_components.vienna_transport.hub import ViennaTransportHub, build_hub
from custom_components.vienna_transport.registry import StopRegistry


def make_entry(entry_id: str, stop_ids: list[str]) -> MagicMock:
    entry = MagicMock()
    entry.entry_id = entry_id
    entry.data = {"stop_ids": stop_ids}
    return entry


def make_coordinator() -> MagicMock:
    return cast(MagicMock, create_autospec(ViennaTransportCoordinator, instance=True))


@pytest.fixture
def entry() -> MagicMock:
    return make_entry("entry-1", ["2683"])


@pytest.fixture
def coordinator() -> MagicMock:
    return make_coordinator()


@pytest.fixture
def hub(coordinator: MagicMock) -> ViennaTransportHub:
    return ViennaTransportHub(StopRegistry(), coordinator)


async def test_register_entry_registers_stops_and_refreshes(
    hub: ViennaTransportHub, entry: MagicMock, coordinator: MagicMock
) -> None:
    coordinator.last_update_success = True

    await hub.async_register_entry(entry)

    assert hub.platform_data("entry-1").stop_ids == ["2683"]
    coordinator.async_refresh.assert_awaited_once()


async def test_register_entry_unregisters_and_raises_when_refresh_fails(
    hub: ViennaTransportHub, entry: MagicMock, coordinator: MagicMock
) -> None:
    coordinator.last_update_success = False
    coordinator.last_exception = UpdateFailed("API down")

    with pytest.raises(ConfigEntryNotReady, match="API down"):
        await hub.async_register_entry(entry)

    assert hub.platform_data("entry-1").stop_ids == []


async def test_unregister_entry_keeps_other_entries(
    hub: ViennaTransportHub, coordinator: MagicMock
) -> None:
    coordinator.last_update_success = True
    await hub.async_register_entry(make_entry("entry-1", ["2683"]))
    await hub.async_register_entry(make_entry("entry-2", ["1337"]))

    hub.unregister_entry(make_entry("entry-1", ["2683"]))

    assert hub.platform_data("entry-1").stop_ids == []
    assert hub.platform_data("entry-2").stop_ids == ["1337"]
    coordinator.async_shutdown.assert_not_awaited()


async def test_register_shutdown_delegates_to_coordinator(
    hub: ViennaTransportHub, coordinator: MagicMock
) -> None:
    await hub.async_register_shutdown()
    coordinator.async_register_shutdown.assert_awaited_once()


async def test_platform_data_stop_ids_returns_copy(
    hub: ViennaTransportHub, coordinator: MagicMock
) -> None:
    coordinator.last_update_success = True
    await hub.async_register_entry(make_entry("entry-1", ["2683"]))
    result = hub.platform_data("entry-1").stop_ids
    result.append("1337")
    assert hub.platform_data("entry-1").stop_ids == ["2683"]


async def test_build_hub_wires_graph(hass: HomeAssistant) -> None:
    hub = build_hub(hass)
    assert hub.platform_data("unknown").stop_ids == []

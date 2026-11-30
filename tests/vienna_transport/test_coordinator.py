from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.vienna_transport.cache import ExpiringCache
from custom_components.vienna_transport.coordinator import ViennaTransportCoordinator
from custom_components.vienna_transport.exceptions import (
    ClientError,
    ParserError,
    ValidationError,
)
from custom_components.vienna_transport.model import Stop, TransportData
from custom_components.vienna_transport.registry import StopRegistry
from custom_components.vienna_transport.service import DepartureService


@pytest.fixture
def mock_service() -> MagicMock:
    service = MagicMock(spec=DepartureService)
    service.fetch = AsyncMock()
    return service


@pytest.fixture
def mock_cache() -> MagicMock:
    return MagicMock(spec=ExpiringCache)


@pytest.fixture
def registry() -> StopRegistry:
    registry = StopRegistry()
    registry.register("entry-1", ["2683"])
    return registry


@pytest.fixture
def transport_data() -> TransportData:
    return TransportData(stops={2683: MagicMock(spec=Stop)})


@pytest.fixture
def coordinator(
    hass: HomeAssistant,
    mock_service: MagicMock,
    mock_cache: MagicMock,
    registry: StopRegistry,
) -> ViennaTransportCoordinator:
    return ViennaTransportCoordinator(
        hass=hass,
        service=mock_service,
        cache=mock_cache,
        registry=registry,
    )


async def test_update_data_returns_transport_data(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    transport_data: TransportData,
) -> None:
    mock_service.fetch.return_value = transport_data

    result = await coordinator._async_update_data()

    assert result is transport_data


async def test_update_data_fetches_registered_stop_ids(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    transport_data: TransportData,
) -> None:
    mock_service.fetch.return_value = transport_data

    await coordinator._async_update_data()

    mock_service.fetch.assert_called_once_with(["2683"])


async def test_update_data_caches_result(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    mock_cache: MagicMock,
    transport_data: TransportData,
) -> None:
    mock_service.fetch.return_value = transport_data

    await coordinator._async_update_data()

    mock_cache.set.assert_called_once_with(transport_data.stops[2683])


@pytest.mark.parametrize(
    "error",
    [
        ClientError("API error"),
        ValidationError("Invalid response"),
        ParserError("Parse error"),
    ],
)
async def test_update_data_returns_cached_on_error(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    mock_cache: MagicMock,
    transport_data: TransportData,
    error: Exception,
) -> None:
    mock_service.fetch.side_effect = error
    stop = transport_data.stops[2683]
    mock_cache.get.return_value = stop

    result = await coordinator._async_update_data()

    mock_cache.get.assert_called_once_with(2683)
    assert result == TransportData(stops={2683: stop})
    mock_cache.set.assert_not_called()


async def test_update_data_raises_update_failed_on_error_without_cache(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    mock_cache: MagicMock,
) -> None:
    mock_service.fetch.side_effect = ClientError("API error")
    mock_cache.get.return_value = None

    with pytest.raises(UpdateFailed, match="API error"):
        await coordinator._async_update_data()


async def test_update_data_fetches_union_across_registered_entries(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    registry: StopRegistry,
    transport_data: TransportData,
) -> None:
    registry.register("entry-2", ["1337"])
    mock_service.fetch.return_value = transport_data

    await coordinator._async_update_data()

    mock_service.fetch.assert_called_once()
    called_stop_ids = mock_service.fetch.call_args.args[0]
    assert set(called_stop_ids) == {"2683", "1337"}


async def test_update_data_skips_fetch_when_no_stops_registered(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    mock_cache: MagicMock,
    registry: StopRegistry,
) -> None:
    registry.unregister("entry-1")
    result = await coordinator._async_update_data()
    mock_service.fetch.assert_not_called()
    mock_cache.get.assert_not_called()
    assert result == TransportData(stops={})


async def test_update_data_returns_only_cached_stops_on_error(
    coordinator: ViennaTransportCoordinator,
    mock_service: MagicMock,
    mock_cache: MagicMock,
    registry: StopRegistry,
) -> None:
    registry.register("entry-2", ["1337"])
    stop = MagicMock(spec=Stop)
    mock_service.fetch.side_effect = ClientError("API error")
    mock_cache.get.side_effect = lambda stop_id: stop if stop_id == 2683 else None

    result = await coordinator._async_update_data()

    assert result == TransportData(stops={2683: stop})

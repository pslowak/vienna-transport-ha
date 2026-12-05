from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.core import HomeAssistant

from custom_components.vienna_transport.client import ViennaTransportClient
from custom_components.vienna_transport.exceptions import (
    ClientError,
    ValidationError,
)
from custom_components.vienna_transport.model import TransportData
from custom_components.vienna_transport.parser import ViennaTransportParser
from custom_components.vienna_transport.service import DepartureService, build_service
from custom_components.vienna_transport.validator import ViennaTransportValidator


@pytest.fixture
def mock_client() -> MagicMock:
    client = MagicMock(spec=ViennaTransportClient)
    client.fetch = AsyncMock()
    return client


@pytest.fixture
def mock_validator() -> MagicMock:
    return MagicMock(spec=ViennaTransportValidator)


@pytest.fixture
def mock_parser() -> MagicMock:
    return MagicMock(spec=ViennaTransportParser)


@pytest.fixture
def service(
    mock_client: MagicMock, mock_validator: MagicMock, mock_parser: MagicMock
) -> DepartureService:
    return DepartureService(
        client=mock_client, validator=mock_validator, parser=mock_parser
    )


async def test_fetch_runs_client_validator_and_parser(
    service: DepartureService,
    mock_client: MagicMock,
    mock_validator: MagicMock,
    mock_parser: MagicMock,
) -> None:
    raw = [{"message": {"messageCode": 1}}]
    validated = [MagicMock()]
    data = TransportData(stops={})
    mock_client.fetch.return_value = raw
    mock_validator.validate.return_value = validated
    mock_parser.parse.return_value = data

    result = await service.fetch(["2683"])

    mock_client.fetch.assert_called_once_with(["2683"])
    mock_validator.validate.assert_called_once_with(raw)
    mock_parser.parse.assert_called_once_with(validated)
    assert result is data


async def test_fetch_raises_client_error(
    service: DepartureService,
    mock_client: MagicMock,
    mock_validator: MagicMock,
) -> None:
    mock_client.fetch.side_effect = ClientError("API error")

    with pytest.raises(ClientError, match="API error"):
        await service.fetch(["2683"])

    mock_validator.validate.assert_not_called()


async def test_fetch_does_not_parse_invalid_response(
    service: DepartureService,
    mock_client: MagicMock,
    mock_validator: MagicMock,
    mock_parser: MagicMock,
) -> None:
    mock_client.fetch.return_value = [{}]
    mock_validator.validate.side_effect = ValidationError("Invalid response")

    with pytest.raises(ValidationError, match="Invalid response"):
        await service.fetch(["2683"])

    mock_parser.parse.assert_not_called()


async def test_build_service_wires_dependencies(hass: HomeAssistant) -> None:
    assert isinstance(build_service(hass), DepartureService)

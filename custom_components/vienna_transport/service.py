"""Service fetching departures from the Wiener Linien API."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client

from custom_components.vienna_transport.client import ViennaTransportClient
from custom_components.vienna_transport.model import TransportData
from custom_components.vienna_transport.parser import ViennaTransportParser
from custom_components.vienna_transport.validator import ViennaTransportValidator


class DepartureService:
    """Fetches, validates and parses departures.

    Shared by the coordinator and the config flow, so setup and polling
    behave the same.
    """

    def __init__(
        self,
        client: ViennaTransportClient,
        validator: ViennaTransportValidator,
        parser: ViennaTransportParser,
    ) -> None:
        """Initialize service.

        Args:
            client: API client for fetching data.
            validator: Validator for API responses.
            parser: Parser for API responses.

        """
        self._client = client
        self._validator = validator
        self._parser = parser

    async def fetch(self, stop_ids: list[str]) -> TransportData:
        """Fetch departures for the given stops.

        Args:
            stop_ids: Stop IDs to fetch.

        Returns:
            Parsed transport data.

        Raises:
            ClientError: If the request fails.
            ValidationError: If the response has an unexpected structure.
            ParserError: If the response reports an error.

        """
        raw_batches = await self._client.fetch(stop_ids)
        return self._parser.parse(self._validator.validate(raw_batches))


def build_service(hass: HomeAssistant) -> DepartureService:
    """Build service with dependencies.

    Args:
        hass: Home Assistant instance.

    Returns:
        Configured DepartureService.

    """
    return DepartureService(
        client=ViennaTransportClient(
            session=aiohttp_client.async_get_clientsession(hass)
        ),
        validator=ViennaTransportValidator(),
        parser=ViennaTransportParser(),
    )

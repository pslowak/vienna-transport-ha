import copy
import json
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.vienna_transport.const import DOMAIN
from custom_components.vienna_transport.exceptions import ClientError

FIXTURES_DIR = Path(__file__).parent / "fixtures"
_FETCH = "custom_components.vienna_transport.client.ViennaTransportClient.fetch"


def batch(stop_id: str) -> dict[str, Any]:
    raw: dict[str, Any] = json.loads((FIXTURES_DIR / "single_stop.json").read_text())
    raw = copy.deepcopy(raw)
    props = raw["data"]["monitors"][0]["locationStop"]["properties"]
    props["attributes"]["rbl"] = int(stop_id)
    return raw


async def fetch_ok(stop_ids: list[str]) -> list[dict[str, Any]]:
    return [batch(stop_id) for stop_id in stop_ids]


@pytest.fixture(autouse=True)
def no_card(enable_custom_integrations: None) -> Iterator[AsyncMock]:
    with patch(
        "custom_components.vienna_transport.async_register_card", AsyncMock()
    ) as register_card:
        yield register_card


def add_entry(hass: HomeAssistant, stop_id: str) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={"stop_ids": [stop_id]})
    entry.add_to_hass(hass)
    return entry


async def test_setup_retry_recovers_after_failed_first_refresh(
    hass: HomeAssistant,
) -> None:
    entry = add_entry(hass, "2683")
    fetch = AsyncMock(side_effect=[ClientError("API down"), await fetch_ok(["2683"])])

    with patch(_FETCH, fetch):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.SETUP_RETRY

        await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()

    # The reload changed the state, which mypy can't see after the first assert.
    state: ConfigEntryState = entry.state
    assert state is ConfigEntryState.LOADED
    assert 2683 in entry.runtime_data.coordinator.data.stops


async def test_unloading_one_entry_keeps_others_polling(hass: HomeAssistant) -> None:
    first = add_entry(hass, "2683")
    second = add_entry(hass, "1337")
    fetch = AsyncMock(side_effect=fetch_ok)

    with patch(_FETCH, fetch):
        # Setting up the first entry loads the integration, which sets up all entries.
        await hass.config_entries.async_setup(first.entry_id)
        await hass.async_block_till_done()
        assert second.state is ConfigEntryState.LOADED

        await hass.config_entries.async_unload(first.entry_id)
        await hass.async_block_till_done()
        fetch.reset_mock()

        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=61))
        await hass.async_block_till_done()

    fetch.assert_awaited_once_with(["1337"])


async def test_card_is_registered_once_for_all_entries(
    hass: HomeAssistant, no_card: AsyncMock
) -> None:
    first = add_entry(hass, "2683")
    add_entry(hass, "1337")

    with patch(_FETCH, AsyncMock(side_effect=fetch_ok)):
        # Setting up the first entry loads the integration, which sets up all entries.
        await hass.config_entries.async_setup(first.entry_id)
        await hass.async_block_till_done()

    no_card.assert_awaited_once()

"""Vienna Transport HA integration."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.util.hass_dict import HassKey

from custom_components.vienna_transport.const import DOMAIN
from custom_components.vienna_transport.frontend import async_register_card
from custom_components.vienna_transport.hub import ViennaTransportHub, build_hub

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor"]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

HUB_KEY: HassKey[ViennaTransportHub] = HassKey(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the parts of the integration shared by all config entries.

    Args:
        hass: Home Assistant instance.
        config: Configuration from configuration.yaml, unused.

    Returns:
        True if setup was successful.

    """
    vt_hub = build_hub(hass)
    await vt_hub.async_register_shutdown()
    hass.data[HUB_KEY] = vt_hub

    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Vienna Transport integration from config entry.

    Args:
        hass: Home Assistant instance.
        entry: Config entry to set up.

    Returns:
        True if setup was successful.

    Raises:
        ConfigEntryNotReady: If the refresh after registering the entry's
            stops failed.

    """
    stop_ids = entry.data["stop_ids"]
    _LOGGER.info("Setting up Vienna Transport integration for stops %s", stop_ids)

    vt_hub = hass.data[HUB_KEY]
    await vt_hub.async_register_entry(entry)

    entry.runtime_data = vt_hub.platform_data(entry.entry_id)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _LOGGER.debug("Vienna Transport integration setup complete for stops %s", stop_ids)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry.

    Unloads sensor platform for entry and removes its stops. The shared
    coordinator stops polling by itself once no sensors are left.

    Args:
        hass: Home Assistant instance.
        entry: Config entry to unload.

    Returns:
        True if platform unload succeeded.

    """
    _LOGGER.debug("Unloading Vienna Transport integration for entry %s", entry.entry_id)
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        hass.data[HUB_KEY].unregister_entry(entry)
        _LOGGER.debug(
            "Vienna Transport integration unloaded for entry %s", entry.entry_id
        )

    return unload_ok

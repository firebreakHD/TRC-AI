"""Register the TRC conversation platform without changing existing Assist pipelines."""
from dataclasses import dataclass
import asyncio

from homeassistant.const import CONF_API_KEY, CONF_URL, Platform
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store

from .client import TrcClient, TrcError
from .const import CONF_PROFILE, DOMAIN
from .home import HomeGateway, HomeView

PLATFORMS = (Platform.CONVERSATION,)


@dataclass
class Runtime:
    client: TrcClient
    links: Store
    sessions: dict
    lock: asyncio.Lock


def link_store(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}", private=True, atomic_writes=True)


async def async_setup(hass, config):
    gateway = HomeGateway(hass)
    hass.data[DOMAIN] = gateway
    hass.http.register_view(HomeView(gateway))
    return True


async def async_migrate_entry(hass, entry):
    if entry.version == 1:
        data = dict(entry.data)
        if data.get(CONF_PROFILE) == "general":
            data["original_profile"] = "general"
            data[CONF_PROFILE] = "jarvis"
        hass.config_entries.async_update_entry(entry, data=data, version=2)
        return True
    return entry.version == 2


async def async_setup_entry(hass, entry):
    try:
        client = TrcClient(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_API_KEY])
        await client.validate(entry.data[CONF_PROFILE])
    except TrcError as exc:
        if exc.code == "invalid_auth":
            raise ConfigEntryAuthFailed("TRC-Chat-Token prüfen.") from None
        raise ConfigEntryNotReady("TRC-Chat ist derzeit nicht erreichbar.") from None

    links = link_store(hass, entry)
    sessions = await links.async_load()
    entry.runtime_data = Runtime(client, links, sessions if isinstance(sessions, dict) else {}, asyncio.Lock())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hass.data[DOMAIN].entries.add(entry.entry_id)
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN].entries.discard(entry.entry_id)
    return True


async def async_remove_entry(hass, entry):
    await link_store(hass, entry).async_remove()

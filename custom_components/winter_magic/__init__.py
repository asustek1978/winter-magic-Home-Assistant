"""Winter Magic — local Home Assistant frontend decorations."""
from pathlib import Path

import voluptuous as vol

from homeassistant.components import frontend, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .const import DOMAIN, VERSION, normalized, season_active

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = ["switch", "number", "select", "binary_sensor"]
STATIC_URL = "/winter_magic_assets"
SCRIPT_URL = f"{STATIC_URL}/winter-magic.js?v={VERSION}"
SIGNAL = f"{DOMAIN}_settings"

class WinterMagic:
    """Single settings source for entities and authenticated browsers."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry

    @property
    def settings(self) -> dict:
        return normalized(dict(self.entry.options))

    @callback
    def update(self, key: str, value) -> None:
        settings = self.settings
        settings[key] = value
        settings = normalized(settings)
        if settings != self.settings:
            self.hass.config_entries.async_update_entry(self.entry, options=settings)
            # Update visual clients and entities immediately; no entry reload.
            self.notify()

    @callback
    def notify(self, *_args) -> None:
        async_dispatcher_send(self.hass, SIGNAL)

    def payload(self) -> dict:
        settings = self.settings
        return {**settings, "active": season_active(settings, dt_util.now().date()),
                "version": VERSION}

@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(hass, connection, msg):
    """Read-only subscription; normal HA authentication is required."""
    @callback
    def send():
        runtime = hass.data.get(DOMAIN)
        payload = runtime.payload() if runtime else {"active": False, "enabled": False}
        connection.send_event(msg["id"], payload)

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL, send)
    connection.send_result(msg["id"])
    send()

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register static resources and WebSocket command once per Core run."""
    await hass.http.async_register_static_paths([
        StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)
    ])
    websocket_api.async_register_command(hass, ws_subscribe)
    return True

async def _options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    runtime = hass.data.get(DOMAIN)
    if runtime and runtime.entry.entry_id == entry.entry_id:
        runtime.notify()

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime = WinterMagic(hass, entry)
    hass.data[DOMAIN] = runtime
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        hass.data.pop(DOMAIN, None)
        raise
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    entry.async_on_unload(async_track_time_change(
        hass, runtime.notify, hour=0, minute=0, second=0
    ))
    frontend.add_extra_js_url(hass, SCRIPT_URL)
    runtime.notify()
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.remove_extra_js_url(hass, SCRIPT_URL)
    hass.data.pop(DOMAIN, None)
    # Existing tabs stop the effect now; next load does not import the script.
    async_dispatcher_send(hass, SIGNAL)
    return True

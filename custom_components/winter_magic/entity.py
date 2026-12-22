"""Common entity behavior: all values come from the same config entry."""
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from . import SIGNAL
from .const import DOMAIN, VERSION

class WinterEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, runtime, key, platform, icon):
        self.runtime = runtime
        self.key = key
        self._attr_unique_id = f"{runtime.entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_icon = icon
        self.entity_id = f"{platform}.winter_magic" + ("" if key == "enabled" else f"_{key}")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, runtime.entry.entry_id)},
            name="Winter Magic",
            manufacturer="ASUSTEK78",
            model="Winter Magic",
            sw_version=VERSION,
        )

    @property
    def value(self):
        return self.runtime.settings[self.key]

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL, self._changed))

    @callback
    def _changed(self):
        self.async_write_ha_state()

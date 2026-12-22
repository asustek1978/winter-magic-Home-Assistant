"""Garland effect selection."""
from homeassistant.components.select import SelectEntity
from .const import DOMAIN, EFFECTS
from .entity import WinterEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WinterSelect(hass.data[DOMAIN], "effect", "select", "mdi:palette")])

class WinterSelect(WinterEntity, SelectEntity):
    _attr_options = list(EFFECTS)

    @property
    def current_option(self):
        return self.value

    async def async_select_option(self, option):
        self.runtime.update(self.key, option)

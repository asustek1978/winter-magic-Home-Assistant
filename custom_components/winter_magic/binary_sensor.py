"""Actual seasonal activation status."""
from homeassistant.components.binary_sensor import BinarySensorEntity
from .const import DOMAIN
from .entity import WinterEntity

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WinterActive(hass.data[DOMAIN], "active", "binary_sensor", "mdi:calendar-check")])

class WinterActive(WinterEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.runtime.payload()["active"]

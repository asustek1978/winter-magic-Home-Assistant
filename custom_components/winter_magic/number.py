"""Animation sliders."""
from homeassistant.components.number import NumberEntity, NumberMode
from .const import DOMAIN, RANGES
from .entity import WinterEntity

ICONS = {"brightness": "mdi:brightness-6", "speed": "mdi:speedometer",
         "size": "mdi:resize", "spacing": "mdi:arrow-expand-horizontal"}

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WinterNumber(hass.data[DOMAIN], key, "number", ICONS[key]) for key in RANGES])

class WinterNumber(WinterEntity, NumberEntity):
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "%"
    _attr_mode = NumberMode.SLIDER

    def __init__(self, runtime, key, platform, icon):
        super().__init__(runtime, key, platform, icon)
        self._attr_native_min_value, self._attr_native_max_value = RANGES[key]

    @property
    def native_value(self):
        return self.value

    async def async_set_native_value(self, value):
        self.runtime.update(self.key, value)

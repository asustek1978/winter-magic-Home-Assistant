"""Independent controls for the seasonal effects."""
from homeassistant.components.switch import SwitchEntity
from .const import DOMAIN, SWITCHES
from .entity import WinterEntity

ICONS = {
    "enabled": "mdi:snowflake-variant", "garland": "mdi:string-lights",
    "snow": "mdi:snowflake", "fir": "mdi:pine-tree",
    "desktop": "mdi:monitor", "mobile": "mdi:cellphone",
    "seasonal": "mdi:calendar-clock",
}

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WinterSwitch(hass.data[DOMAIN], key, "switch", ICONS[key]) for key in SWITCHES])

class WinterSwitch(WinterEntity, SwitchEntity):
    @property
    def is_on(self):
        return self.value

    async def async_turn_on(self, **kwargs):
        self.runtime.update(self.key, True)

    async def async_turn_off(self, **kwargs):
        self.runtime.update(self.key, False)

"""Configuration dialogs (no credentials or YAML required)."""
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, OptionsFlow, ConfigEntry
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import DOMAIN, DEFAULTS, EFFECTS, RANGES, SWITCHES, normalized, valid_day

class WinterMagicConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Winter Magic", data={}, options=DEFAULTS.copy())
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry):
        return WinterMagicOptionsFlow()

class WinterMagicOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            for key in ("start_date", "end_date"):
                if not valid_day(user_input.get(key, "")):
                    errors[key] = "invalid_date"
            if not errors:
                return self.async_create_entry(title="", data=normalized(user_input))
        values = normalized(dict(self.config_entry.options))
        if user_input:
            values.update(user_input)
        schema = {}
        for key in SWITCHES:
            schema[vol.Required(key, default=values[key])] = bool
        schema[vol.Required("effect", default=values["effect"])] = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=list(EFFECTS), translation_key="effect", mode=selector.SelectSelectorMode.DROPDOWN
            )
        )
        for key, (low, high) in RANGES.items():
            schema[vol.Required(key, default=values[key])] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=low, max=high, step=1,
                    mode=selector.NumberSelectorMode.SLIDER, unit_of_measurement="%")
            )
        for key in ("start_date", "end_date"):
            schema[vol.Required(key, default=values[key])] = str
        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema), errors=errors)

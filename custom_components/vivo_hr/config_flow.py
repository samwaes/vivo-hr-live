import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from . import DOMAIN
from homeassistant.core import callback
from .zones import DEFAULT_MAX


class ZoneOptions(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        maximum = self.config_entry.options.get("max_hr", DEFAULT_MAX)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("max_hr", default=maximum): vol.All(vol.Coerce(int), vol.Range(min=10, max=300))
        }))


class VivoFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ZoneOptions()

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single")
        if user_input:
            address = user_input["address"]
            await self.async_set_unique_id(address)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="Vivo HR Live", data={"address": address})
        options = {
            i.address: f"{i.name} ({i.address})"
            for i in bluetooth.async_discovered_service_info(self.hass, connectable=True)
            if any(u.lower().startswith(("0000180d","180d")) for u in i.service_uuids)
        }
        if not options:
            return self.async_abort(reason="no_device")
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required("address"): vol.In(options)
        }))

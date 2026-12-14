"""Configure the TRC endpoint with a dedicated chat credential."""
import probatio

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .client import TrcClient, TrcError, endpoint
from .const import CONF_MODE, CONF_PROFILE, DOMAIN, MODES, PROFILES


class TrcConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self._form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._form("reconfigure", user_input, self._get_reconfigure_entry())

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._form("reauth_confirm", user_input, self._get_reauth_entry())

    async def _form(self, step, user_input, entry=None):
        previous = entry.data if entry else {}
        errors = {}
        if user_input is not None:
            settings = {**previous, **user_input}
            if entry and not settings.get(CONF_API_KEY, "").strip():
                settings[CONF_API_KEY] = previous[CONF_API_KEY]
            try:
                settings[CONF_URL] = endpoint(settings[CONF_URL])
                settings[CONF_API_KEY] = settings[CONF_API_KEY].strip()
                client = TrcClient(async_get_clientsession(self.hass), settings[CONF_URL], settings[CONF_API_KEY])
                await client.validate(settings[CONF_PROFILE])
            except TrcError as exc:
                errors["base"] = exc.code if exc.code in {"invalid_auth", "invalid_url"} else "cannot_connect"
            else:
                if entry:
                    return self._async_update_reload_and_abort(entry, data_updates=settings)
                self._async_abort_entries_match({
                    key: settings[key] for key in (CONF_URL, CONF_PROFILE, CONF_MODE)
                })
                return self.async_create_entry(title=PROFILES[settings[CONF_PROFILE]], data=settings)

        suggested = {**previous, **(user_input or {})}
        fields = {
            probatio.Required(CONF_URL): TextSelector(TextSelectorConfig(type=TextSelectorType.URL)),
            (probatio.Optional if entry else probatio.Required)(probatio.Secret(CONF_API_KEY)):
                TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            probatio.Required(CONF_PROFILE, default="jarvis"): probatio.In(PROFILES),
            probatio.Required(CONF_MODE, default="auto"): probatio.In(MODES),
        }
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(
                probatio.Schema(fields), {key: value for key, value in suggested.items() if key != CONF_API_KEY}
            ),
            errors=errors,
        )

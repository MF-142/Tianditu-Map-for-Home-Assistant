# SPDX-License-Identifier: AGPL-3.0-only
#
# Tianditu Map for Home Assistant
# Copyright (C) 2026 lin (MF-142)
#
# Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only).
# See the LICENSE file at the repository root for the full license text.

"""Config flow for the Tianditu Map integration."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import CONF_API_KEY, CONF_BASE_LAYER, DOMAIN, LAYER_VECTOR

_LAYER_SELECTOR = selector.SelectSelector(
    selector.SelectSelectorConfig(
        options=[
            selector.SelectOptionDict(value="vec_w", label="矢量底图 (vec_w)"),
            selector.SelectOptionDict(value="img_w", label="影像底图 (img_w)"),
            selector.SelectOptionDict(value="ter_w", label="地形晕渲 (ter_w)"),
        ],
        mode=selector.SelectSelectorMode.DROPDOWN,
    )
)


class TiandituMapConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a single instance of the Tianditu Map integration."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Handle the initial step."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors: dict[str, str] = {}
        if user_input is not None:
            key = user_input[CONF_API_KEY].strip()
            if not key:
                errors[CONF_API_KEY] = "invalid_key"
            else:
                return self.async_create_entry(
                    title="Tianditu Map",
                    data={CONF_API_KEY: key},
                    options={CONF_BASE_LAYER: LAYER_VECTOR},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): str}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        """Return the options flow handler."""
        return TiandituMapOptionsFlow(config_entry)


class TiandituMapOptionsFlow(config_entries.OptionsFlow):
    """Allow updating the key and base layer from the UI."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(self, user_input: dict | None = None):
        """Handle the options step."""
        current = {**self._entry.data, **self._entry.options}
        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_API_KEY: user_input[CONF_API_KEY].strip(),
                    CONF_BASE_LAYER: user_input[CONF_BASE_LAYER],
                },
            )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_API_KEY, default=current.get(CONF_API_KEY, "")
                    ): str,
                    vol.Required(
                        CONF_BASE_LAYER,
                        default=current.get(CONF_BASE_LAYER, LAYER_VECTOR),
                    ): _LAYER_SELECTOR,
                }
            ),
        )

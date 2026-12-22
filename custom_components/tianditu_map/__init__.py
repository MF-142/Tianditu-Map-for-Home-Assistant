# SPDX-License-Identifier: AGPL-3.0-only
#
# Tianditu Map for Home Assistant
# Copyright (C) 2026 lin (MF-142)
#
# Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only).
# See the LICENSE file at the repository root for the full license text.

"""Home Assistant integration that replaces the default map with Tianditu tiles."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from aiohttp import web
from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import HomeAssistantView
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_API_KEY, CONF_BASE_LAYER, DOMAIN, LAYER_VECTOR, LAYERS, SCRIPT_URL_PATH

_TEMPLATE = (Path(__file__).parent / "tile.js").read_text(encoding="utf-8")


def _render_script(entry: ConfigEntry) -> str:
    """Render the frontend module with the configured key and base layer."""
    options = {**entry.data, **entry.options}
    key = str(options.get(CONF_API_KEY, "")).strip()
    layer = options.get(CONF_BASE_LAYER, LAYER_VECTOR)
    if layer not in LAYERS:
        layer = LAYER_VECTOR
    return _TEMPLATE.replace("__TIANDITU_KEY__", key).replace(
        "__BASE_LAYER__", f'"{layer}"'
    )


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register the script view once at startup."""
    hass.http.register_view(TiandituScriptView())
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Inject the Tianditu frontend module for this config entry."""
    url = f"{SCRIPT_URL_PATH}?v={uuid4().hex[:8]}"
    hass.data[DOMAIN] = {"url": url, "script": _render_script(entry)}
    add_extra_js_url(hass, url)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when options change so the injected script URL is refreshed."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove the injected frontend module."""
    data = hass.data.pop(DOMAIN, None)
    if data and (url := data.get("url")):
        remove_extra_js_url(hass, url)
    return True


class TiandituScriptView(HomeAssistantView):
    """Serve the generated frontend module without requiring authentication."""

    url = SCRIPT_URL_PATH
    name = "tianditu_map:script"
    requires_auth = False
    cors_allowed = True

    async def get(self, request: web.Request) -> web.Response:
        """Return the generated JavaScript."""
        data = request.app["hass"].data.get(DOMAIN)
        if not data:
            return web.Response(status=404, text="Tianditu Map is not configured")
        return web.Response(
            text=data["script"],
            content_type="application/javascript",
            headers={"Cache-Control": "no-store"},
        )

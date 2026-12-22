# SPDX-License-Identifier: AGPL-3.0-only
#
# Tianditu Map for Home Assistant
# Copyright (C) 2026 lin (MF-142)
#
# Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only).
# See the LICENSE file at the repository root for the full license text.

"""Constants for the Tianditu Map integration."""

DOMAIN = "tianditu_map"

CONF_API_KEY = "api_key"
CONF_BASE_LAYER = "base_layer"

LAYER_VECTOR = "vec_w"
LAYER_SATELLITE = "img_w"
LAYER_TERRAIN = "ter_w"
LAYERS = (LAYER_VECTOR, LAYER_SATELLITE, LAYER_TERRAIN)

SCRIPT_URL_PATH = "/tianditu_map/tianditu.js"

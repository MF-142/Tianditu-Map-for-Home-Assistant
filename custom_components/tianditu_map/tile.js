// SPDX-License-Identifier: AGPL-3.0-only
//
// Tianditu Map for Home Assistant
// Copyright (C) 2026 lin (MF-142)
//
// This file is derived from "hass_tianditu.js" by NXY666 (GreatNXY):
//   https://gist.github.com/NXY666/47104ba68473b338da61c7e59bcf8bcf
// Original work Copyright (C) 2025 NXY666
// Licensed under the GNU Affero General Public License v3.0 (AGPL-3.0-only).
// See the LICENSE file at the repository root for the full license text.
//
// Modifications: key/layer are injected by the integration at runtime,
// tile requests are distributed across the t0-t7 subdomains and sent
// with referrerpolicy="no-referrer".

const key = "__TIANDITU_KEY__";

const tile = type => Array.from({ length: 8 }, (_, i) =>
  `https://t${i}.tianditu.gov.cn/DataServer?T=${type}&x={x}&y={y}&l={z}&tk=${key}`
);

const mapStyle = JSON.stringify({
  version: 8,
  sources: {
    base: { type: "raster", tiles: tile(__BASE_LAYER__), tileSize: 256, maxzoom: 18 },
    labels: { type: "raster", tiles: tile("cva_w"), tileSize: 256, maxzoom: 18 }
  },
  layers: [
    { id: "base", type: "raster", source: "base" },
    { id: "labels", type: "raster", source: "labels" }
  ]
});

const originalFetch = window.fetch;
window.fetch = (input, init) => {
  const url = new URL(input instanceof Request ? input.url : input, location.href);
  return /^\/static\/map\/(?:light|dark)\.json$/.test(url.pathname)
    ? Promise.resolve(new Response(mapStyle, { headers: { "Content-Type": "application/json" } }))
    : originalFetch.call(window, input, init);
};

const existsCoordSet = new Set();

const tileObserver = new MutationObserver(mutations => {
  for (const mutation of mutations) for (const node of mutation.addedNodes) {
    const imgs = node instanceof HTMLImageElement ? [node] : node.querySelectorAll?.("img") || [];
    for (const img of imgs) {
      if (!img._tdt) continue;
      let [z, x, y] = img._tdt;
      delete img._tdt;

      const scale = 2 ** Math.max(0, z - 18);
      const srcX = Math.floor(x / scale);
      const srcY = Math.floor(y / scale);
      const server = (srcX + srcY + z) % 8;
      const url = type => `https://t${server}.tianditu.gov.cn/DataServer?T=${type}&x=${srcX}&y=${srcY}&l=${Math.min(z, 18)}&tk=${key}`;
      img.referrerPolicy = "no-referrer";
      img.setAttribute("referrerpolicy", "no-referrer");

      if (scale > 1) {
        const downgradeKey = `${srcX},${srcY},18,${z}`;
        if (existsCoordSet.has(downgradeKey)) {
          img.style.display = "none";
          continue;
        }
        img._downgradeKey = downgradeKey;
        existsCoordSet.add(downgradeKey);

        const m = img.style.transform.match(/translate3d\(([^,]+),\s*([^,]+),\s*([^)]+)\)/);
        if (m) {
          const tx = parseFloat(m[1]) - (x % scale) * 256;
          const ty = parseFloat(m[2]) - (y % scale) * 256;
          img.style.transform = img.style.transform.replace(/translate3d\([^)]+\)/, `translate3d(${tx}px,${ty}px,0)`) + ` scale(${scale})`;
        }
        img.style.width = img.style.height = "256px";
        img.style.backgroundSize = "256px 256px";
        img.style.transformOrigin = "top left";
      }

      img.style.backgroundImage = `url("${url("vec_w")}")`;
      originalSrc.set.call(img, url("cva_w"));
    }
  }

  for (const mutation of mutations) for (const node of mutation.removedNodes) {
    const imgs = node instanceof HTMLImageElement ? [node] : node.querySelectorAll?.("img") || [];
    for (const img of imgs) {
      if (img._downgradeKey) existsCoordSet.delete(img._downgradeKey);
    }
  }
});

tileObserver.observe(document, { childList: true, subtree: true });

const originalAttachShadow = Element.prototype.attachShadow;
Element.prototype.attachShadow = function(init) {
  const root = originalAttachShadow.call(this, init);
  tileObserver.observe(root, { childList: true, subtree: true });
  if (this.localName === "ha-map") {
    const style = document.createElement("style");
    style.textContent = "#map.dark .maplibregl-canvas{filter:invert(.9) hue-rotate(170deg) brightness(1.5) contrast(1.2) saturate(.3)}.leaflet-control-attribution{display:none!important}";
    root.append(style);
  }
  return root;
};

const originalSrc = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
Object.defineProperty(HTMLImageElement.prototype, "src", {
  ...originalSrc,
  set(value) {
    const m = String(value).match(/\/api\/map_tiles\/raster\/(\d+)\/(\d+)\/(\d+)\.png/);
    if (m) {
      this._tdt = m.slice(1).map(Number);
      value = "data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=";
    }
    originalSrc.set.call(this, value);
  }
});

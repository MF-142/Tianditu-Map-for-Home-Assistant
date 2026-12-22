# Tianditu Map for Home Assistant

在 Home Assistant 界面里填上天地图 Key，即可把 `/map` 及所有地图卡片的默认 OSM 底图替换为天地图。**全程不需要编辑 `configuration.yaml`，也不需要重启 HA。**

## 特性

- 通过 HA 官方前端模块接口 `add_extra_js_url` 注入，卸载时自动移除
- 配置流程（Config Flow）填写 Key，支持在「配置」中随时更换 Key 与底图图层
- `t0`–`t7` 8 个子域轮换，避免单子域瞬时并发过高
- 瓦片请求带 `referrerpolicy="no-referrer"`，不依赖 Referer 白名单
- 适配 MapLibre 的高倍缩放瓦片降采样与暗色模式
- Key 存在 HA 配置里，不写死在代码中，更新集成不会丢失

## 安装

1. HACS → 集成（Integrations）→ 右上角三点 → 自定义仓库 → 填入本仓库地址，类别选 **集成（Integration）**
2. 安装并重启 HA Core（首次加载自定义集成需要重启）
3. 设置 → 设备与服务 → 添加集成 → 搜索 **Tianditu Map**
4. 填入天地图 Key，提交即可，**无需改 yaml、无需再重启**

## 获取天地图 Key

1. 到 [天地图控制台](https://console.tianditu.gov.cn/) 创建应用，**应用类型选「浏览器端」**，勾选所需瓦片服务（矢量底图 / 影像底图 / 地形晕渲）
2. 如设置了域名白名单，填纯域名（如 `example.com`），不带协议、端口或路径
3. 如通过 IPv6 或内网 IP 访问 HA，请留空域名白名单或把对应域名加入白名单

## 更换底图 / 更换 Key

集成页面 →「配置」→ 修改 Key 或选择底图图层（矢量 `vec_w` / 影像 `img_w` / 地形 `ter_w`），保存后前端会自动加载新脚本；如页面未变化，强刷一次浏览器（`Ctrl+F5`）。

## 常见问题

- **地图空白、控制台 418「访问被拦截」**：优先核对 Key 是否完整——天地图对无效 Key 也返回 418，而不是 403。
- **证书错误 `NET::ERR_CERT_AUTHORITY_INVALID`**：必须使用 `tianditu.gov.cn`，不要用已失效的旧域名 `tianditu.com`；本集成固定使用 `https://`，避免混合内容拦截。
- **从旧版 `extra_module_url` 迁移**：删除 `configuration.yaml` 中的 `frontend.extra_module_url: - /local/hass_tianditu.js...` 那一行并重启一次 Core，之后所有配置都在 UI 完成。
- **恢复默认地图**：在设置 → 设备与服务中删除本集成，前端模块会自动注销。

## 致谢

本集成的思路与原始脚本来源于以下社区资料，在此致以诚挚谢意：

- [Hassbian 社区论坛：Home Assistant 地图替换为天地图](https://bbs.hassbian.com/thread-29564-1-1.html) —— 提供了在 HA 前端替换默认底图的实现思路与前端模块注入方案
- [NXY666 的 Gist：hass_tianditu 脚本](https://gist.github.com/NXY666/47104ba68473b338da61c7e59bcf8bcf) —— 提供了 `hass_tianditu.js` 的完整实现（MapLibre 样式、瓦片加载、注记叠加等核心逻辑）

本项目在其基础上做了如下改进：改为自定义集成 + Config Flow，免去手改 `configuration.yaml`；Key 存入 HA 配置而非写死在脚本中；瓦片请求按坐标轮换 `t0`–`t7` 子域并附带 `referrerpolicy="no-referrer"`；支持在界面中切换矢量 / 影像 / 地形底图。

天地图相关服务与 Key 申请由 [天地图](https://console.tianditu.gov.cn/) 提供，瓦片数据版权归天地图所有，请遵守其服务条款与调用配额。集成的 `brand/` 图标取自[天地图官网](https://www.tianditu.gov.cn/)发布的官方标识，仅用于标识本集成所接入的服务；「天地图 / Map World」商标与标识版权归国家基础地理信息中心所有，详见 [NOTICE](NOTICE)。

## 许可证

本项目采用 **[AGPL-3.0-only](LICENSE)** 许可证，与原作者 NXY666 的其他 Home Assistant 地图项目（[`ha-map-switcher`](https://github.com/NXY666/ha-map-switcher)、[`HassTools`](https://github.com/NXY666/HassTools)）保持一致。

**为什么不是 MIT？** 原始脚本 `hass_tianditu.js` 的 Gist 并未声明任何许可证，法律上属于「保留所有权利」——你无权把它单方面重新授权为 MIT 并声称自己拥有该权利。而原作者在同一身份下发布的同类项目（包括已内置「天地图（瓦片）」的 `ha-map-switcher`）统一采用 AGPL-3.0-only，这基本代表其对这类代码的授权意图。派生作品因此须沿用 AGPL-3.0-only，这也是最安全、最不会得罪原作者的选择。

AGPL-3.0 第 13 条（网络交互条款）正好契合 Home Assistant 的使用形态：**通过网络使用本集成**（例如作为 HA 自定义集成运行、通过局域网或公网访问）时，必须向使用者提供完整的对应源代码——本仓库即为该源码。任何二次分发或基于本项目的修改，都必须继续以 AGPL-3.0-only 发布并保留源码与本许可证声明。

版权归属与来源说明见 [NOTICE](NOTICE)，各源文件头部均带有 SPDX 标识：

| 文件 | 说明 |
| --- | --- |
| `custom_components/tianditu_map/tile.js` | 派生自 NXY666 的 `hass_tianditu.js`，头部已注明原始来源与原作者版权 |
| `custom_components/tianditu_map/*.py` | 本项目原创的集成代码，AGPL-3.0-only |

本仓库不包含任何地图瓦片数据，瓦片由浏览器直接向天地图请求，版权归天地图所有。

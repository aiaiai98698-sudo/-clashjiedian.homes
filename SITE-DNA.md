# SITE-DNA｜clash节点（clashjiedian.homes）

## 1. 品牌与站点定位

- **正式中文品牌：** clash节点（不额外创造英文品牌名称）
- **正式域名：** `https://clashjiedian.homes`
- **品牌口号：** 看懂每一个节点，选好每一次连接。
- **品牌副标题：** Clash节点推荐、机场订阅、Mihomo技术百科与网络性能研究。
- **第一主推品牌：** 光速云（商业排序首位固定）
- **视觉方向：** Signal Atlas · 节点信号图鉴（冰川白 `#F8FAFD`、正文白 `#FFFFFF`、信号钴蓝 `#2858C4`、连接青 `#29A9A3`、薄荷青 `#8BDFD5`、深海墨蓝 `#172A46`、观测报告深底 `#101827`）
- **独立边界：** 不复制软件工作室首页、多品牌组合门户、排行榜媒体结构、旅行航图隐喻或决策工作台样式；本站核心原创工程聚焦于 **C-Atlas 地区图鉴、C-Subscription 订阅机制、C-Config YAML 配置结构与本地隐私检查、C-Signal 节点性能证据、C-Route 线路原理与流量倍率计算**。

## 2. 目标读者与搜索增长路径

```text
Clash 节点/订阅搜索 → 节点地区与协议百科 → 订阅条件与客户端兼容 → 线路与性能证据研究 → 机场品牌评测与套餐比较 → 自主预算核对 → 官方入口注册转化
```

- **主要人群：** Clash / Mihomo 新手、桌面与移动端代理客户端用户、需要比较或更换订阅的机场用户、关注线路/协议/流量倍率与多设备权益的进阶用户、AI 办公及流媒体网络研究用户、排查节点超时与订阅故障的用户。

## 3. 九大一级导航与十大核心工程

| 导航入口 | 规范路由 | 对应内部工程 | 核心搜索意图 |
|---|---|---|---|
| 节点图鉴 | `/nodes/` | C-Atlas | Clash 节点地区分布、品牌覆盖矩阵、节点数与物理位置区分 |
| Clash订阅 | `/subscriptions/` | C-Subscription | Clash 订阅机制、免费节点风险、订阅格式与重置周期 |
| 机场推荐 | `/recommend/` | C-Airport | 15 家商业精选（光速云首位）+ 34 家全品牌数据库 + 客观价格榜 |
| 客户端中心 | `/clients/` | C-Client | 6 大平台 + 28 款代理客户端官方入口、Mihomo 生态与兼容矩阵 |
| 技术百科 | `/network/` | C-Config / C-Protocol / C-Route | Mihomo 内核、YAML 结构百科与本地安全检查、VLESS/Trojan/SS/Hy2、IEPL/IPLC/BGP |
| 性能研究 | `/benchmark/` | C-Signal | 延迟/吞吐/抖动/丢包方法、2026-08-11 批次截图与历史文字记录证据 |
| 套餐与工具 | `/pricing/` | C-Pricing / Tools | 231 条原始价格记录、流量倍率计算器、名义成本与预算筛选 |
| 故障与风险 | `/diagnostics/` | C-Troubleshoot | 节点超时、订阅失败、DNS/TUN 排查流程与风险情报避坑 |
| AI与资源 | `/ai/` | C-Resources | 45 款 AI 工具网络条件、AI 短剧/漫剧 40 工具与成本计算、48 项免费资源 |

## 4. 真实性与商业原则

1. **来源严格分层：** 区分 `本站测速包实测 (measured)`、`品牌官方/服务商资料 (vendor_reported)`、`用户提供文字记录 (user_supplied)`、`第三方资料 (third_party)`、`历史归档 (historical)` 与 `技术原理示意 (illustration)`。
2. **禁止虚假与智能操纵：** 首页光速云固定 4 档套餐（极速版、量子版、轻量版、147 一次性）、完整品牌页保留 7 档、15 家商业推荐顺序固定；禁止智能推荐、自动改序、虚构在线节点数、虚构测速排名、虚构评分或倒计时。
3. **本地配置隐私零泄露：** `/config/` 本地 YAML 检查工具全浏览器端运行，限制文件体积、嵌套深度与 alias 扩展，默认脱敏 `password` / `uuid` / `token` / `secret` 与私人地址，绝不写入 URL 参数、日志或搜索索引。
4. **索引与发布控制：** 生产默认配置 `indexable: true`（`process.env.INDEXABLE !== 'false'`，公开页输出 `index, follow`、`Allow: /` 与 `143` URL Sitemap；`/search/` 与 `404.html` 始终锁定 `noindex, nofollow`），支持通过 `INDEXABLE=false` 随时切换为暂存锁定状态。

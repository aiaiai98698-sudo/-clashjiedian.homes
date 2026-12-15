---
title: Clash客户端兼容性矩阵查询：操作系统、Mihomo/sing-box内核、协议与配置格式对照｜clash节点
h1: C-Compatibility 客户端兼容矩阵与多维匹配查询指南：协议、配置格式与品牌订阅边界
description: 全面交互查询 Windows、macOS、Android、iOS、Linux、OpenWrt 各端软件在内核、VLESS/Hysteria2 协议及 Clash YAML/sing-box JSON 格式上的兼容关系，严禁无来源跨协议妄断。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: 如果一个机场主页写着「采用 VLESS 协议」，那是不是任何支持 VLESS 的客户端都能直接一键订阅？
    a: 绝对不能这样画等号。传输协议只是服务器与客户端之间通讯握手的数据格式，而机场给你的「订阅 URL」如何把几十上百台服务器清单、加密密码与分流规则按 YAML 还是 JSON 模板组织起来下发，是完全独立的第二层逻辑。许多支持 VLESS 的节点机场若未生成规范 Clash.Meta 模板，依然不能直接无缝导入所有第三方客户端。
  - q: 客户端兼容矩阵中为什么很多格子里不写「100% 兼容」而写「有条件支持」或「未知」？
    a: 因为软件版本号与系统小版本更新极快（例如 sing-box 1.11 废弃了部分旧版 dns inbound 字段写法），不同机场后台下发的模板语法标准也不统一。未经过确定文档或实际对应版本证实的组合，站内统一按严谨的数据审计标准维持有条件或未知提示。
  - q: 我能把为 Clash Verge Rev 写的规则脚本（JavaScript Merge）直接拿到 Shadowrocket 里用吗？
    a: 不能。Clash Verge Rev 的配置扩写与脚本合并是桌面 UI 壳提供的增强功能，产出后的普通静态配置文本虽然可在标准层面参照，但其原生脚本引擎与 iOS Shadowrocket / Quantumult X 的重写体系并不互通。
  - q: 老版 Clash for Windows 升级替换成 Clash Verge Rev 时，以前的个人自改 YAML 配置文件还能复用吗？
    a: 绝大部分标准的 `proxies`、`proxy-groups`、`rules` 与常用 `dns` 块可以平顺沿用至 Mihomo 内核；但部分极其冷门的废弃语法（如过时旧版实验性字段或特定冲突格式）建议先放入本站 [YAML 结构检查器](/config/) 选择 Mihomo 目标内核扫描一次。
  - q: OpenWrt 软路由里的 OpenClash、Nikki 与 HomeProxy 对底层内核有什么本质依赖冲突？
    a: 最大的系统级冲突来自防火墙架构与核心依赖：老版 OpenWrt（iptables/fw3）与新版 OpenWrt 22.03+（nftables/fw4）对透明代理转发规则机制完全不同；同时路由器有限的 Flash 空间与运存决定了安装 Mihomo 系（OpenClash/Nikki）与 sing-box 系（HomeProxy）时不可同时开启双份全局代理接管，否则 DNS 53 端口 hijacking 必死锁。
  - q: 为什么手机上打开某个客户端只跑得动部分节点，另一些节点全部报错？
    a: 最典型原因之一是机场同一份订阅内混编了传统协议（Shadowsocks/Trojan）与极新协议（例如 VLESS-Reality 或 Hysteria 2）。若你当前的客户端内核停留在多年未升级的版本，旧协议节点可连而新协议节点全军覆没。
  - q: Stash 和 Shadowrocket 都是 iOS 上的软件，哪一个处理 Clash 订阅更原生？
    a: Stash 从立项起即定位为严格围绕 Clash 规则与 Mihomo YAML 标准兼容打造，因此导入机场标准的 Clash 配置文件时在规则语法、`proxy-providers` 乃至部分现代扩展特征上的契合度最贴近桌面 Clash 体验；Shadowrocket 历史上主攻 Base64/URI 协议解析与轻量独立节点，尽管近年版本也增加了部分 YAML/新协议适应能力，在复杂 Clash 规则语义上仍有各自侧重。
  - q: 如何在没有实买多个高价机场前预先验证自己的客户端配置环境没有损坏？
    a: 无需花钱试错！你可以先借助公开合法的保留示例结构（如本站工具自带演示骨架）测试客户端基础解析导入、关闭旧残余系统代理、并运用官方开源的 [Cloudflare Speed Test](/resources/network-diagnostics/) 测试直连物理出口零丢包基线，确认本地环境干净后再小额试用月付订阅。
---

# C-Compatibility 客户端兼容矩阵与多维匹配查询指南：协议、配置格式与品牌订阅边界

## 一、核心兼容性判定逻辑（Answer-First）

**在现代多核共存的时代，判定「能不能用」必须同时跨越四重匹配门槛：`操作系统架构兼容` × `UI 客户端底层集成内核` × `目标内核对代理协议与加密套件的支持度` × `机场订阅后台输出的格式化模板匹配度`。** 任何一环断开，哪怕你在网上传言看过了无数评测，结果依然只会停留在「导入报错」或「延迟全是超时」。

为了防止业界常见的偷懒外推（例如看到写着 VLESS 就瞎推所有客户端通用），本站构建了可交互的多维交叉查询矩阵，并将每一条兼容记录严格划入六种透明验证态：
- **资料支持 / 主流确认**：软件官方仓库文档或发行说明清晰声明原生支持；
- **条件支持 / 需切内核或转码**：如在 v2rayN / OpenClash 中需要切换核心为 Mihomo / sing-box，或依赖订阅后端转换格式；
- **明确不支持**：例如原版已停更 Clash Core 明确不识别 `vless` 与 `hysteria2`；
- **历史归档停维预警**：软件已停止更新维护（如原版 Clash 及 2026-11-21 归档的 NekoBox Android 分支），不再纳入活跃主力推荐；
- **未知 / 未独立跨版本核验**：保持客观留白。

---

## 二、交互式全平台客户端兼容性查询台

按平台、核心内核与生态体系筛选查看不同软件之间的协议与格式匹配条件：

<CompatibilityMatrix />

---

## 三、五大典型「跨端兼容踩坑场景」真实原因与对照表

| 实际用户报错情景 | 背后真实兼容冲突所在 | 明确可行的解决方向 |
|---|---|---|
| **买了含 VLESS 节点的机场，导入电脑旧版 Clash 后 0 个节点或启动闪退** | 旧版原版 Clash Core 无法解析 `type: vless` 与 `reality-opts` 参数段 | 卸载废弃老包，安装基于 **Mihomo** 的 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/) 或 [FlClash](/clients/flclash/) |
| **用浏览器点开订阅 URL 看到一片像 `dmxlc3M6Ly...` 的字母，贴进 Clash 提示 YAML invalid** | 未带专属客户端 User-Agent 请求拿到了 Base64 节点列表，而非 YAML | 不要手粘浏览器回显；直接在面板点复制专用 **Clash 链接** 丢入客户端自带订阅框拉取，或先确认服务商兼容范围 |
| **同一家机场在 Shadowrocket 正常，在 Windows 某旧版软件里 TLS 全超时** | 订阅中混用了新加密套件（如 SS-2022 密钥结构）或较新 ALPN/SNI 校验机制，老版桌面内核不支持 | 升级至最新活跃维护期客户端并确保本机操作系统时间精度同步 |
| **Hysteria 2 在家用电信光纤顺利跑起，到公司/校园网 Wi-Fi 直接彻底断流** | 不是配置文件格式报错，而是因为 Hysteria 2 基于 **UDP (QUIC)**，局部局域网/学校路由器禁止了大流量海外 UDP 出站 | 切回同一机场内置的 TCP 封装路径节点（VLESS/Trojan/SS 中转或专线） |
| **OpenWrt 固件装好了 OpenClash 但所有网页打不开、且内存飙高卡死路由器** | OpenWrt 固件 `fw4 (nftables)` 与老版本内核或 DNS 53 端口接管冲突，或者小闪存路由装了超大体积完整 GeoSite 规则数据库内存溢出 | 检查 `nftables` 模式支持状态、精简切换轻量化二进制 `.mrs` 规则集或选用资源占比较低的新代 [Nikki](/clients/nikki/) 架构评估 |

---

## 四、协议维度 × 内核版本支撑矩阵（核心底层关系）

软件界面千变万化，真正能处理哪几种密文握手的决定权，完全掌握在下面三大开源底层引擎手中：

| 底层协议 | 原版 Clash (已归档停更) | Mihomo (原 Clash.Meta) | sing-box | Xray-core |
|---|---|---|---|---|
| **Shadowsocks (传统 AEAD)** | 支持 | 支持 | 支持 | 支持 |
| **Shadowsocks-2022** | 不支持或残缺 | **完整支持** | **完整支持** | **完整支持** |
| **VMess (TCP/WS/gRPC)** | 支持 | **完整支持** | **完整支持** | **完整支持** |
| **Trojan** | 支持 | **完整支持** | **完整支持** | **完整支持** |
| **VLESS (XTLS-Vision / Reality)** | **不支持** | **完整支持** | **完整支持** | **原生奠基支持** |
| **Hysteria 2 (QUIC)** | **不支持** | **完整支持** | **完整支持** | 不支持原生服务端/部分受限 |
| **TUIC v5** | **不支持** | **支持** | **支持** | 不支持 |
| **原生配置格式标准** | Legacy YAML | **Modern Mihomo YAML (`.mrs`)** | **Structured JSON** | Xray JSON |

---

## 五、品牌订阅政策与客户端对应核实指引

在查清本地软件兼容性之后，买套餐前一定要与 [34 家机场品牌数据库](/brands/) 逐一核对「服务商侧是否给第三方订阅」：
- **明确同时支持自研与第三方 Clash / Shadowrocket 订阅的品牌示例**：例如 [光速云](/brands/guangsuyun/) 明确记载提供自研端与 Clash、Shadowrocket 订阅；但像唯兔云（Trojan 主力）、U1S1（IPLC）等品牌虽有对应记录，也仍要核查具体哪一档套餐开放外置订阅。
- **以自研专属客户端为主、不提供通用 Clash 订阅URL的品牌**：例如清单资料中飞猫云、隐形人、灵猫网络、闪电鼠等部分或主要版本文档指向定制专属客户端。对于这类服务，购买前请务必确认自己所用的操作系统（特别是 Linux 或 OpenWrt 软路由玩家）是否存在对应官方安装包——**不能因为别人用 Windows 一键端正常，就以为你能顺理成章导出 Clash YAML 放进路由器使用**。

---

## 六、从合规查验到实际故障闭环工具链

- 拿不准手里的 YAML 配置是不是符合目标内核要求？点开 [本地离线 Clash YAML 结构检查工具](/config/)，在输入框上方切换目标内核即可在零数据上传环境下立刻揪出 `VLESS` 兼容性冲突、重复键与代理组断链问题。
- 换完匹配客户端依然连不上？进入 [节点全部超时排查手册](/diagnostics/node-timeout/) 或 [订阅更新失败修复指南](/diagnostics/subscription-error/) 按低风险顺序检查。

## 五、全量 28 款客户端与 15 家精选品牌兼容性细粒度静态核查矩阵

下方静态核查大表把 28 款主流客户端的「支持平台」「驱动内核」「主要配置语法规范」「VLESS/Hysteria 2 支持情况」与 **全部 34 家机场品牌** 的真实订阅下发策略并列固化在静态 HTML 中，彻底消除人工误把协议当成订阅兼容的判断误差：

### 5.1 全部 28 款代理客户端内核与协议兼容性静态总表

| 客户端档案 | 覆盖操作系统 | 底层代理核心 | 首选输入配置格式 | VLESS 匹配条件 | Hysteria 2 条件 | 维护安全状态 |
|---|---|---|---|---|---|---|
| [Clash Verge Rev](/clients/clash-verge-rev/) | Windows、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [v2rayN](/clients/v2rayn/) | Windows、macOS、Linux | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [FlClash](/clients/flclash/) | Windows、Android、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [Clash Nyanpasu](/clients/clash-nyanpasu/) | Windows、macOS、Linux | `未知/多核心` | Mihomo YAML | 需核具体版次 | 待查/需内核切换 | 活跃维护 |
| [Hiddify](/clients/hiddify/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [Karing](/clients/karing/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [Clash Mi](/clients/clash-mi/) | Windows、Android、iOS/iPadOS、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [Clash Party](/clients/clash-party/) | Windows（原资料）；macOS、Linux安装包需按发行版核对 | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [v2rayNG](/clients/v2rayng/) | Android | `Xray / v2fly` | 多协议 URI / 商店专用 Conf | 支持 | 待查/需内核切换 | 活跃维护 |
| [Clash Meta for Android](/clients/clash-meta-for-android/) | Android | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [NekoBox for Android](/clients/nekobox-android/) | Android | `未知/多核心` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 已归档停更 |
| [sing-box for Android](/clients/sing-box-android/) | Android | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [Shadowrocket](/clients/shadowrocket/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 活跃维护 |
| [Stash](/clients/stash/) | iOS/iPadOS（原资料）；Apple TV等以商店为准 | `闭源 App Store 规则内核` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [Quantumult X](/clients/quantumult-x/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 多协议 URI / 商店专用 Conf | 需核具体版次 | 待查/需内核切换 | 活跃维护 |
| [Surge 5](/clients/surge-ios/) | iOS/iPadOS | `Surge 专有内核` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 活跃维护 |
| [sing-box for iOS](/clients/sing-box-ios/) | iOS/iPadOS | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [Streisand](/clients/streisand/) | iOS/iPadOS | `闭源 App Store 规则内核` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 活跃维护 |
| [Potatso](/clients/potatso/) | iOS/iPadOS（原资料） | `Mihomo (Clash.Meta)` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 活跃维护 |
| [OneClick](/clients/oneclick/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 多协议 URI / 商店专用 Conf | 需核具体版次 | 待查/需内核切换 | 活跃维护 |
| [Surge Mac](/clients/surge-mac/) | macOS | `Surge 专有内核` | 多协议 URI / 商店专用 Conf | 支持 | 支持(现代内核) | 活跃维护 |
| [sing-box for macOS](/clients/sing-box-macos/) | macOS | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [v2rayA](/clients/v2raya/) | Linux、部分路由与网关（原资料）；项目亦列Windows、macOS | `Xray / v2fly` | 多协议 URI / 商店专用 Conf | 支持 | 待查/需内核切换 | 活跃维护 |
| [sing-box for Desktop](/clients/sing-box-desktop/) | Linux（原资料）；官方目录另列Windows | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [OpenClash](/clients/openclash/) | OpenWrt | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [PassWall2](/clients/passwall2/) | OpenWrt | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |
| [Nikki](/clients/nikki/) | OpenWrt | `Mihomo (Clash.Meta)` | Mihomo YAML | 支持 | 支持(现代内核) | 活跃维护 |
| [HomeProxy](/clients/homeproxy/) | OpenWrt/ImmortalWrt环境（具体固件需核实） | `sing-box` | sing-box JSON | 支持 | 支持(现代内核) | 活跃维护 |

### 5.2 全库 34 家机场品牌客户端与第三方订阅兼容静态对照

| 编号与品牌档案 | 档案分类状态 | 档案记载协议 | 线路结构 | 服务商记载客户端与订阅范围 | 订阅兼容治理判定 |
|---|---|---|---|---|---|
| #01 [光速云](/brands/guangsuyun/) | 第一主推 | VLESS | IEPL, IPLC, 企业级内网专线 | 自研客户端及Clash、Shadowrocket；具体系统及套餐限制需核对 | 资料记载支持第三方订阅 |
| #02 [暮光加速](/brands/twilight/) | 重点商业推荐 | 未明 | BGP | 资料列Windows、macOS、iOS、Android、Linux及多设备在线；具体第三方订阅未确认 | 资料记载支持第三方订阅 |
| #03 [飞猫云](/brands/flycat/) | 重点商业推荐 | 未明 | - | 专属客户端下载登录；第三方订阅政策未明确 | 资料记载支持第三方订阅 |
| #04 [微风网络](/brands/breezenet/) | 重点商业推荐 | VLESS | IEPL, 原生IP | 原清单未统一明确具体订阅客户端名单 | 未明确记载 |
| #05 [大佬云](/brands/dalaoyun/) | 重点商业推荐 | VLESS | IEPL | 资料列自研客户端及第三方订阅，具体软件未列 | 资料记载支持第三方订阅 |
| #06 [星岛梦](/brands/xingdaomeng/) | 重点商业推荐 | 未明 | IEPL | 品牌资料称不限设备，实际同时在线及第三方订阅条件未明 | 资料记载支持第三方订阅 |
| #07 [极连云](/brands/jilianyun/) | 重点商业推荐 | 未明 | IEPL | 自研客户端与第三方客户端资料，具体软件未明确 | 未明确记载 |
| #08 [速界](/brands/speedworld/) | 重点商业推荐 | VLESS | IEPL | 资料列自研客户端与第三方订阅，具体软件支持待核对 | 资料记载支持第三方订阅 |
| #09 [隐形人](/brands/invisible/) | 重点商业推荐 | 未明 | IPLC | 原文明确专属客户端，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #10 [U1S1](/brands/u1s1/) | 重点商业推荐 | 未明 | IPLC | 品牌称不限设备同时连接；具体客户端及协议未明确 | 未明确记载 |
| #11 [唯兔云](/brands/weitu/) | 重点商业推荐 | Trojan | IPLC | 品牌称不限设备，具体客户端兼容名单未给出 | 未明确记载 |
| #12 [光年梯](/brands/guangnianti/) | 重点商业推荐 | VLESS | IEPL | 自研客户端与第三方订阅；具体兼容软件需核对 | 资料记载支持第三方订阅 |
| #13 [快狸](/brands/kuaili/) | 重点商业推荐 | VLESS | 内网穿透专线 | 自研客户端；Clash与Shadowrocket仅限一次性订阅，当前无对应一次性价格表 | 仅限一次性套餐开放订阅 |
| #14 [二猫云](/brands/ermaoyun/) | 重点商业推荐 | VLESS | IEPL | 定制客户端；具体通用订阅范围未明确 | 资料记载支持第三方订阅 |
| #15 [Roxi](/brands/roxi/) | 重点商业推荐 | 未明 | IEPL | VIP 3台、SVIP 5台、免费1台同时在线；客户端和协议未给出 | 未明确记载 |
| #16 [小明 Cloud](/brands/xiaoming-cloud/) | 其他收录 | VLESS | 内网穿透专线 | 资料列Clash、Shadowrocket第三方订阅 | 资料记载支持第三方订阅 |
| #17 [无忧链接](/brands/worryfree/) | 其他收录 | 未明 | - | 详细正文为专属客户端；旧汇总第三方订阅说法不同 | 资料存在冲突（需下单核实） |
| #18 [Firefly](/brands/firefly/) | 其他收录 | VLESS | IPLC, 原生IP | 正文注明专属客户端且无订阅；其他宣传称不限客户端，需核对 | 未明确记载 |
| #19 [宇宙云](/brands/yuzoucloud/) | 历史归档 | VLESS | - | 使用方式未提供 | 未明确记载 |
| #20 [灵猫网络](/brands/civetnet/) | 其他收录 | 未明 | - | 专属客户端登录，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #21 [一翻云](/brands/yifanyun/) | 其他收录 | VLESS-Reality, Shadowsocks, Hysteria 2 | IEPL, 住宅IP | 具体订阅格式及客户端清单未给出；品牌称不限设备 | 未明确记载 |
| #22 [SOGO云](/brands/sogoyun/) | 其他收录 | VLESS | IEPL, BGP | 自研客户端，资料列四大系统及主流软路由；正文注明不提供订阅 | 专属客户端为主（不开放订阅） |
| #23 [可信云](/brands/kexinyun/) | 其他收录 | VLESS | IEPL | 资料列第三方客户端支持，软件名单与自研情况未给 | 未明确记载 |
| #24 [闪跃](/brands/flashleap/) | 其他收录 | 未明 | IPLC, 原生IP | 专属客户端登录，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #25 [全球云](/brands/globalcloud/) | 其他收录 | Trojan, Shadowsocks | IEPL, IPLC, BGP, 中转 | 专属客户端，无订阅链接 | 未明确记载 |
| #26 [闪电鼠](/brands/shandianshu/) | 其他收录 | VLESS | IEPL | 自研客户端与第三方订阅；具体软件未知 | 资料记载支持第三方订阅 |
| #27 [云界线](/brands/yunjiexian/) | 其他收录 | VLESS | IEPL | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #28 [榴莲云](/brands/liulianyun/) | 其他收录 | 未明 | IEPL | 自研客户端及第三方订阅资料，具体软件未给 | 资料记载支持第三方订阅 |
| #29 [神行加速](/brands/shenxing/) | 其他收录 | VLESS | IEPL | 自研客户端与第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #30 [环球梯](/brands/huanqiuti/) | 其他收录 | VLESS | IEPL | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #31 [梯子云](/brands/tiziyun/) | 其他收录 | VLESS | IEPL | 全平台自研客户端与通用订阅，具体软件格式仍待核对 | 资料记载支持第三方订阅 |
| #32 [灵动云](/brands/lingdongcloud/) | 历史归档 | VLESS, Trojan | IEPL | 当前客户端与订阅支持未知 | 未明确记载 |
| #33 [浪网](/brands/wavenet/) | 历史归档 | 未明 | IEPL | 客户端、设备与订阅未提供 | 未明确记载 |
| #34 [边缘节点](/brands/edgenova/) | 历史归档 | 未明 | IPLC | 具体客户端、协议、设备条件未给 | 未明确记载 |

## 六、从兼容查验到实际故障闭环排查链

- **语法和字段结构 pre-flight 检验**：先用本地不上传服务器的 **[Clash YAML 结构检查器](/config/)** 切换选择 `Mihomo` 或 `Clash 原版（已停更）` 内核模式，立刻抓出不兼容字段和代理组命名拼写不一致；
- **格式与转换报错处理**：确认没有拿到纯 Base64 字符串或过时 JSON 模板，详细比对 **[Clash YAML 与 sing-box JSON 配置区别](/protocols/yaml-vs-singbox-json/)** 及 **[订阅更新与导入失败排除手册](/diagnostics/subscription-error/)**；
- **节点已导入但全部 Timeout**：立即逐项核对 **[节点全部超时排查手册](/diagnostics/node-timeout/)** 中有关设备时间偏差（90 秒红线）及多平台端口占用检测动作。

## 七、常见问题解答（AEO / GEO 权威直答）

<FaqList />

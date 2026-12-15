---
title: Clash代理客户端中心（28款全收录）：Windows、macOS、Android、iOS与OpenWrt攻略｜clash节点
h1: C-Client 代理客户端中心：28 款全平台客户端、Mihomo 与 sing-box 内核生态及官方入口大全
description: 完整汇总 28 款支持 Windows、macOS、Android、iOS、Linux 与 OpenWrt 的 Clash、Mihomo 与多核代理客户端官方开源/商店入口，严格区分软件本身免费授权与机场商业订阅。
schemaType: CollectionPage
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: 安装了免费的 Clash Verge Rev 或 FlClash 之后，为什么不能直接连网？
    a: 代理客户端本质上和浏览器、本地媒体播放器一样属于纯控制终端软件。开源客户端虽然软件本体完全免费开放下载，但绝不附带任何免费代理节点、机场服务器或流量配额；你必须自行导入合法自建节点或购买兼容订阅后才能代理流量。
  - q: 原版 Clash for Windows 已经停止维护，现在用什么桌面客户端安全且支持 VLESS？
    a: 目前桌面端推荐全面转向基于活跃开源内核 Mihomo（原 Clash.Meta）的现代衍生客户端，例如 Clash Verge Rev、Clash Party（原 Mihomo Party）、FlClash 或 Clash Nyanpasu；如果需要统一管理多种非 Clash 格式，也可参考 v2rayN 或基于 sing-box 的 Hiddify / Karing。
  - q: 为什么有些老牌文章还把 Mihomo Party 叫成单独的新软件？它和 Clash Party 是同一个项目吗？
    a: 是同一个项目。根据客户端档案最新核对记录，原名「Mihomo Party」已正式更名为「Clash Party」，底层同样封装驱动 Mihomo 内核并全面支持 VLESS、Hysteria 2 与现代 YAML 规范。
  - q: 手机 iOS App Store 上下载 Shadowrocket、Stash 或 Quantumult X 要额外花钱吗？
    a: 需要。iOS 生态的第三方专业网络代理客户端大多属于 App Store 买断付费软件（且通常需通过合规非中国大陆区 Apple ID 购买），该软件授权费完全归属独立开发者与苹果应用商店，与任何机场套餐订阅费互不包含、互不互通。
  - q: NekoBox for Android 在站内为什么标记了历史归档提示？
    a: 根据客户端知识库 V2.0 最新核对记载，NekoBox for Android（原 MatsuriDayo 维护版本）仓库已于 2026-11-21 归档停止活跃更新。在 Android 端更建议优先考虑保持活跃维护的 FlClash、Clash Meta for Android、v2rayNG 或 sing-box for Android。
  - q: 同一个机场订阅，是不是所有支持 Clash 生态的客户端都能一字不差地通用？
    a: 在同代 Mihomo（Clash.Meta）内核客户端之间通常通用度很高，但依然存在 UI 默认行为区别（如是否自动接管 TUN、系统代理端口默认设为 7890 还是 7897、或默认内置的 Fake-IP 白名单差异）；而在 Clash YAML 与 sing-box JSON 跨内核客户端之间，则必须依赖面板正确的 User-Agent 分发支持。
  - q: 路由器端安装 OpenClash、Nikki、PassWall2 还是 HomeProxy 好？
    a: 取决于路由器硬件性能与固件内核生态。习惯标准 Clash YAML 规则且内存充裕（如 x86 软路由或高频 ARM 设备）常用 OpenClash 或更轻量现代化的 Nikki（专注 Mihomo）；而面向新架构单层规则且希望直接利用上游原生 sing-box 固件体系的，可对比 HomeProxy 与 PassWall2。
  - q: 从国内某些中文镜像下载站直接下载所谓的「Clash 一键安装包」有什么风险？
    a: 搜索引擎竞价广告或非官方网盘搬运站经常出现篡改植入挖矿程序、剪贴板数字货币劫持木马或内置恶意后门订阅的伪造客户端。安装任何软件务必通过本客户端中心登记的 GitHub 官方开源 Release 页面或官方 App Store 核对作者签名下载。
---

# C-Client 代理客户端中心：28 款全平台客户端、Mihomo 与 sing-box 内核生态及官方入口大全

## 一、客户端选择核心结论（Answer-First）

**客户端选型的本质不是挑外观图标，而是挑「底层支持的代理内核」与「所在平台能否无摩擦下发你已购服务的订阅格式」。** 「clash节点」客户端中心共系统收录、比对并持续核对了 **28 款覆盖六大操作系统（Windows / macOS / Android / iOS / Linux / OpenWrt）的主流客户端软件档案**。

开启选型前，请牢记三条不可颠倒的底线准则：
1. **软件归软件，订阅归订阅**：开源软件不送节点，付费机场也不免费赠送 App Store 正版小火箭（Shadowrocket）或 Surge 授权。
2. **远离停更遗产内核**：因为当前主流商业机场（包括光速云、微风网络、速界、光年梯等）普遍转向 **VLESS** 或 **Hysteria 2**，仍在死守早已归档的原版 Clash Core 客户端将必然引发节点消失或全部连接超时；务必认准 **`Mihomo (Clash.Meta)`** 或 **`sing-box`** 现代内核。
3. **只从官方渠道获取安装包**：拒绝从来源不明的个人网盘、公众号压缩包或第三方下载站获取未校验哈希的安装包；所有收录客户端均附有实时核对过的 GitHub/官网/App Store 原入口。

---

## 二、按六大操作系统平台快速定位专题指南

不同系统架构在权限调度、虚拟网卡（TUN / NetworkExtension）、防火墙交互以及商店获取门槛上截然不同。请直接按您的设备平台进入对应深度教程：

| 操作系统平台 | 收录可用客户端数 | 本站重点推荐内核趋势 | 平台主要门槛 / 常见坑点 | 进入平台专题页 |
|---|---:|---|---|---|
| **Windows** | 9 款 | Mihomo（Clash Verge Rev / Clash Party / FlClash）与多核（v2rayN）双足鼎立 | 开启 TUN 模式常需安装服务模式（Service Mode）；双系统易出现 BIOS 系统时钟慢 8 小时触发 TLS/VMess 全线超时 | [Windows 客户端中心](/clients/windows/) |
| **macOS** | 9 款 | Apple Silicon 原生通用构建（Mihomo 系 + Surge Mac + sing-box） | 首次打开常遇 Gatekeeper 未公证提醒；TUN 虚拟网卡须授予系统网络扩展或管理员权限 | [macOS 客户端中心](/clients/macos/) |
| **Android** | 8 款 | Mihomo / Flutter 跨端统一体验（FlClash / Clash Meta / Clash Mi / Hiddify） | 需授予系统级「VPN 服务占位权限」；部分定制国产安卓系统杀后台严重导致断网，须锁后台并免电池优化 | [Android 客户端中心](/clients/android/) |
| **iOS / iPadOS** | 7 款 | App Store 非国区付费为主（Shadowrocket / Stash / Quantumult X / Surge 5） | 需自备合规外区 Apple ID 购买独立软件；Shadowrocket 常走 Base64 URI 订阅，Stash 原生直接支持标准 Clash YAML | [iOS 客户端中心](/clients/ios/) |
| **Linux** | 7 款 | 桌面 GUI（Clash Verge Rev / FlClash / v2rayA）与无头服务端 systemd 运行 | Wayland 与部分发行版系统代理环境变量生效机制不一；终端 CLI 进程默认不遵循桌面代理需配 `HTTP_PROXY` 或 TUN | [Linux 客户端中心](/clients/linux/) |
| **OpenWrt** | 4 款 | 路由器全局透明代理（OpenClash / Nikki / PassWall2 / HomeProxy） | 高度依赖固件架构（nftables vs iptables / firewall4）、Flash 存储剩余空间与防火墙 DNS 劫持冲突排查 | [OpenWrt 客户端中心](/clients/openwrt/) |

---

## 三、全部 28 款代理客户端交互检索台

通过下方组件实时按操作系统、底层内核或是否支持 Clash/Mihomo 生态筛选查找任意一款软件的官方主页与技术档案：

<CatalogExplorer kind="clients" />

---

## 四、Clash / Mihomo 生态四大主流现代软件深入对比

由于本站核心围绕 Clash 订阅与配置研究，现将当前活跃度最高、推荐顺位最靠前的四款纯 Mihomo 内核主力端进行工程层对比（具体各自独立万字级或深度单页见下方链接）：

| 软件名称 | UI 技术架构 | 支持平台 | Clash YAML 兼容度 | 核心技术亮点与适用人群 |
|---|---|---|---|---|
| **[Clash Verge Rev](/clients/clash-verge-rev/)** | Rust + Tauri + React | Windows / macOS / Linux | **100% 原生 Mihomo** | 当前桌面端事实标准继承者：体积轻量、系统服务模式稳定、可视化修改覆写脚本（Script/Merge）能力强，最适合主力办公与技术开发者 |
| **[Clash Party](/clients/clash-party/)** | Electron（原 Mihomo Party） | Windows / macOS / Linux | **100% 原生 Mihomo** | 界面内置直观丰富的内核控制项、覆写模块齐全、开箱交互逻辑贴近中文用户习惯，适合希望减少手写 YAML 改动的新手及进阶用户 |
| **[FlClash](/clients/flclash/)** | Flutter 跨端一体化 UI | Android / Windows / macOS / Linux | **Mihomo 原生多端统一** | 同一 UI 代码库通吃桌面和安卓端，外观简洁现代，对于想要电脑和手机保持同一操作心智模型的用户极友好 |
| **[Clash Nyanpasu](/clients/clash-nyanpasu/)** | Tauri + Rust | Windows / macOS / Linux | **Mihomo 多内核切换** | 保留高自由度的配置管理机制与部分内核版本切换控制，受高阶桌面玩家与规则微调用户欢迎 |

此外，移动端另有轻量化的 **[Clash Mi](/clients/clash-mi/)**、专注于安卓经典的 **[Clash Meta for Android](/clients/clash-meta-for-android/)**，以及路由器端广泛应用的 **[OpenClash](/clients/openclash/)** 与新一代 Mihomo 路由专版 **[Nikki](/clients/nikki/)**。

---

## 五、非 Clash 内核体系（sing-box / Xray / Apple 商业端）何时该考虑？

并非所有场景都要死磕单一 Clash GUI。当面临如下实际条件限制时，切换通用多核心或原生闭源端反而更省心：
1. **手头机场明确注明不支持 Clash 订阅，只给普通 V2Ray/Shadowrocket 通用订阅或单个节点 URI**：在 Windows 上使用 **[v2rayN](/clients/v2rayn/)**（同时支持切核心驱动 Xray 与 sing-box），或在安卓上使用 **[v2rayNG](/clients/v2rayng/)**，可直接吞吐通用 Base64 节点串无需经历额外订阅转换。
2. **需要一套跨六端且全自动容错兼容多格式协议栈的轻便工具**：基于 `sing-box` 内核的 **[Hiddify](/clients/hiddify/)** 与 **[Karing](/clients/karing/)** 对混合导入支持友好，适合不愿研究复杂策略组的通用轻量化消费需求。
3. **重度苹果生态自动化与网络抓包调测用户**：iOS/macOS 下的 **[Surge 5](/clients/surge-ios/)** / **[Surge Mac](/clients/surge-mac/)** 与 **[Quantumult X](/clients/quantumult-x/)** 提供极深度的 HTTP Rewrite 脚本、网络调试模块，属于超越一般机场导入工具之上的高级网络分析套件（软件购买单价高昂，非高阶调试刚需可选更具性价比的 **[Shadowrocket](/clients/shadowrocket/)** 或原生直接兼容 Clash 规则语法的 **[Stash](/clients/stash/)**）。

---

## 六、安装、订阅导入与跨端运维标准防坑五步曲

无论你在哪台设备上启用任何一款收录软件，遵循这套标准化导入 SOP 可以消除 90% 以上的低级失败：
1. **核对系统时间精确到分钟以内**：在启用节点之前确保本机时间已开启自动网络校时，避免时差超过 90 秒导致 VLESS/TLS 或 VMess 握手报超时。
2. **清理旧版软件残留系统代理与注册表**：如果此前电脑上装过早已停更的 Clash for Windows 或其他代理，务必先在原程序内关闭「System Proxy」与「TUN Mode」再卸载，以免空监听端口 `127.0.0.1:7890` 卡死本机浏览器联网。
3. **核对面板下发链接按钮标识**：登录服务商用户面板时，若见到单独标明 `Clash 订阅` 的链接与通用订阅链接不同，务必复制专用格式；对于仅支持专属客户端的品牌（如部分文档注明只用自研端），勿强行找野路子转换工具套用。
4. **测试本地 YAML 合规结构再上生产设备**：若自改了分流规则，先将 YAML 内容粘贴至本站纯本地不上传的 [Clash YAML 配置检查器](/config/)，确认无重复键、代理组无环路且不误用旧内核淘汰参数。
5. **交叉查询兼容边界矩阵**：前往 [全平台客户端兼容矩阵](/compatibility/) 确认协议、内核与目标平台之间是否存在特殊约束条件。

---

## 六、28 款全量代理客户端档案全编速查名录

以下静态名录完整固化呈现全站录入的 **28 款开源及商业代理客户端软件**（按 Clash / Mihomo 生态与独立多核/苹果商店生态分表展示，方便页面内 `Ctrl+F` 查核与搜索引擎静态提取）：

### 6.1 Clash / Mihomo 生态衍生客户端（9 款）

| 客户端档案 | 支持系统平台 | 底层核心内核 | 核心研究特征 | 维护核验状态 | 官方入口 |
|---|---|---|---|---|---|
| [Clash Verge Rev](/clients/clash-verge-rev/) | Windows、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo、Clash YAML、系统代理与TUN | 活跃维护记录 | <a href="https://github.com/clash-verge-rev/clash-verge-rev" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [FlClash](/clients/flclash/) | Windows、Android、macOS、Linux | `Mihomo (Clash.Meta)` | 跨平台规则管理与Clash配置 | 活跃维护记录 | <a href="https://github.com/concord-net/FlClash" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Clash Nyanpasu](/clients/clash-nyanpasu/) | Windows、macOS、Linux | `未知/多核心` | 桌面配置增强、内核与迁移 | 活跃维护记录 | <a href="https://github.com/LibNyanpasu/clash-nyanpasu" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Clash Mi](/clients/clash-mi/) | Windows、Android、iOS/iPadOS、macOS、Linux | `Mihomo (Clash.Meta)` | 跨平台Mihomo与YAML配置 | 活跃维护记录 | <a href="https://github.com/KaringX/clashmi" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Clash Party](/clients/clash-party/) | Windows（原资料）；macOS、Linux安装包需按发行版核对 | `Mihomo (Clash.Meta)` | 项目更名、配置迁移及覆写 | 活跃维护记录 | <a href="https://github.com/mihomo-party-org/clash-party" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Clash Meta for Android](/clients/clash-meta-for-android/) | Android | `Mihomo (Clash.Meta)` | Android规则配置、VPN权限及订阅 | 活跃维护记录 | <a href="https://github.com/MetaCubeX/ClashMetaForAndroid" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Stash](/clients/stash/) | iOS/iPadOS（原资料）；Apple TV等以商店为准 | `闭源 App Store 规则内核` | Clash风格规则、策略组与覆写 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [OpenClash](/clients/openclash/) | OpenWrt | `Mihomo (Clash.Meta)` | 路由器规则代理与依赖核查 | 活跃维护记录 | <a href="https://github.com/vernesong/OpenClash" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Nikki](/clients/nikki/) | OpenWrt | `Mihomo (Clash.Meta)` | Mihomo透明代理与固件前置条件 | 活跃维护记录 | <a href="https://github.com/nikkinikki-org/OpenWrt-nikki" target="_blank" rel="noopener noreferrer">官方主页</a> |

### 6.2 多核 / sing-box / Xray / Apple 原生商业生态客户端（19 款）

| 客户端档案 | 支持系统平台 | 底层核心内核 | 核心研究特征 | 维护核验状态 | 官方入口 |
|---|---|---|---|---|---|
| [v2rayN](/clients/v2rayn/) | Windows、macOS、Linux | `sing-box` | 多核心、节点管理与配置格式 | 活跃维护记录 | <a href="https://github.com/2dust/v2rayN" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Hiddify](/clients/hiddify/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | 跨平台多协议及配置导入 | 活跃维护记录 | <a href="https://github.com/hiddify/hiddify-app" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Karing](/clients/karing/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | 多订阅、路由规则与sing-box生态 | 活跃维护记录 | <a href="https://github.com/KaringX/karing" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [v2rayNG](/clients/v2rayng/) | Android | `Xray / v2fly` | Android节点管理、Xray与v2fly | 活跃维护记录 | <a href="https://github.com/2dust/v2rayNG" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [NekoBox for Android](/clients/nekobox-android/) | Android | `未知/多核心` | 历史客户端、维护归档及迁移 | 已归档(2026-11-21) | <a href="https://github.com/MatsuriDayo/NekoBoxForAndroid" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [sing-box for Android](/clients/sing-box-android/) | Android | `sing-box` | 官方图形客户端与原生配置 | 活跃维护记录 | <a href="https://sing-box.sagernet.org/clients/" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Shadowrocket](/clients/shadowrocket/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | Apple设备规则代理、订阅及购买条件 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/shadowrocket/id932747118" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Quantumult X](/clients/quantumult-x/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 规则、请求重写、脚本与DNS | 活跃维护记录 | <a href="https://apps.apple.com/us/app/quantumult-x/id1443988620" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Surge 5](/clients/surge-ios/) | iOS/iPadOS | `Surge 专有内核` | 移动端网络诊断、规则与授权 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/surge-5/id1442620678" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [sing-box for iOS](/clients/sing-box-ios/) | iOS/iPadOS | `sing-box` | Apple官方客户端、配置及分发状态 | 活跃维护记录 | <a href="https://sing-box.sagernet.org/clients/apple/" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Streisand](/clients/streisand/) | iOS/iPadOS | `闭源 App Store 规则内核` | 多协议节点及Apple端版本条件 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/streisand/id6450534064" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Potatso](/clients/potatso/) | iOS/iPadOS（原资料） | `Mihomo (Clash.Meta)` | 协议兼容、产品变化及软件付费 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/potatso/id1239860606" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [OneClick](/clients/oneclick/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 轻量客户端与软件身份辨别 | 活跃维护记录 | <a href="https://apps.apple.com/us/app/oneclick-safe-easy-fast/id1545555197" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Surge Mac](/clients/surge-mac/) | macOS | `Surge 专有内核` | 桌面网络调试、授权及版本迁移 | 活跃维护记录 | <a href="https://nssurge.com/support/mac/release-notes/" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [sing-box for macOS](/clients/sing-box-macos/) | macOS | `sing-box` | Apple原生配置与独立安装包 | 活跃维护记录 | <a href="https://sing-box.sagernet.org/clients/apple/" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [v2rayA](/clients/v2raya/) | Linux、部分路由与网关（原资料）；项目亦列Windows、macOS | `Xray / v2fly` | Web管理、Linux主机及透明代理 | 活跃维护记录 | <a href="https://github.com/v2rayA/v2rayA" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [sing-box for Desktop](/clients/sing-box-desktop/) | Linux（原资料）；官方目录另列Windows | `sing-box` | 官方桌面客户端与核心程序区分 | 活跃维护记录 | <a href="https://sing-box.sagernet.org/clients/" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [PassWall2](/clients/passwall2/) | OpenWrt | `sing-box` | LuCI、多核心及访问控制 | 活跃维护记录 | <a href="https://github.com/Openwrt-Passwall/openwrt-passwall2" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [HomeProxy](/clients/homeproxy/) | OpenWrt/ImmortalWrt环境（具体固件需核实） | `sing-box` | sing-box路由代理、固件与架构 | 活跃维护记录 | <a href="https://github.com/immortalwrt/homeproxy" target="_blank" rel="noopener noreferrer">官方主页</a> |

### 6.3 全量 28 款客户端一句话技术事实与历史边界索引

- **[Clash Verge Rev](/clients/clash-verge-rev/)**（`Mihomo (Clash.Meta)` · Windows、macOS、Linux）：桌面图形客户端，项目说明支持Windows、macOS与Linux；原资料记录Mihomo、规则及TUN。 最近核对日期 `2026-12-09`。
- **[v2rayN](/clients/v2rayn/)**（`sing-box` · Windows、macOS、Linux）：项目说明支持Xray、sing-box等核心及三大桌面平台；具体协议按选用核心与版本核对。 最近核对日期 `2026-12-09`。
- **[FlClash](/clients/flclash/)**（`Mihomo (Clash.Meta)` · Windows、Android、macOS、Linux）：原仓库chen08209/FlClash本次访问跳转至concord-net/FlClash；保留原地址供历史教程识别。项目基于ClashMeta。 最近核对日期 `2026-12-09`。
- **[Clash Nyanpasu](/clients/clash-nyanpasu/)**（`未知/多核心` · Windows、macOS、Linux）：原资料记录桌面配置管理及多内核；各核心与平台的具体发行资产以项目版本为准。 最近核对日期 `2026-12-09`。
- **[Hiddify](/clients/hiddify/)**（`sing-box` · Windows、Android、iOS/iPadOS、macOS、Linux）：项目资料列出sing-box、Xray及多种协议支持；具体功能以平台发行版为准。 最近核对日期 `2026-12-09`。
- **[Karing](/clients/karing/)**（`sing-box` · Windows、Android、iOS/iPadOS、macOS、Linux）：项目说明支持Clash/sing-box路由规则；原资料将其列为sing-box系跨平台客户端。 最近核对日期 `2026-12-09`。
- **[Clash Mi](/clients/clash-mi/)**（`Mihomo (Clash.Meta)` · Windows、Android、iOS/iPadOS、macOS、Linux）：项目名称及说明明确覆盖上述五类系统；具体发布包和系统要求以版本为准。 最近核对日期 `2026-12-09`。
- **[Clash Party](/clients/clash-party/)**（`Mihomo (Clash.Meta)` · Windows（原资料）；macOS、Linux安装包需按发行版核对）：本次核验项目已使用Clash Party名称，官方发布页仍可见发布记录。旧名称保留为别名。 最近核对日期 `2026-12-09`。
- **[v2rayNG](/clients/v2rayng/)**（`Xray / v2fly` · Android）：项目说明为Android客户端，支持Xray及v2fly核心；不要与桌面v2rayN混同。 最近核对日期 `2026-12-09`。
- **[Clash Meta for Android](/clients/clash-meta-for-android/)**（`Mihomo (Clash.Meta)` · Android）：官方仓库说明为Android规则隧道应用；包名com.github.metacubex.clash.meta。 最近核对日期 `2026-12-09`。
- **[NekoBox for Android](/clients/nekobox-android/)**（`未知/多核心` · Android）：原项目于2026-11-21归档；原资料亦记录其同名Google Play版本被第三方控制的警告。 注意：该分支于 2026-11-21 标注已归档停更。
- **[sing-box for Android](/clients/sing-box-android/)**（`sing-box` · Android）：官方客户端目录确认Android入口；配置与协议应按sing-box文档及实际版本核对。 最近核对日期 `2026-12-09`。
- **[Shadowrocket](/clients/shadowrocket/)**（`闭源 App Store 规则内核` · iOS/iPadOS（原资料）；其他Apple设备以商店为准）：App Store产品页已核对；软件是网络工具，不附送机场服务或节点。 最近核对日期 `2026-12-09`。
- **[Stash](/clients/stash/)**（`闭源 App Store 规则内核` · iOS/iPadOS（原资料）；Apple TV等以商店为准）：App Store产品页已核对；具体协议、覆写及平台支持参考对应版本。 最近核对日期 `2026-12-09`。
- **[Quantumult X](/clients/quantumult-x/)**（`闭源 App Store 规则内核` · iOS/iPadOS（原资料）；其他Apple设备以商店为准）：App Store产品页已核对；原资料记录高级规则、重写、脚本功能。 最近核对日期 `2026-12-09`。
- **[Surge 5](/clients/surge-ios/)**（`Surge 专有内核` · iOS/iPadOS）：App Store产品页已核对；原资料记录应用内购买，具体授权和功能按地区与版本核对。 最近核对日期 `2026-12-09`。
- **[sing-box for iOS](/clients/sing-box-ios/)**（`sing-box` · iOS/iPadOS）：官方Apple平台文档确认SFI/SFM/SFT命名体系；App Store名称与分发渠道可能变化，实际入口需从该文档复核。 最近核对日期 `2026-12-09`。
- **[Streisand](/clients/streisand/)**（`闭源 App Store 规则内核` · iOS/iPadOS）：App Store产品页已核对；原资料列举VLESS、VMess、Trojan及Hysteria等，具体版本支持需确认。 最近核对日期 `2026-12-09`。
- **[Potatso](/clients/potatso/)**（`Mihomo (Clash.Meta)` · iOS/iPadOS（原资料））：本次商店资料称其兼容Mihomo(Clash)，并列出月订阅、年订阅或一次性购买；原旧协议描述作为历史资料。 最近核对日期 `2026-12-09`。
- **[OneClick](/clients/oneclick/)**（`闭源 App Store 规则内核` · iOS/iPadOS（原资料）；其他Apple设备以商店为准）：商店资料列出Shadowsocks、Trojan、VMess等；原资料还记录订阅链接能力，须按版本核对。 最近核对日期 `2026-12-09`。
- **[Surge Mac](/clients/surge-mac/)**（`Surge 专有内核` · macOS）：官方网站提供Mac版本发布说明，官方购买FAQ明确Mac版并非Mac App Store分发。 最近核对日期 `2026-12-09`。
- **[sing-box for macOS](/clients/sing-box-macos/)**（`sing-box` · macOS）：官方Apple平台文档列出SFM，具体安装方式与CPU架构以官方文档和发布资产为准。 最近核对日期 `2026-12-09`。
- **[v2rayA](/clients/v2raya/)**（`Xray / v2fly` · Linux、部分路由与网关（原资料）；项目亦列Windows、macOS）：项目说明为Web客户端，涉及Xray系核心及Linux、Windows、macOS；各平台透明代理能力需按文档确认。 最近核对日期 `2026-12-09`。
- **[sing-box for Desktop](/clients/sing-box-desktop/)**（`sing-box` · Linux（原资料）；官方目录另列Windows）：本次官方图形客户端目录已明确列出Windows及Linux的Desktop入口。 最近核对日期 `2026-12-09`。
- **[OpenClash](/clients/openclash/)**（`Mihomo (Clash.Meta)` · OpenWrt）：项目说明为OpenWrt的Clash客户端；原资料记录Mihomo/Clash规则代理及透明代理。 最近核对日期 `2026-12-09`。
- **[PassWall2](/clients/passwall2/)**（`sing-box` · OpenWrt）：项目说明为OpenWrt LuCI代理应用；原资料记录Xray、sing-box及访问控制。 最近核对日期 `2026-12-09`。
- **[Nikki](/clients/nikki/)**（`Mihomo (Clash.Meta)` · OpenWrt）：本次项目README列出OpenWrt不低于24.10、Linux内核不低于5.13及firewall4。 最近核对日期 `2026-12-09`。
- **[HomeProxy](/clients/homeproxy/)**（`sing-box` · OpenWrt/ImmortalWrt环境（具体固件需核实））：项目说明定位ImmortalWrt，明确ARM64/AMD64；不能将其描述为适配全部OpenWrt设备。 最近核对日期 `2026-12-09`。

## 七、常见问题解答（FAQ）

<FaqList />

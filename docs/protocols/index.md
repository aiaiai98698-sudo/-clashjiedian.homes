---
title: Clash支持哪些网络协议：VLESS、Trojan、Shadowsocks与Hysteria2对比｜clash节点
h1: 网络代理协议技术百科：VLESS、VMess、Shadowsocks、Trojan 与 Hysteria 2 全景对比
description: 系统对比主流代理加密传输协议架构、客户端内核依赖、延迟与拥塞特点，澄清「协议支持不等于品牌速度与订阅自动兼容」的技术事实。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "VLESS、Trojan、Shadowsocks 和 Hysteria 2 哪一种协议速度绝对最快？"
    a: "没有任何协议本身自带加速带宽魔法。最终测出来的传输速率绝大部分取决于服务器出口带宽总配额、跨境线路通道质量（如普通直连 vs IEPL 专线）和当时同时在线人数；协议只决定极小比例加解密 CPU 损耗以及弱网丢包下的重传效率差异。"
  - q: "为什么在 2026-08-11 实测图鉴里看见很多大机场界面都打印显示 Shadowsocks 协议？"
    a: "当机场核心流量走国内多线入口直接切入 IEPL / IPLC 内网点对点专线穿透时，跨境传输不再经受常规公网特征识别审查，服务商反而看重极轻量低功耗高效率的加密，因此配合专线使用现代规范 Shadowsocks 极其普遍且高性能。"
  - q: "机场简介标着支持 VLESS，为什么我用老版 Clash 导入之后 0 个可用节点？"
    a: "已经归档停更的原版 Clash 内核（如老 Clash for Windows 核心）彻底不认识 VLESS、Hysteria 2 与 TUIC 字段，载入后会自动跳过或触发解析报错。请务必更换为基于现代 Mihomo（原 Clash.Meta）的 Clash Verge Rev、Clash Party、FlClash 或 sing-box 生态客户端。"
  - q: "支持相同协议（比如两家都用 Trojan 或 VLESS）的机场订阅能互相混用吗？"
    a: "不能仅仅根据协议名称推演跨品牌通用性。客户端能不能直接导入，关键在于机场后台模板是否有下发符合特定客户端规格的订阅地址与格式（比如是否仅开放自家专属 App，或者开放 Clash YAML / sing-box JSON 接口）。"
  - q: "为什么同样都是 Hysteria 2 节点，家里宽带能跑满百兆，学校/公司 Wi-Fi 却连不上？"
    a: "Hysteria 2 运行在 UDP/QUIC 协议族上。很多企业防火墙与高校网管策略会直接限速或彻底拦截高频率海外 UDP 端口流量（QoS）；遇到此类环境建议立即切换回基于标准 TCP 443 端口 TLS 封装的 VLESS/Trojan 节点组。"
  - q: "使用 VLESS + TLS 或 VMess 节点，为什么客户端报错提示连接失败和电脑时钟有关？"
    a: "VMess 强制把本地与服务器时间戳纳入动态校验密文体系（允许误差一般严苛锁定在正负 90 秒内）；VLESS 依赖的外层 TLS 证书也有严密起止时间戳检验。双系统切换电脑出现系统慢 8 小时必然导致全部此类节点瞬间全盘失败，对准网络时间即可秒好。"
  - q: "开启客户端里的 skip-cert-verify: true 对所有协议都有风险吗？"
    a: "在依赖 TLS 校验服务器真伪的 Trojan 与 VLESS-TLS 连接中，强制长期写 `skip-cert-verify: true` 等于彻底放弃了检查服务器 HTTPS 证书有效性与域名匹配度，使加密信道在极端遭遇劫持环境下面临中间人冒充监听风险，规范部署环境应当保持 false 关闭跳过。"
  - q: "Shadowsocks-2022 加密算法和传统 AEAD-AES-128-GCM 算法在客户端怎么兼容？"
    a: "Shadowsocks-2022 引入了带有时间防重放和新型 BLAKE3 密钥派生机制的高强度加密名（如 `2022-blake3-aes-128-gcm`），必须由现代 Mihomo / sing-box 内核客户端才能正确建立握手；老版本三年前停更客户端均无法识别这类新 cipher 字段。"
---

# 网络代理协议技术百科：VLESS、VMess、Shadowsocks、Trojan 与 Hysteria 2 全景对比

## 一、核心认知基准（Answer-First）

**代理协议（Protocol）解决的是「数据包如何加密封装以及如何伪装穿透防火墙检测」的问题；它并不决定服务器的跨境传输路线是否为专线，更不能单独决定下载速率上限。**

在本站收录的 34 家机场品牌清单中，各服务商主流采用的代理协议集中在 **VLESS、Trojan、Shadowsocks（含 2022 衍生规范）与 Hysteria 2**。同时需要严格遵守以下事实推导边界：
- **协议相同 ≠ 订阅格式互通**：A 机场和 B 机场都使用 VLESS，并不代表两家一定都提供标准的 Mihomo YAML Clash 订阅链接；
- **新协议 ≠ 零丢包或绝对稳定**：在弱网环境下，协议特化调优只能改善重传效率，无法挽救已经严重超售拥堵的底层主机端口。

---

## 二、五大核心代理协议工程对照表

| 协议名称 | 底层传输主流 | 核心特征与优缺点 | Clash / Mihomo 内核要求 |
|---|---|---|---|
| **[VLESS](/protocols/vless/)** | TCP / TLS / Reality / WebSocket | 无额外冗余头加密开销（依赖外层 TLS/Reality）；可配合 Vision 流控降低二次 TLS 握手特征 | **原版 Clash 不支持**，必须使用 Mihomo (Clash.Meta) 或 sing-box/Xray |
| **Trojan** | TCP + TLS (仿冒 HTTPS) | 早期为模仿正常网站 HTTPS 流量而设计，配置简洁、兼容性覆盖最广 | 原版 Clash 与 Mihomo、Shadowrocket 均广泛兼容 |
| **Shadowsocks** | TCP / UDP 流加密 / AEAD | 结构极其轻量化、移动端耗电与加解密 CPU 开销极低；传统单纯形态抗复杂探测能力较弱，现代多配合跨境中转专线隧道运行 | 几乎全平台历史与现代客户端通用 |
| **VMess** | TCP / WebSocket / TLS | V2Ray 早期核心动态端口/时间同步鉴权协议，强依赖本地与服务器 **时间偏差不超过 90 秒** | 各代主流 Clash 衍生版与 v2rayN 普遍支持 |
| **[Hysteria 2](/protocols/hysteria2/)** | **QUIC (基于 UDP)** + 自定义拥塞控制 | 针对高丢包、高延迟跨国公网劣质链路优化突出，但部分运营商对长期大流量 UDP QoS 限速或阻断敏感 | **原版 Clash 不支持**，需 Mihomo 现代内核或 sing-box |

进一步深度阅读：[Trojan 与 Shadowsocks 的技术与使用场景差异](/protocols/trojan-vs-ss/)。

---

## 三、实际选型中如何看待品牌档案里的协议标注？

1. **搭配 IEPL / IPLC 专线时**：如在跨境加密隧道内完成内网透传，机场常选择加解密极轻的 Shadowsocks 或简洁 Trojan / VLESS 配置，降低终端 CPU 开销。
2. **公网直连或复杂网络穿越环境**：常见侧重配合 VLESS + TLS/Reality 或 Hysteria 2 以提升对复杂链路抖动的适应度。
3. **核实时间同步防踩坑**：无论采用 VLESS+TLS 还是 VMess，若你本地设备（特别是双系统切换时的 Windows）时间慢了超过 2 分钟，节点握手几乎一定会批量报错超时。

<!-- CLUSTER3_ENRICH_START -->

## 三之二、四大主流核心内核与全协议支持总对照表

在动手配置客户端前，务必分清「客户端外壳软件」「底层加密代理内核」与「传输协议」三者的所属关系。以下核心内核数据直接读取自项目标准化 `protocols.json` 注册库：

| 核心内核名称 | 原生读取配置语法 | 支持协议清单 | 维护状态与配置边界注意 |
|---|---|---|---|
| **Mihomo（原 Clash.Meta）** | `Clash YAML` | Shadowsocks, VMess, VLESS, Trojan, Hysteria, Hysteria 2, TUIC, WireGuard, SOCKS5, HTTP | 原 Clash 内核停止维护后，Mihomo 成为桌面与路由器规则客户端的主流延续内核。具体字段（如 dialer-proxy、tfo、reality-opts 等）须依据实际 Mihomo 内核版本核对。 |
| **Clash 原版内核（已停止维护）** | `Clash YAML（旧版字段子集）` | Shadowsocks, VMess, Trojan, SOCKS5, HTTP | 已停止官方维护，原生不支持 VLESS、Hysteria 2 等新协议及 Mihomo 扩展配置字段；导入含 VLESS 的新版 YAML 订阅通常会报错。 |
| **Xray-core** | `Xray JSON / 节点分享 URI` | VLESS, VLESS-Reality, VMess, Trojan, Shadowsocks, SOCKS5 | v2rayN、v2rayNG、v2rayA 等客户端常用核心之一，与 Mihomo YAML 配置格式不同，但同样可处理主流节点协议（视具体客户端导入解析器而定）。 |
| **sing-box 通用代理平台** | `sing-box JSON` | Shadowsocks, VMess, VLESS, Trojan, Hysteria, Hysteria 2, TUIC, ShadowTLS | 采用严格 JSON 配置结构（inbounds / outbounds / route / dns）。官方图形客户端与 Karing、Hiddify 等客户端采用，不支持未经转换的 Clash YAML 覆写脚本。 |

### 3.2.1 传输协议与老旧内核断代对照表

| 协议族 | 常见底层传输承载 | 支持的主流现代核心 | 原版停更 Clash 是否兼容？ | 核心工程限制与误区提示 |
|---|---|---|---|---|
| **VLESS（含 Reality 传输）** | TCP / gRPC / WebSocket / Reality / TLS | Mihomo (1.15+), Xray-core, sing-box | **不支持（必须换现代内核）** | 轻量化无状态验证协议，常与 TLS 或 Reality 搭配。原版 Clash 内核不支持 VLESS，必须使用基于 Mihomo、Xray 或 sing-box 的现代客户端。 |
| **Trojan** | TLS over TCP | Mihomo, Clash Legacy, Xray-core, sing-box | 支持 | 基于 TLS 握手特征设计的协议，主流内核与客户端普遍支持；但支持 Trojan 不代表一定能导入某品牌的专属客户端套餐。 |
| **Shadowsocks (SS)** | TCP / UDP（AEAD / 2022 加密套件） | Mihomo, Clash Legacy, Xray-core, sing-box | 支持 | 早期广泛部署的代理协议，在机场早期订阅与测速图（如 2026-08-11 批次多数 SS 节点）中常见。Shadowsocks-2022 新加密方式需现代内核支持。 |
| **Hysteria 2** | QUIC (UDP) | Mihomo (1.16+), sing-box (1.5+) | **不支持（必须换现代内核）** | 基于 UDP/QUIC 协议族设计，在高丢包环境下具有特定拥塞控制机制，但受部分运营商 UDP QoS 或防火墙策略影响较大；旧版 Clash 与 Hysteria v1 不兼容。 |

## 三之三、全库机场品牌「档案明确记载协议与线路」静态索引（剔除历史归档）

以下列表呈现目前非历史归档品牌中在 V2.2 原始资料有明确记载协议名称或线路类型的条目。再次重申：**协议一样绝不自动代表订阅格式可通用互导，买前仍须对照最右列「订阅策略」与 [客户端兼容矩阵](/compatibility/)**：

| 品牌档案 | 档案记载协议 | 档案记载线路特点 | 第三方订阅政策核对状态 |
|---|---|---|---|
| #01 [光速云](/brands/guangsuyun/) | VLESS | IEPL, IPLC, 企业级内网专线 | 资料记载支持第三方订阅 |
| #02 [暮光加速](/brands/twilight/) | 未明确标注 | BGP | 资料记载支持第三方订阅 |
| #04 [微风网络](/brands/breezenet/) | VLESS | IEPL, 原生IP | 未明确记载 |
| #05 [大佬云](/brands/dalaoyun/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #06 [星岛梦](/brands/xingdaomeng/) | 未明确标注 | IEPL | 资料记载支持第三方订阅 |
| #07 [极连云](/brands/jilianyun/) | 未明确标注 | IEPL | 未明确记载 |
| #08 [速界](/brands/speedworld/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #09 [隐形人](/brands/invisible/) | 未明确标注 | IPLC | 专属客户端为主（不开放订阅） |
| #10 [U1S1](/brands/u1s1/) | 未明确标注 | IPLC | 未明确记载 |
| #11 [唯兔云](/brands/weitu/) | Trojan | IPLC | 未明确记载 |
| #12 [光年梯](/brands/guangnianti/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #13 [快狸](/brands/kuaili/) | VLESS | 内网穿透专线 | 仅限一次性套餐开放订阅 |
| #14 [二猫云](/brands/ermaoyun/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #15 [Roxi](/brands/roxi/) | 未明确标注 | IEPL | 未明确记载 |
| #16 [小明 Cloud](/brands/xiaoming-cloud/) | VLESS | 内网穿透专线 | 资料记载支持第三方订阅 |
| #18 [Firefly](/brands/firefly/) | VLESS | IPLC, 原生IP | 未明确记载 |
| #21 [一翻云](/brands/yifanyun/) | VLESS-Reality, Shadowsocks, Hysteria 2 | IEPL, 住宅IP | 未明确记载 |
| #22 [SOGO云](/brands/sogoyun/) | VLESS | IEPL, BGP | 专属客户端为主（不开放订阅） |
| #23 [可信云](/brands/kexinyun/) | VLESS | IEPL | 未明确记载 |
| #24 [闪跃](/brands/flashleap/) | 未明确标注 | IPLC, 原生IP | 专属客户端为主（不开放订阅） |
| #25 [全球云](/brands/globalcloud/) | Trojan, Shadowsocks | IEPL, IPLC, BGP, 中转 | 未明确记载 |
| #26 [闪电鼠](/brands/shandianshu/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #27 [云界线](/brands/yunjiexian/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #28 [榴莲云](/brands/liulianyun/) | 未明确标注 | IEPL | 资料记载支持第三方订阅 |
| #29 [神行加速](/brands/shenxing/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #30 [环球梯](/brands/huanqiuti/) | VLESS | IEPL | 资料记载支持第三方订阅 |
| #31 [梯子云](/brands/tiziyun/) | VLESS | IEPL | 资料记载支持第三方订阅 |

## 三之四、深入协议演进：从 Shadowsocks / VMess 到 Trojan / VLESS-Reality 与 Hysteria 2

代理协议的发展主线始终围绕三组核心矛盾在迭代演进：**(1) 传输开销与移动端功耗控制；(2) 外层握手指纹抗精确探测特征提取能力；(3) 弱网高丢包跨越公网时的吞吐维持效率**。

1. **第一代轻量密流（Shadowsocks / SS-2022）与专用隧道生态**：早期单机直接跑在公网上的老式加密方式容易在活跃特征探测面前暴露特征，但近两年情况出现极具戏剧性的分化——**当机场采用国内多线 BGP 接入并经由内部 IEPL/IPLC 跨境专线穿透出海时，真正跑过公网防线的是外层合规私有封装或内网隧道，内部落地转发反而重新大量复用 Shadowsocks（极轻量、手机发热微弱、百元老路由器都能跑出高带宽）**！站内收录的 2026-08-11 集中测速截图中，大多数测速截图面板直接打印协议 `Shadowsocks`，即是这一真实业态现状的直观印证。
2. **第二代伪装成标准网页 HTTPS 流量（VMess + WS + TLS / Trojan）**：Trojan 与带 TLS/WebSocket 的 VMess 把外部连接特征彻底伪装成一台正常的 HTTPS Nginx 站点，使得外部嗅探器只能看到与普通浏览器打开网页一模一样的 TLS 1.3 握手数据包。其中 Trojan 去除了冗余状态帧头直接依赖外层 TLS 保密性，并支持回落展示正常网页以应付主动探测。
3. **第三代去冗余现代架构（VLESS + XTLS-Vision + Reality）**：VLESS 把协议自身加解密完全砍掉避免内层加密套外层 TLS 的双倍耗时（并引入 Vision 解决嵌套握手特征）；而 **Reality** 更是革命性消除服务器端自购域名的门槛，能在握手失败或主动扫描时把对方无痕重定向至指定的正常大厂真实 SSL 域名证书上，极大提高了普通直连中转节点抗封杀存活期。
4. **跨协议拥塞突破（Hysteria 2 / TUIC 基于 UDP/QUIC）**：不同于运行在传统 TCP 上的前几代协议（一遇跨境出口 2% 丢包即按 TCP Reno/Cubic 砍半发包速度），Hysteria 2 直接走 **UDP QUIC** 自带激进速率与抗丢包控制。**关键约束是它重度依赖国内运营商及当地防火墙对海外大流量 UDP 端口的放行态度**——在家庭宽带顺畅无比的节点，拿到公司内网或严格限制 UDP QoS 的校园网可能直接卡死甚至超时。

## 三之五、协议分流配置与核验三步安全排查规范

1. **用 YAML 校验工具提前排掉旧客户端不支持的协议字段**：把陌生配置粘贴至浏览器完全本地离线脱敏运行的 **[YAML 结构检查器](/config/)**，尝试切换检查器右上角的 `Mihomo` 与 `Clash 原版（已停更）` 内核版本即可一秒发现所有 `vless` / `hysteria2` 冲突项；
2. **根据网络环境在配置中同时留好 TCP 线路与 UDP 协议保底备选**：若订阅同时下发了 Hysteria 2 与 VLESS-TLS / Trojan / SS 节点，切忌只装 Hy2 在单一策略组死扛；给不同传输机制留出主备 `fallback` 顺延保护能防止特定时段运营商 UDP QoS 突发瘫痪；
3. **绝对拒绝「看协议名字猜机场好坏」**：全库中既存在定价 18 元级的 VLESS 机场，也存在高端专线档采用 VLESS 或 Shadowsocks。真正拉开晚高峰流畅度鸿沟的永远是 **[跨境线路带宽投入与并发控流](/routes/)**，而非单一协议名称。

## 三之六、28 款全站收录客户端对各类加密传输协议的格式适配地图

| 客户端档案 | 操作系统范围 | 底层驱动内核 | 主配置输入规范 |
|---|---|---|---|
| [Clash Verge Rev](/clients/clash-verge-rev/) | Windows、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [v2rayN](/clients/v2rayn/) | Windows、macOS、Linux | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [FlClash](/clients/flclash/) | Windows、Android、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [Clash Nyanpasu](/clients/clash-nyanpasu/) | Windows、macOS、Linux | `未知/多核心` | Mihomo YAML |
| [Hiddify](/clients/hiddify/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [Karing](/clients/karing/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [Clash Mi](/clients/clash-mi/) | Windows、Android、iOS/iPadOS、macOS、Linux | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [Clash Party](/clients/clash-party/) | Windows（原资料）；macOS、Linux安装包需按发行版核对 | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [v2rayNG](/clients/v2rayng/) | Android | `Xray / v2fly` | JSON / 多协议 URI / 专有Conf |
| [Clash Meta for Android](/clients/clash-meta-for-android/) | Android | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [NekoBox for Android](/clients/nekobox-android/) | Android | `未知/多核心` | JSON / 多协议 URI / 专有Conf |
| [sing-box for Android](/clients/sing-box-android/) | Android | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [Shadowrocket](/clients/shadowrocket/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | JSON / 多协议 URI / 专有Conf |
| [Stash](/clients/stash/) | iOS/iPadOS（原资料）；Apple TV等以商店为准 | `闭源 App Store 规则内核` | Mihomo YAML |
| [Quantumult X](/clients/quantumult-x/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | JSON / 多协议 URI / 专有Conf |
| [Surge 5](/clients/surge-ios/) | iOS/iPadOS | `Surge 专有内核` | JSON / 多协议 URI / 专有Conf |
| [sing-box for iOS](/clients/sing-box-ios/) | iOS/iPadOS | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [Streisand](/clients/streisand/) | iOS/iPadOS | `闭源 App Store 规则内核` | JSON / 多协议 URI / 专有Conf |
| [Potatso](/clients/potatso/) | iOS/iPadOS（原资料） | `Mihomo (Clash.Meta)` | JSON / 多协议 URI / 专有Conf |
| [OneClick](/clients/oneclick/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | JSON / 多协议 URI / 专有Conf |
| [Surge Mac](/clients/surge-mac/) | macOS | `Surge 专有内核` | JSON / 多协议 URI / 专有Conf |
| [sing-box for macOS](/clients/sing-box-macos/) | macOS | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [v2rayA](/clients/v2raya/) | Linux、部分路由与网关（原资料）；项目亦列Windows、macOS | `Xray / v2fly` | JSON / 多协议 URI / 专有Conf |
| [sing-box for Desktop](/clients/sing-box-desktop/) | Linux（原资料）；官方目录另列Windows | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [OpenClash](/clients/openclash/) | OpenWrt | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [PassWall2](/clients/passwall2/) | OpenWrt | `sing-box` | JSON / 多协议 URI / 专有Conf |
| [Nikki](/clients/nikki/) | OpenWrt | `Mihomo (Clash.Meta)` | Mihomo YAML |
| [HomeProxy](/clients/homeproxy/) | OpenWrt/ImmortalWrt环境（具体固件需核实） | `sing-box` | JSON / 多协议 URI / 专有Conf |

### 3.6.1 选协议前必做三问（从根源拒绝对号入座踩坑）
1. 买的套餐是否已经下发适用于当前内核（Mihomo / sing-box）的远程模板？
2. 本地 Wi-Fi 或公司/校园防火墙是否拦截了 `UDP/QUIC` 大包传输（影响 Hysteria 2 连通性）？
3. 是否已在客户端里开启本机精准校时（消除 VMess 与 TLS 证书超过 90 秒偏差引发的全部超时）？

## 四、常见问题解答

<FaqList />

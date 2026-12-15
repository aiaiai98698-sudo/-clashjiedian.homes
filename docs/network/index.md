---
title: Clash网络技术与内核百科总览：Mihomo、协议栈、跨境线路与路由知识｜clash节点
h1: C-Network 网络技术与代理架构百科：从内核演进到跨境传输原理
description: 系统梳理 Clash/Mihomo 内核演进、主流代理传输协议、IEPL/IPLC/BGP 跨境线路架构、DNS 分流与 TUN 机制，以及客户端、配置文件和品牌订阅之间的工程边界。
schemaType: CollectionPage
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: 学习代理网络技术应该按什么顺序阅读本站技术百科？
    a: 建议按三层解耦顺序推进：先区分软件外壳与底层内核（如 Mihomo、sing-box、Xray），再理解代理协议（VLESS、Trojan、Shadowsocks、Hysteria 2）的握手与加密特征，最后结合跨境传输线路（IEPL、IPLC、BGP 中转与公网直连）及 DNS 分流机制定位实际延迟与带宽瓶颈。
  - q: 为什么不同文章对同一协议的速度和稳定性评价互相矛盾？
    a: 因为许多经验贴把传输协议与物理跨境线路混为一谈。把 VLESS 或 Hysteria 2 直接等同于高速低丢包，会掩盖上游带宽容量、共享并发密度、运营商 UDP QoS 策略和入口机房质量等决定性变量。
  - q: 买好了机场套餐，是不是任何 Clash 客户端都能直接导入运行？
    a: 不能默认通用。一是要看服务商是否提供第三方通用订阅（例如隐形人、SOGO云、闪跃等品牌档案记录仅提供专属客户端或不提供订阅链接）；二是要看客户端底层内核是否兼容节点协议（如停更的原版 Clash 内核不支持 VLESS 与 Hysteria 2）。
  - q: 决定晚高峰看 4K 视频或拉取代码库流畅度的最关键一层是什么？
    a: 通常是物理与跨境传输层（国内入口带宽质量、跨境通道是否绕开公网拥堵及共享超售比），其次才是本地客户端是否开启合适的规则分流与未误走远程 DNS 兜底。协议本身主要影响握手抗探测能力与加解密 CPU 开销。
  - q: 系统代理和 TUN 虚拟网卡模式在网络栈中处于什么位置？
    a: 系统代理工作在应用层（向遵循环境变量或系统设置的软件暴露本地 HTTP/SOCKS5 端口），对不读取系统代理的终端工具、游戏进程或部分桌面应用无效；TUN 模式则在操作系统网络层注册虚拟网卡接管三层 IP 与四层 TCP/UDP 数据包，覆盖面更广但对管理员权限和 DNS 回环处理要求更高。
  - q: 为什么测速工具显示单节点带宽很高，浏览器打开海外 AI 服务却依然报错或极慢？
    a: 常见原因有三类：第一，本地 DNS 解析污染或 Fake-IP 与系统缓存冲突导致请求根本未命中代理规则；第二，目标 AI 或流媒体平台风控拦截的是出口机房 IP 段或 ASN 声誉，与节点物理带宽无关；第三，测速工具采用多线程并发连接，而网页首屏加载受单连接 RTT 延迟和 TLS 握手耗时制约。
  - q: Clash YAML 和 sing-box JSON 属于同一层面的技术规范吗？
    a: 属于同一配置表达层，但分别服务于不同内核体系。Clash YAML 面向 Mihomo 等 Clash 衍生内核，强调人工可读与规则扁平排序；sing-box JSON 面向 sing-box 内核，强调强类型模块化组合与无歧义序列化。两者不能靠修改文件扩展名互换。
  - q: 节点名字里带有香港、原生 IP 或 IEPL 字样，能否作为唯一选购依据？
    a: 不能。节点命名属于服务商自定义文本标签，可能包含广播 IP、非独享数据中心 IP，或仅在部分高阶套餐开放专线池。实际评估应结合服务商分档说明、第三方 ASN 查询方法及同一口径下的长期晚高峰观测证据。
  - q: 软路由部署与桌面端本地客户端在架构上有什么不同？
    a: 桌面端（如 Clash Verge Rev、v2rayN）只接管单台主机的系统代理或 TUN 流量；软路由（如 OpenWrt 上的 OpenClash、PassWall2、Nikki、HomeProxy）作为局域网默认网关工作，需兼顾多设备并发连接数、路由器单核加解密吞吐以及局域网内其他设备的 DNS 劫持与透明代理兼容性。
---

# C-Network 网络技术与代理架构百科：从内核演进到跨境传输原理

## 一、三层解耦知识地图（Answer-First）

理解跨境代理网络与 Clash 技术生态，核心工程原则是把握**四层解耦、各司其职**的边界关系：**本地应用与流量接管层 → 调度内核与配置层 → 代理加密协议层 → 物理跨境路由与出口 IP 层**。任意一层的升级或替换，都只能解决本层负责的工程问题，**绝不会自动突破其他层级的物理与权限上限**。

在日常故障排查与服务选型中，绝大多数误判都源自层级混淆——例如将机场晚高峰带宽拥塞归咎于「Clash 软件不好用」，或者把停更内核不支持 `VLESS` 节点误认为是「机场服务器跑路」，亦或把「支持某个协议」误读为「一定能用第三方订阅导入」。

| 架构层级 | 核心技术组件 | 解决的工程问题 | 不能跨越的物理或权限边界 |
|---|---|---|---|
| **1. 流量接管与外壳层** | 系统代理、TUN 虚拟网卡、GUI 客户端（如 [Clash Verge Rev](/clients/clash-verge-rev/)、[v2rayN](/clients/v2rayn/)、[Shadowrocket](/clients/shadowrocket/)） | 如何把操作系统和应用程序的网络请求引导至本地代理内核，提供可视化控制、日志面板与订阅定时更新 | 外壳本身不产生任何网络带宽，也不决定节点是否兼容新协议；专属自研客户端服务商可能不提供通用订阅 |
| **2. 调度内核与配置层** | [Mihomo（原 Clash.Meta）](/network/mihomo/)、[sing-box](/clients/sing-box-desktop/)、Xray-core；[Clash YAML](/config/yaml/) 与 [sing-box JSON](/protocols/yaml-vs-singbox-json/) | 解析配置文件、执行 DNS 查询策略、通过规则树分流直连或代理、管理策略组故障转移与测速 | 内核只负责本地包调度与协议封装，无法修复已超售的跨境专线或消除本地运营商对 UDP 的限速 |
| **3. 代理加密协议层** | [VLESS](/protocols/vless/)、[Trojan](/protocols/trojan-vs-ss/)、Shadowsocks、[Hysteria 2](/protocols/hysteria2/)、VMess | 规定数据包在客户端与代理服务端之间如何鉴权、加密、防嗅探伪装以及在丢包链路下如何控制重传窗口 | 协议名不代表速度等级；同协议服务商之间订阅格式未必互通；同一协议在不同线路下吞吐差异极大 |
| **4. 物理路由与出口层** | [IEPL 专线](/routes/iepl/)、[IPLC 专线](/routes/iplc/)、[BGP 中转与公网直连](/routes/)；数据中心 IP、原生 IP 与家宽 IP | 决定数据包如何跨越边界进入境外节点，以及目标网站（AI、流媒体、开发平台）看到的出口 IP 归属与风控信誉 | 专线名称不等于全天候零丢包或无限带宽；标称原生 IP 也不构成永久解锁目标平台的保证 |

---

## 二、一个跨境请求的全生命周期：数据包是如何流转的

为了建立清晰的排障心智模型，我们可以追踪一次典型请求——例如在本地浏览器访问海外 AI 对话平台或执行 `git push`——从用户按下回车到页面渲染完成所经历的完整链路。当任意一步发生异常时，故障现象都会呈现完全不同的特征。

### 2.1 第一阶段：应用发起请求与本地 DNS 解析拦截

当浏览器或命令行工具准备访问 `api.example.invalid` 时，第一步并非直接建立 TCP 连接，而是向操作系统查询该域名对应的 IP 地址。在代理架构中，这一步是最容易引发「明明连上节点却打不开网页」或「国内网站变慢」的岔路口：

1. **系统代理模式（HTTP/SOCKS5 Proxy）**：遵循系统代理设置的应用（如主流浏览器、部分桌面端）会直接把域名字符串连同目标端口封装在 `CONNECT api.example.invalid:443` 或 SOCKS5 域名请求中发给本地代理内核（如 `127.0.0.1:7897`），**应用自身甚至不必先做本地 DNS 解析**，从而天然避免了本地 ISP DNS 污染。然而，大量命令行工具（`curl`、`git`、终端包管理器）或硬编码直连的桌面客户端默认不读取系统代理，这类流量会直接绕过代理发往本地网卡。
2. **TUN 虚拟网卡模式**：客户端在系统中创建一张虚拟网络接口并接管默认路由（或路由表切分网段）。此时所有应用发出的三层 IP 数据包都会落入 TUN 网卡。由于操作系统在将包交给 TUN 之前必须先向本地 DNS 拿到一个目标 IP，代理内核通常会启用 DNS 监听并结合 **Fake-IP**（返回一个保留网段如 `198.18.0.0/16` 的虚拟映射地址）或 **Redir-Host**（先真实解析再匹配域名规则）来留住域名上下文。一旦局域网存在多款安全软件劫持 53 端口，或 Fake-IP 过滤白名单遗漏了校园网认证域名与局域网内网地址，就会引发断网故障。深入排查可查阅 [TUN 模式与系统代理原理](/config/tun-and-modes/) 及 [DNS 与 TUN 故障排查指南](/diagnostics/dns-tun-issues/)。

### 2.2 第二阶段：内核规则匹配、Sniffer 嗅探与策略组调度

内核拿到目标域名或 IP 后，会按配置文件自上而下逐条扫描分流规则（详见 [规则与 DNS 机制](/config/rules-and-dns/)）：

- **域名优先匹配**：若配置中命中 `DOMAIN-SUFFIX` 或 `GEOSITE` 规则（如直连大陆常见服务、代理海外研究站点），内核立即确定动作（`DIRECT` 或某个策略组如 `Proxy`）。
- **Sniffer 协议嗅探兜底**：如果某款手机应用或游戏进程采用 HTTP/HTTPS 直连 IP 方式绕过了域名解析，内核收到的只有目标 IP 而无域名字符串。现代 [Mihomo](/network/mihomo/) 与 `sing-box` 内核可通过解析首包中的 TLS `ClientHello SNI`（Server Name Indication）或明文 HTTP `Host` 头还原出真实域名，再重新套用域名分流规则。
- **规则未命中与 GeoIP 解析**：如果一直走到规则末尾的 `FINAL` / `MATCH` 兜底策略，内核可能会触发本地 DNS 查询以获取真实 IP 并匹配 `GEOIP,CN,DIRECT`。如果本地直连 DNS 响应缓慢或被运营商抢答错误结果，就会造成新网页首开等待数秒的「卡顿感」。
- **策略组选路**：命中代理策略组后，内核依据 `select`（手动指定）、`url-test`（定时延迟探测自动选路）或 `fallback`（主备故障切换）选中具体某台境外节点配置。具体策略组语法与防死循环规范可参考 [Clash 策略组配置解析](/config/proxy-groups/)。

### 2.3 第三阶段：代理协议封装与本地到入口的「第一跳」

确定目标节点后，内核读取节点信息（服务器域名/IP、端口、加密方式、传输层参数），与代理服务商的接入端建立加密连接。这一跳跨越用户本地宽带运营商（电信、联通、移动、广电或校园网）抵达服务商的国内入口网关（如果是直连节点，则直接跨国抵达境外机房）：

- **TCP 系协议（VLESS-TCP/TLS/Reality、Trojan、Shadowsocks TCP）**：先完成操作系统或用户态 TCP 三次握手（消耗 1 个 RTT），随后进行 TLS 握手（TLS 1.3 通常需要 1 个 RTT，若开启 0-RTT 或特定复用机制则更短）以及协议头鉴权。
- **UDP/QUIC 系协议（Hysteria 2、TUIC）**：直接以 UDP 数据报形式发起 QUIC 握手，将密钥协商与传输握手合并以压缩首包建立延迟，并在拥塞控制层针对高丢包长链路做出优化。但在国内部分地区或高峰时段，如果宽带运营商或企业防火墙对境外或异网大流量 UDP 实施 QoS 限速甚至端口丢包，连接就会出现「延迟测速很低但视频转圈卡死」的反常现象。

### 2.4 第四阶段：跨境传输通道与落地出口访问目标服务

加密数据包到达国内中转入口或接入机房后，通过公网国际出口或跨境内网专线到达位于香港、台湾、日本、新加坡、美国或欧洲的境外落地服务器。落地服务器解密代理封装，代表用户向最终目标网站（例如 GitHub、OpenAI、Netflix）发起原生 TCP/TLS 连接：

- 这一跳决定了**数据包是否经过拥堵的普通国际民用出口**（这也是 [IEPL](/routes/iepl/)、[IPLC](/routes/iplc/) 与普通 BGP 直连的核心分水岭）；
- 同时，落地服务器对外呈现的出口 IP 的 **ASN 类型（机房 IDC vs 住宅 ISP）、IP 注册地与历史风控评分**，直接决定了目标平台是正常放行，还是弹出人机验证甚至返回 403 访问拒绝。

---

## 三、核心专题入口与全站技术矩阵

本站将代理网络技术拆解为五大互相关联的知识模块，避免碎片化教程带来的配置冲突与认知误区。

| 技术专题 | 核心关注点 | 适用读者阶段 | 关联实操与排查工具 |
|---|---|---|---|
| **[Mihomo（原 Clash.Meta）技术百科](/network/mihomo/)** | 原版 Clash 停更始末、Mihomo 核心演进、MRS 二进制规则与 Sniffer 引擎、与 sing-box/Xray 架构差异 | 所有 Clash 衍生客户端用户、从旧版迁移的用户 | [客户端兼容矩阵](/compatibility/) |
| **[代理协议技术百科](/protocols/)** | [VLESS](/protocols/vless/)、[Trojan vs Shadowsocks](/protocols/trojan-vs-ss/)、[Hysteria 2](/protocols/hysteria2/)、VMess 握手开销与优缺点 | 遇到导入报错、协议选型或特定网络环境断流的用户 | [Clash YAML 检查器](/config/) |
| **[YAML 与 sing-box JSON 对比](/protocols/yaml-vs-singbox-json/)** | 两种配置语言哲学、规则树结构、`UA` 订阅识别陷阱与版本演进迁移边界 | 跨生态切换客户端（如从 Clash Verge Rev 转向 Hiddify/Karing）的进阶用户 | [YAML 字段详解](/config/yaml/) |
| **[IEPL / IPLC / BGP 跨境线路研究](/routes/)** | [IEPL](/routes/iepl/)、[IPLC](/routes/iplc/)、BGP 多线、公网直连与出口 IP（原生/家宽/机房）辨析 | 评估套餐定价合理性、区分宣传术语与真实传输瓶颈的用户 | [流量倍率计算器](/tools/traffic-multiplier/) |
| **[系统代理、TUN 与排障中心](/config/tun-and-modes/)** | TUN 权限、Fake-IP 过滤、DNS 防泄露、软路由透明代理与故障分层隔离 | 遇到「节点有延迟但网页打不开」「终端不走代理」的用户 | [节点故障诊断中心](/diagnostics/) |

---

## 四、技术认知的四大常见误区（避坑基准）

在研究本站在售及归档的 34 家机场品牌档案（见 [全品牌机场数据库](/brands/)）与 28 款代理客户端档案（见 [代理客户端中心](/clients/)）时，以下四条边界规则是避免踩坑的核心准绳：

### 4.1 误区一：把「支持某协议」等同于「支持第三方通用订阅」

代理协议（VLESS、Trojan、Shadowsocks）只定义网络传输包怎么加密封装，**并不规定机场必须开放通用 Clash YAML 或 sing-box JSON 订阅链接**。

在本站数据库中，这种服务形态差异非常普遍：
- **明确开放或支持第三方通用订阅的品牌**：如 [光速云](/brands/guangsuyun/)（资料列自研客户端及 Clash、Shadowrocket，具体系统及套餐限制需核对）、[光年梯](/brands/guangnianti/)（自研客户端与第三方订阅）、[小明 Cloud](/brands/xiaoming-cloud/)（资料列 Clash、Shadowrocket 第三方订阅）。
- **有条件限制第三方订阅的品牌**：如 [快狸](/brands/kuaili/)（档案记录自研客户端为主，Clash 与 Shadowrocket 仅限一次性订阅，且当前无对应一次性价格表）。
- **明确仅限专属客户端、不提供订阅链接的品牌**：如 [隐形人](/brands/invisible/)、[SOGO云](/brands/sogoyun/)（虽采用 VLESS 协议，但正文注明不提供订阅，需使用自研客户端）、[闪跃](/brands/flashleap/)、[灵猫网络](/brands/civetnet/)、[全球云](/brands/globalcloud/)（虽资料列 Trojan/Shadowsocks，但采用专属客户端且无订阅链接）。

因此，购买前如果您的设备环境强依赖第三方客户端（例如路由器 [OpenClash](/clients/openclash/)、[PassWall2](/clients/passwall2/) 或 iOS 上的 [Shadowrocket](/clients/shadowrocket/) / [Stash](/clients/stash/)），**必须核实目标套餐是否下发第三方订阅链接，而不能只看协议列表**。

### 4.2 误区二：把「高带宽协议名」等同于「绝对高速与零丢包」

某些商业宣传会把 `Hysteria 2` 包装为「强制跑满千兆」的黑科技，或把 `VLESS-Reality` 宣传为「比 Shadowsocks 快十倍」。从网络工程角度看，这违背基本的香农信道与排队论约束：
- 一条物理上限只有 100Mbps 的 VPS 链路，或者一条在晚高峰被上千名用户塞满的共享 IEPL 隧道，无论跑什么协议，其平均有效吞吐上限都不可能凭空突破出口瓶颈；
- 品牌数据库中的极端宣传表述（例如 [一翻云](/brands/yifanyun/) 资料中提到的「0 丢包及 2Gbps」）在本站严谨口径下必须明确标注为**商业宣传描述而非实测承诺**，物理网络中不存在绝对意义上的 0 丢包通信链路；
- 同理，像 [光速云](/brands/guangsuyun/) 部分套餐标称最高 `2.5Gbps`、[U1S1](/brands/u1s1/) 标称 `2000Mbps`，均属于服务商给出的峰值规格描述，而非所有地区用户全天候单线程实测保底值。关于延迟与带宽的科学评估，可阅读 [延迟与速度关系研究](/benchmark/latency-vs-speed/) 及 [晚高峰测试方法论](/benchmark/peak-hour-methodology/)。

### 4.3 误区三：忽略「客户端外壳」与「底层内核」的代际差异

许多用户停留在数年前的记忆里，认为「只要是名字里带 Clash 的软件都一样」。实际上，原版 Clash Core 与 Clash for Windows 已在 2023 年底停止维护，如今桌面与移动端活跃的 Clash 生态（如 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/)、[FlClash](/clients/flclash/)、[Clash Mi](/clients/clash-mi/)、[Clash Meta for Android](/clients/clash-meta-for-android/) 以及软路由的 [Nikki](/clients/nikki/) / [OpenClash](/clients/openclash/)）底层驱动均已迁移至 **[Mihomo](/network/mihomo/)** 内核；而另一大活跃阵营（如 [v2rayN](/clients/v2rayn/)、[Hiddify](/clients/hiddify/)、[Karing](/clients/karing/)、[sing-box for Android](/clients/sing-box-android/)、[HomeProxy](/clients/homeproxy/)）则由 **sing-box** 驱动。

继续从不明网盘下载停更的旧版 Clash，不仅无法解析现代机场常用的 `VLESS`、`Hysteria 2` 字段，还可能因为未修复的本地漏洞或魔改包植入风险造成隐私泄露。

### 4.4 误区四：把「节点名称地区」等同于「目标平台业务解锁」

很多用户在选购时会误以为「节点名称写着香港或美国，就一定能稳定使用 ChatGPT、Claude、Gemini 或当地流媒体」。事实上，**IP 的地理定位（GeoIP）只是基础维度之一，AI 与流媒体风控还会综合考察 ASN 归属、IP 历史滥用记录以及广播路由特征**。

例如在 [光速云](/brands/guangsuyun/) 的档案限制说明中就明确指出：`ChatGPT、Gemini 视节点而定`；[暮光加速](/brands/twilight/) 档案亦将 Gemini 列为有条件支持而非全节点无条件可用。同一节点在某个时间点能打开服务，不代表所有节点或未来数月一直免验证访问。更系统的跨平台 AI 网络策略可参考 [ChatGPT/Claude/Gemini 网络研究](/ai/chatgpt-claude-gemini/)。

---

## 五、全场景技术栈选型参考矩阵

不同用户设备平台与业务需求，对应截然不同的客户端内核与线路关注重点。以下矩阵帮助您按「操作系统与核心需求」快速定位合适的技术组合：

| 使用场景与主力设备 | 推荐核心与典型客户端档案 | 优先关注的技术配置层 | 需避开的配置与环境陷阱 |
|---|---|---|---|
| **Windows / macOS 日常办公与 AI** | Mihomo 生态（[Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/)、[FlClash](/clients/flclash/)）或 [sing-box](/clients/hiddify/) | 规范的 `Fake-IP` 过滤列表、按域名精细分流的 `rules`、支持 `TLS/Reality` 与 `Hysteria 2` | 避免使用停更数年的 Clash for Windows；终端/IDE 不走系统代理时需核查 TUN 模式权限 |
| **Android 移动设备日常使用** | [Clash Meta for Android](/clients/clash-meta-for-android/)、[FlClash](/clients/flclash/)、[v2rayNG](/clients/v2rayng/)、[Karing](/clients/karing/) | `Shadowsocks` / `VLESS` 低功耗加密套件、VpnService 分应用代理白名单（绕过银行/国内出行 APP） | 切勿使用已于 2026-11-21 归档的旧版 NekoBox 原仓及来历不明的 Google Play 同名仿冒包 |
| **iOS / iPadOS 苹果生态** | [Shadowrocket](/clients/shadowrocket/)、[Stash](/clients/stash/)、[Quantumult X](/clients/quantumult-x/)、[Surge 5](/clients/surge-ios/)、[sing-box for iOS](/clients/sing-box-ios/) | 核对机场是否下发对应客户端格式（如 Surge / QX / Clash YAML / 通用 URI）、iOS 后台内存上限（Network Extension 50MB 限制注意规则集精简） | 闭源 App Store 工具不包含任何机场流量与节点，且不要混淆外区正版购买账号与第三方共享账号安全风险 |
| **OpenWrt / Linux 网关软路由** | [OpenClash](/clients/openclash/)、[Nikki](/clients/nikki/)（Mihomo）或 [PassWall2](/clients/passwall2/)、[HomeProxy](/clients/homeproxy/)（sing-box） | 启用二进制 `.mrs` 或 `.srs` 规则集降低内存占用、合理设置路由表与局域网 DNS 劫持（防止 DNS 环路） | 低性能 ARM 路由器开启全局 `Shadowsocks` 尚可，但高频跑高并发复杂 TLS/QUIC 时注意评估 CPU 单核负载 |
| **代码开发、终端 Git 与 Docker 拉取** | 桌面端开启 TUN 模式，或配合终端 `HTTP_PROXY` / `ALL_PROXY` 环境变量 | 分流规则中确保 `github.com`、`npmjs.org`、`pypi.org` 等开发域名命中稳定低抖动 TCP 线路 | 避免把需要长连接稳定的 SSH / Git 流量丢进高随机丢包波动的未调优 UDP 通道 |

---

## 六、标准排障决策流程：四步定位问题所属层级

当网络出现「能测速但网页打不开」「全部节点 Timeout」或「特定应用无法联网」时，按以下从内到外的四步法排查，可以在两分钟内精准定责：

### 第一步：校验本地系统时间与基础连通性
- **检查时钟偏差**：无论是 `VMess` 还是 `VLESS + TLS`、`Trojan`，对客户端与服务端的 UTC 时间一致性都有严格要求（TLS 证书校验与防重放机制不允许时间偏差超过 90–120 秒）。Windows 与 Linux 双系统用户重启切换后最容易出现硬件时钟偏移导致大面积节点握手失败。
- **验证物理宽带自身通畅**：先完全关闭客户端的系统代理与 TUN，确认本地直连访问国内常见网页正常，排除宽带欠费、光猫重启或路由器 DHCP 租约失效。

### 第二步：区分「订阅拉取故障」与「节点转发故障」
- 若根本无法下载新配置或节点列表为空，问题在**订阅链接与格式解析**（参见 [订阅导入报错排查](/diagnostics/subscription-error/)）：检查本地是否开启了旧代理拦截订阅域名、机场套餐是否已到期或流量归零、或者是否在只支持 YAML 的客户端里导入了 JSON/单节点分享链接。
- 若节点列表完整但全部延迟探测 `Timeout`，重点检查：[Mihomo 内核](/network/mihomo/) 版本是否过旧不支持 `VLESS`/`Hysteria 2`、或者当前网络环境（如校园网/公司防火墙）是否封锁了非标准端口与高频率 UDP 流量。

### 第三步：隔离「DNS 解析问题」与「规则接管失效」
- 用终端执行 `nslookup` 或 `curl -v https://example.com` 观察卡在哪个阶段（`Resolving timed out` 指向 DNS，`Connecting` 指向端口或路由阻断，`SSL handshake` 指向 TLS SNI/证书或系统时间）。
- 查看客户端内置的 **Connections（连接日志）** 面板：如果目标请求根本没有出现在代理连接列表里，说明**本地流量接管未生效**（应用不遵循系统代理，或 TUN 网卡未成功创建/路由表优先级被其他 VPN 软件覆盖）；如果连接日志显示走了 `DIRECT` 而不是 `Proxy`，则属于**分流规则匹配偏差**；如果日志显示走了节点但立即 `EOF` 或 `timeout`，才需要联系机场工单核实服务器或上游链路状态（详见 [节点超时排查](/diagnostics/node-timeout/) 与 [网速慢专项分析](/diagnostics/slow-speed/)）。

### 第四步：确认「链路限速」还是「目标风控」
- 如果下载大文件速度稳定，但特定 AI/流媒体提示 `Access Denied`、`403` 或无限人机验证，不要盲目调整本地 MTU 或更换客户端内核——这属于第四层**出口 IP 风控与地理限制**，应切换到服务商标注支持该业务解锁的特定地区落地节点，或了解不同 IP 属性的差异（详见 [跨境线路与出口 IP 研究](/routes/)）。

---

## 七、常见问题解答

<FaqList />

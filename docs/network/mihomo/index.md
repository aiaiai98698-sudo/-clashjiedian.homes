---
title: Mihomo与Clash是什么关系？Clash.Meta演进史、内核架构与客户端兼容研究｜clash节点
h1: Clash 与 Mihomo 完整技术关系研究：原版停更演进、Clash.Meta 更名与现代生态兼容边界
description: 深度解析 Clash Core、Clash.Meta 与 Mihomo 三者的开源演进脉络、核心技术架构（MRS 二进制规则、Sniffer、DNS 策略）、与 sing-box/Xray 的对比，以及 Clash Verge Rev、Clash Party、FlClash 等客户端的兼容边界。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: Mihomo 是独立客户端还是代理内核？
    a: Mihomo（原名 Clash.Meta）是一个用 Go 语言编写的开源命令行代理路由内核，而不是直接给普通用户双击使用的桌面外观软件。日常使用的 Clash Verge Rev、Clash Party、FlClash、Clash Mi、Clash Meta for Android 以及路由器上的 OpenClash 和 Nikki，底层都是在封装和调度 Mihomo 内核。
  - q: 为什么旧版 Clash for Windows 导入支持 VLESS 的机场订阅会报错或无节点？
    a: 因为已于 2023 年底停止维护的 Clash for Windows 默认搭配原版 Clash 内核，而原版内核原生不支持 VLESS、Hysteria 2、TUIC 等现代协议，也不识别 Mihomo 扩展配置字段。导入包含这些新协议的机场订阅时，必须改用基于 Mihomo 或 sing-box 内核的现代客户端。
  - q: Clash.Meta 为什么要改名为 Mihomo，两者是一回事吗？
    a: 是同一条内核演进主线的不同时期名称。在原版 Clash 生态停止更新并引发社区分叉整理后，原 Clash.Meta 开源维护团队为去除名称冲突并将项目独立延续，正式将内核仓库与可执行程序更名为 Mihomo。更名前后的配置语法与规则体系高度连续。
  - q: 原版 Clash YAML 配置文件可以直接放进 Mihomo 客户端使用吗？
    a: 绝大多数基础字段（如 proxies、proxy-groups、rules、dns 的常用配置）在 Mihomo 中保持向后兼容，但极少数已废弃的旧版字段或老旧外部规则格式在最新内核版本中可能会触发弃用警告或解析差异。建议导入前通过本地结构检查工具核对关键字段。
  - q: 同样使用 Mihomo 内核，为什么 Clash Verge Rev 和 Clash Party 表现有时不同？
    a: 因为 GUI 外壳负责订阅拉取 User-Agent 标识、默认覆写脚本（Merge/Script）、系统代理开关策略、TUN 虚拟网卡提权方式以及所内置 Mihomo 内核的具体发行版本（例如正式版 Release 与测试版 Alpha 的时间差）。即使内核同源，外围默认参数不同也会导致体验差异。
  - q: 电脑和手机上有哪些正在活跃维护的 Mihomo 生态客户端？
    a: 依据本站客户端档案核对记录，桌面端主要有 Clash Verge Rev、Clash Party（原 Mihomo Party）、FlClash、Clash Mi、Clash Nyanpasu；移动端主要有 Android 平台的 Clash Meta for Android、FlClash、Clash Mi，以及 iOS 平台兼容 Clash 风格配置的 Stash 和部分基于 Mihomo 的 Potatso；软路由端主要有 OpenClash 和 Nikki。
  - q: Mihomo 的二进制 .mrs 规则集比传统文本规则强在哪里？
    a: 传统明文 YAML 或 text 规则集加载上万条域名与 IP CIDR 时解析缓慢且占用大量内存；Mihomo 引入预编译的 .mrs 二进制规则集，内部采用 Trie 前缀树和压缩基数树存储，能将解析启动时间与内存占用大幅压低，对低内存 OpenWrt 软路由和移动端尤为关键。
  - q: Mihomo 与 sing-box 哪个内核更好，应该如何选择？
    a: 两者均为现代高性能 Go 代理内核，没有绝对优劣。如果你购买的机场直接提供标准 Clash YAML 订阅且希望开箱即用，选择 Mihomo 系客户端兼容性最稳；如果你同时管理大量自建 Xray 节点或使用 Hiddify、Karing、HomeProxy 等客户端，sing-box 的统一 JSON 架构会更契合。
  - q: 在 Mihomo 配置中开启 Sniffer 域名嗅探有什么副作用吗？
    a: Sniffer 能修复部分应用裸连 IP 导致域名分流失效的问题，但如果嗅探配置过度激进或未在 skip-domain 中排除内部通信与特殊域名（如苹果推送服务或某些 P2P 客户端），可能造成证书识别冲突或端口异常，建议配合具体客户端默认白名单使用。
  - q: 机场标称支持 Clash 订阅，是不是就一定能使用 Mihomo 的全部高级特性？
    a: 不是。服务商后端模板下发的通常只是基础节点列表与标准策略组；诸如链式代理（dialer-proxy）、精细化的 nameserver-policy 或自定义 MRS 规则集，往往需要用户通过客户端的全局覆写（Profile Override）功能在本地自行叠加，且前提是机场允许第三方订阅导入。
---

# Clash 与 Mihomo 完整技术关系研究：原版停更演进、Clash.Meta 更名与现代生态兼容边界

## 一、直接结论（Answer-First）

**Mihomo 就是社区在原版 Clash 内核停止维护之后，沿原有开源路线持续演进至今的主力代理路由内核（曾用名 `Clash.Meta`）。**

一句话理清整个 Clash 技术体系中所有容易混淆的名称边界：
- **原版 Clash（Clash Core / Clash Premium）与 Clash for Windows**：历史上确立了基于 YAML 规则树代理体系的奠基项目，但原版内核与对应桌面端均已于 2023 年底停止维护；**已停更的原版内核原生不支持 `VLESS`、`Hysteria 2`、`TUIC` 等现代协议**，强行导入新版机场订阅必然报错或出现节点丢失。
- **Clash.Meta → Mihomo**：在原版后期功能冻结与停更期间，社区开源分支 `Clash.Meta` 率先补齐了现代协议栈、Sniffer 流量嗅探、精细化 DNS 分流与二进制 `.mrs` 规则集；随后维护团队为去冲突化将内核正式更名为 **Mihomo**。
- **现代 Mihomo 外壳客户端（GUI Shell）**：诸如桌面端的 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party（原 Mihomo Party）](/clients/clash-party/)、[Clash Nyanpasu](/clients/clash-nyanpasu/)、[FlClash](/clients/flclash/)、[Clash Mi](/clients/clash-mi/)，Android 端的 [Clash Meta for Android](/clients/clash-meta-for-android/)，以及软路由端的 [OpenClash](/clients/openclash/) 和 [Nikki](/clients/nikki/)，**本质上都是以 Mihomo 作为底层引擎封装而成的图形控制界面**。

---

## 二、从原版 Clash 到 Mihomo：完整历史演进脉络

理解 Mihomo 的存在意义，必须先看清 Clash 生态在过去几年经历的三次关键架构转型：

### 2.1 第一阶段：原版 Clash 与双分支格局（2018–2023）

早期的原版 Clash 采用 Go 语言编写，以声明式 `YAML` 配置和 `RULE-SET` 概念改变了过去需要手动逐条填写 PAC 脚本的使用方式。但在后期维护阶段，原版分裂出两个形态：
- **开源版 Clash Core**：支持基础的 Shadowsocks、VMess、Trojan、SOCKS5、HTTP 等协议与基础规则匹配；
- **闭源增强版 Clash Premium**：加入了 TUN 虚拟网卡、Script 脚本扩展与基础 Rule Provider，供 Clash for Windows 等桌面 GUI 调用。

这种「核心能力被闭源 Premium 锁定、新协议长期不合并」的矛盾，促使开源社区在 2021–2022 年孵化出完全开源的高性能分支 **Clash.Meta**。

### 2.2 第二阶段：原版生态停更与 Clash.Meta 成为事实标准（2023 年底）

2023 年 11 月，原版 Clash Core、Clash for Windows（CFW）及早期 Clash for Android（CFA）仓库陆续删库归档或停止更新。此时，全网机场服务端正在大规模从早期 Shadowsocks / VMess 转向 **VLESS（含 Reality）** 与基于 QUIC 的 **Hysteria 2**。

停留在原版内核的旧客户端瞬间陷入双重困境：既无法再获得安全补丁和操作系统新版网络栈适配（如 Windows 11 与 macOS 新版本 TUN 权限变化），又完全无法解析包含 `type: vless` 或 `type: hysteria2` 的机场订阅。社区开发重心随即全面向开源的 Clash.Meta 汇集。

### 2.3 第三阶段：更名为 Mihomo 与现代化内核重构（2024–2026）

为彻底与旧名称剥离并建立清晰的独立技术品牌，Clash.Meta 核心团队将其正式更名为 **Mihomo**。与此同时，新一代现代图形外壳围绕 Mihomo 快速成形：
- Tauri / Rust 驱动的轻量化桌面端（Clash Verge Rev、Clash Nyanpasu）；
- Electron 生态增强型桌面端（Clash Party，即原 Mihomo Party）；
- Flutter 跨桌面与移动端的统一交互界面（FlClash、Clash Mi）；
- OpenWrt 软路由生态（OpenClash 支持切换 Meta/Mihomo 内核，Nikki 原生专精 Mihomo）。

---

## 三、为什么必须严格区分「客户端外壳」与「底层内核」？

在搜索引擎与社群提问中，最常见的一类困扰是：「我在 [光速云](/brands/guangsuyun/) 或 [微风网络](/brands/breezenet/) 看到资料支持 Clash 且使用 VLESS 协议，为什么我下载了一个名字叫 Clash 的安装包却连一个节点都刷不出来？」

要彻底避免这类误判，必须把软件拆解为三个独立职责层：

| 层次实体 | 承担的技术职责 | 故障发生时的典型表现 |
|---|---|---|
| **GUI 外壳客户端**（如 Clash Verge Rev、Clash Party） | 提供图形窗口、托盘图标、订阅拉取定时器（发送特定 `User-Agent`）、本地覆盖脚本编辑界面、系统代理注册及以管理员/Root 身份拉起 TUN 服务 | 界面打不开、订阅定时更新失败、系统代理勾不上、开启 TUN 报错权限不足，但命令行内核本身可以正常运行 |
| **底层代理内核**（Mihomo / sing-box / Xray） | **核心发动机**：负责反序列化 YAML 或 JSON、构建内存规则树、监听本地混合端口或 TUN 设备、运行 Fake-IP DNS 引擎、完成 VLESS/Trojan/SS/Hysteria 2 加密握手与远程转发 | 导入包含新协议的订阅报错 `unsupported proxy type`、规则匹配慢导致高 CPU 占用、DNS 泄露或链式代理失败 |
| **服务商下发配置**（Subscription Profile） | 机场后台根据请求客户端的 `User-Agent` 实时拼装并吐出的配置文件 | 机场仅开放专属客户端（如 [隐形人](/brands/invisible/)、[闪跃](/brands/flashleap/)、[SOGO云](/brands/sogoyun/)）而不返回通用 YAML，或模板里漏写了某些协议必填参数 |

**核心认知结论**：当同一份订阅在停更旧软件里彻底报错、而在 [Clash Verge Rev](/clients/clash-verge-rev/) 里秒连时，并不是节点服务器变好了，而是 **Mihomo 内核具备了对应协议的解码器与扩展字段解析器**。

---

## 四、Mihomo 相较原版 Clash 的六大核心技术演进

根据本站 `protocols.json` 与内核技术规范对比，Mihomo 相对于原版已停更 Clash 内核的核心升级集中在以下六个工程模块：

### 4.1 补齐现代代理协议矩阵与传输扩展

原版 Clash 内核仅覆盖 `Shadowsocks`、`VMess`、`Trojan`、`SOCKS5` 与 `HTTP`。而 Mihomo 完整支持了现代商用机场与自建服务高频依赖的全部主流协议：
- **[VLESS](/protocols/vless/)（Mihomo 1.15+ 原生完善）**：支持 `XTLS-Vision` 流控与 `Reality` 无自签证书 TLS 伪装（`reality-opts` 包含 `public-key` 与 `short-id`），同时兼容 WebSocket、gRPC、HTTPUpgrade 等多种传输载体。目前本站收录的 [光速云](/brands/guangsuyun/)、[微风网络](/brands/breezenet/)、[大佬云](/brands/dalaoyun/)、[速界](/brands/speedworld/)、[光年梯](/brands/guangnianti/)、[一翻云](/brands/yifanyun/) 等众多品牌均在资料中列出 VLESS。
- **[Hysteria 2](/protocols/hysteria2/)（Mihomo 1.16+ 原生支持）与 TUIC**：基于 UDP/QUIC 协议族，内置适应高丢包链路的拥塞控制与 Brutal/BBR 速率控制参数（如 `up` / `down`、`obfs`、`sni`）。
- **Shadowsocks-2022 规范**：支持诸如 `2022-blake3-aes-128-gcm` 等现代高强度防重放加密套件，克服传统流密码在部分检测场景下的特征弱点。
- **WireGuard 与 AnyTLS 等新兴/融合入站出站类型**：允许用户在单一配置里直接串联 WireGuard 隧道或对接特定服务端传输封装。

### 4.2 二进制 `.mrs` 规则集与 Trie 前缀树检索加速

早期 Clash 使用纯文本 `RULE-SET`（YAML 或纯域名 list 文件），当引入动辄 5 万至 10 万条以上的广告拦截与全球分流规则集时，客户端每次启动或重载配置都需要消耗数百毫秒乃至数秒做文本解析，且内存占用动辄飙升上百 MB——这在内存只有 256MB–512MB 的家用路由器上极易引发 OOM（内存溢出崩溃）。

Mihomo 引入了专有的 **MRS（Mihomo Rule Set）预编译二进制规则格式**，结合基于域名的压缩 Trie 前缀树以及针对 IP CIDR 的高速基数树（Radix Tree）查询算法：
- 规则加载耗时从秒级降至毫秒级；
- 运行时内存占用大幅下降；
- 查找复杂度与规则总条数近似解耦，在高并发连接爆发时降低 CPU 软中断压力。

### 4.3 Sniffer 协议嗅探引擎与裸 IP 流量治理

现代移动 APP、游戏启动器以及部分内置私有 DNS 的桌面应用，往往不向系统发送常规 DNS 查询，而是直接向硬编码或私有 DoH 解析出的裸 IP 发起连接。此时传统基于 `DOMAIN` 或 `DOMAIN-SUFFIX` 的分流规则会完全失明，只能跌落到按 IP 段判断，极易导致跨国流媒体或海外域名走错直连通道。

Mihomo 的 `sniffer` 模块会在数据流到达代理端口或 TUN 网卡的最初几个数据包内，在不破解端到端加密的前提下，读取明文 HTTP `Host` 头、TLS `ClientHello` 中的 `SNI` 字段以及 QUIC Initial 报文里的目标主机名，将「裸 IP 连接」实时还原为「域名连接」，再重新套用正常的域名分流规则与域名级 DNS 缓存。

### 4.4 增强型 DNS 策略与防泄露流水线

原版 Clash 的 `dns` 配置在面对「国内外域名混合解析」「海外域名在本地 ISP 抢答污染」与「国内 CDN 节点被误解析到海外边缘服务器」时，调优空间非常有限。Mihomo 提供了多层精密控制：
- **`nameserver-policy` 按域名精准分流上游**：可将 `geosite:cn` 明确指向境内加密 DoH/DoT 或运营商 DNS，同时将海外域名与开发域名交由经代理转发的远程 DoH/DoQ 解析，彻底隔离污染源；
- **`direct-nameserver` 与 `proxy-server-nameserver` 分离**：把「解析机场节点服务器域名本身」的 DNS 独立出来，防止出现「为了连代理节点去查节点域名，结果节点域名又试图走代理」的死锁闭环；
- **`fake-ip-filter` 与 `respect-rules` 协同**：精准放行局域网私有域名、NTP 时间同步域名与系统认证检测域名，避免 Fake-IP 虚拟段误伤本地业务。

### 4.5 链式代理（`dialer-proxy`）与 Sub-Rules 子规则

对于需要「前置中转节点 → 境外落地住宅 IP 节点」的双跳链路需求，原版 Clash 实现极为繁琐，而 Mihomo 直接在单条节点定义中提供了 `dialer-proxy` 字段：只要指定某条落地节点通过另一个策略组或节点作为前置跳板即可完成套娃转发，常见于跨境业务隔离或用高质量国内中转机场拉起自建海外独享落地 VPS。

同时，`sub-rules` 允许将多组规则封装为带命名空间的隔离逻辑块，便于高阶玩家针对不同设备入站端口或不同来源 IP 实行完全独立的多套分流规则集。

### 4.6 统一地理数据库（GeoIP / GeoSite）与自动热更新

Mihomo 将规则库管理进一步模块化，支持 `geodata-mode: true`、`geoip`、`geosite` 以及 `rule-providers` 的定时后台热更新，且允许在配置中自定义镜像加速与格式规范（`mrs` / `yaml` / `text`），配合多客户端的覆写（Override）能力，使得同一份精简机场订阅在本地也能扩展出媲美企业级路由器的分流精度。

---

## 五、核心技术架构对照：Mihomo vs 原版 Clash vs sing-box vs Xray

在实际配置与客户端选型中，用户常把 Mihomo、sing-box 与 Xray 放在一起比较。下表从核心语言、配置范式、规则性能及适用场景展开工程级对比：

| 对比维度 | Clash 原版（已停更） | Mihomo（原 Clash.Meta） | sing-box 通用平台 | Xray-core |
|---|---|---|---|---|
| **维护状态** | 已于 2023 年底停止维护 | 活跃维护（社区核心主力） | 活跃维护（SagerNet 主导） | 活跃维护（Project X 主导） |
| **配置文件主格式** | 旧版 Clash YAML 子集 | 现代 Clash YAML（向后兼容多数基础字段） | 严格模块化 JSON（[详见专题对比](/protocols/yaml-vs-singbox-json/)） | Xray JSON / 节点分享 URI |
| **VLESS / Reality 支持** | **不支持** | 原生支持（1.15+ 完善） | 原生支持 | 协议首发原厂内核 |
| **Hysteria 2 / TUIC 支持** | **不支持** | 原生支持（1.16+） | 原生支持（1.5+） | 仅部分分支/外部适配，非核心强项 |
| **规则引擎与格式** | 明文规则与早期 Rule-Provider | 规则清单 + 二进制 `.mrs` 前缀树加速 | 结构化 `route.rules` + 二进制 `.srs` 规则集 | `routing.rules` + `geosite.dat` / `geoip.dat` |
| **Sniffer 协议嗅探** | 仅有限支持或缺失 | 原生可精细配置的 `sniffer` 模块 | 原生 `sniff`（新版逐步由动作规则统一接管） | 原生 `sniffing` 模块 |
| **链式代理实现** | 依赖旧式 `relay` 策略组（体验受限） | 节点级 `dialer-proxy` 直接声明，极灵活 | 出站 `detour` 字段串联，同样高度灵活 | `sockopt.dialerProxy` 实现 |
| **典型封装客户端** | 停更版 Clash for Windows / CFA | [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/)、[FlClash](/clients/flclash/)、[OpenClash](/clients/openclash/)、[Nikki](/clients/nikki/) | [Hiddify](/clients/hiddify/)、[Karing](/clients/karing/)、[v2rayN](/clients/v2rayn/)（多核心）、[HomeProxy](/clients/homeproxy/) | [v2rayNG](/clients/v2rayng/)、[v2rayN](/clients/v2rayn/)、[v2rayA](/clients/v2raya/) |

---

## 六、Mihomo YAML 核心工程配置范例（含现代协议与 DNS 防泄露）

以下是一段精简但结构符合现代 Mihomo 1.18+ 规范的参考配置片段（全部服务器域名与密钥均采用 RFC 保留的 `.example.invalid` 占位符，仅用于理解字段结构与兼容逻辑）：

```yaml
mixed-port: 7897
allow-lan: false
mode: rule
log-level: info
ipv6: true
unified-delay: true
tcp-concurrent: true

geodata-mode: true
find-process-mode: strict

sniffer:
  enable: true
  parse-pure-ip: true
  sniff:
    HTTP:
      ports: [80, 8080-8880]
      override-destination: true
    TLS:
      ports: [443, 8443]
    QUIC:
      ports: [443, 8443]
  skip-domain:
    - "Mijia Cloud"
    - "+.push.apple.com"

dns:
  enable: true
  listen: 0.0.0.0:1053
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  respect-rules: true
  fake-ip-filter:
    - "*.lan"
    - "*.local"
    - "time.*.com"
    - "ntp.*.com"
    - "+.msftconnecttest.com"
  proxy-server-nameserver:
    - https://dns.alidns.com/dns-query
  nameserver:
    - https://dns.alidns.com/dns-query
    - https://doh.pub/dns-query
  nameserver-policy:
    "geosite:geolocation-!cn":
      - https://dns.cloudflare.com/dns-query#Proxy

proxies:
  - name: "HK-VLESS-Reality-Example"
    type: vless
    server: hk-node.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000000
    network: tcp
    tls: true
    udp: true
    flow: xtls-rprx-vision
    servername: sni.example.invalid
    reality-opts:
      public-key: EXAMPLE_PUBLIC_KEY_STRING
      short-id: 01ab23cd
    client-fingerprint: chrome

  - name: "SG-Hy2-Example"
    type: hysteria2
    server: sg-node.example.invalid
    port: 443
    password: example-password-token
    sni: sg-node.example.invalid
    alpn:
      - h3

proxy-groups:
  - name: "Proxy"
    type: select
    proxies:
      - "Auto-Select"
      - "HK-VLESS-Reality-Example"
      - "SG-Hy2-Example"
  - name: "Auto-Select"
    type: url-test
    url: https://www.gstatic.com/generate_204
    interval: 300
    tolerance: 50
    proxies:
      - "HK-VLESS-Reality-Example"
      - "SG-Hy2-Example"

rule-providers:
  cn_domain:
    type: http
    behavior: domain
    format: mrs
    path: ./ruleset/cn_domain.mrs
    url: "https://rules.example.invalid/cn_domain.mrs"
    interval: 86400

rules:
  - RULE-SET,cn_domain,DIRECT
  - GEOIP,CN,DIRECT
  - MATCH,Proxy
```

在实际使用前，建议将本地编辑的配置或订阅导出 YAML 放入 [Clash YAML 本地检查器](/config/) 检验缩进、策略组名称引用一致性及字段合法性。

---

## 七、现代 Mihomo 生态客户端与兼容边界全览

根据本站 `clients.json` 档案库核对结果，不同平台下采用 Mihomo 或兼容 Clash 规则配置的主流客户端如下，选择时务必核实官方发布仓库（拒绝不明第三方二次打包镜像）：

1. **Windows / macOS / Linux 桌面阵营**：
   - **[Clash Verge Rev](/clients/clash-verge-rev/)**：基于 Tauri 构建，原生深度集成 Mihomo 内核，支持系统代理、TUN 服务模式与 JavaScript/YAML 覆写脚本。
   - **[Clash Party（原 Mihomo Party）](/clients/clash-party/)**：功能完备的桌面管理端，项目更名后延续发布，对高级覆写与虚拟网卡调试非常友好。
   - **[FlClash](/clients/flclash/) 与 [Clash Mi](/clients/clash-mi/)**：基于 Flutter 的跨平台客户端，桌面与移动端交互逻辑一致。注意 `FlClash` 原仓库已跳转迁移至新维护地址，下载前应核对发布者身份。
   - **[Clash Nyanpasu](/clients/clash-nyanpasu/)**：支持多内核切换的桌面增强型客户端，适合同时调试不同核心表现的用户。
2. **Android 移动阵营**：
   - **[Clash Meta for Android](/clients/clash-meta-for-android/)（包名 `com.github.metacubex.clash.meta`）**：官方 MetaCubeX 团队直属维护的 Android 规则客户端，与早期停更的旧 Clash for Android 并非同一发行包。
   - **[FlClash](/clients/flclash/) & [Clash Mi](/clients/clash-mi/)**：同样提供 Android 端发行版，适合多端习惯统一。
3. **iOS / iPadOS 苹果生态的兼容边界**：
   - App Store 受限于沙盒与合规要求，主力工具如 **[Stash](/clients/stash/)**、**[Shadowrocket](/clients/shadowrocket/)**、**[Quantumult X](/clients/quantumult-x/)**、**[Surge 5](/clients/surge-ios/)** 均采用各自闭源独立内核（仅有 [Potatso](/clients/potatso/) 在档案记录内核标注含 Mihomo）。
   - 虽然 **Stash** 高度兼容 Clash YAML 规则风格，但它**并不等同于原封不动的 Mihomo 内核**——部分 Mihomo 最新实验性字段或高级覆写脚本在 Stash 上可能无法 1:1 执行，务必以对应 App 版本说明为准。
4. **OpenWrt / ImmortalWrt 软路由阵营**：
   - **[OpenClash](/clients/openclash/)**：历史积累深厚的老牌插件，内部支持切换至 Mihomo（Meta）内核；
   - **[Nikki](/clients/nikki/)**：专为 Mihomo 原生架构设计的轻量级现代 OpenWrt 插件，直接发挥 `.mrs` 规则集与透明代理优势。

---

## 八、从停更版 Clash 迁移到现代 Mihomo 的五步安全清单

如果您或身边的开发者仍在使用多年前留存的旧版 Clash for Windows 或老版本软路由固件，建议按以下步骤完成安全迁移：

1. **核对并备份原始订阅 URL 与本地自定义规则**：不要直接覆盖原有配置目录，先导出你手动修改过的分流名单和覆写片段，检查其中是否包含旧版已废弃语法（如早期老式 `Rule` 大小写或单字段旧格式）。
2. **卸载旧版软件并清理残留系统代理/TUN 服务**：旧版软件若曾安装 Clash Service（Windows 服务模式）或修改过系统代理寄存器项，卸载前务必在设置中先关闭系统代理与 Service Mode，避免残留端口劫持导致新客户端启动后端口冲突。
3. **从官方开源仓获取活跃 Mihomo 客户端**：依据操作系统选择 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/) 或 [Clash Meta for Android](/clients/clash-meta-for-android/)，校验安装包发布者与 SHA256 哈希。
4. **重新拉取订阅并检查节点协议完整性**：导入订阅后，在节点列表查看原先丢失的 `VLESS`、`Hysteria 2` 节点是否全部正常显示；若仍为空，则进一步核实机场套餐本身是否屏蔽了第三方订阅（参见 [订阅与服务权限政策对比](/subscriptions/)）。
5. **切换 `.mrs` / `geodata` 并观察连接日志**：确认 `Connections` 面板中请求能够正常触发 Sniffer 域名还原与规则分流，同时核查直连软件和国内网银服务未误入 `Proxy`。

---

## 九、常见问题解答

<FaqList />

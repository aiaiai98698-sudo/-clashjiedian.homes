---
title: VLESS协议是什么：特点、Mihomo内核兼容性与Reality传输原理｜clash节点
h1: VLESS 代理协议技术百科：无加密冗余设计、XTLS-Reality 与 Mihomo 兼容边界
description: 深入解释 VLESS 协议的由来、与 VMess 的简化区别、为什么旧版 Clash 不支持 VLESS，以及使用 VLESS 节点时必须核对的时间与客户端要求。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "既然品牌清单中光速云、微风网络、速界、光年梯都提到 VLESS，我用 Clash Verge Rev 能打开吗？"
    a: "Clash Verge Rev 底层默认搭配 Mihomo（Clash.Meta）内核，在内核层面完整支持 VLESS 及 VLESS-Reality 协议。不过具体能否一键导入仍需核对机场是否向你所买套餐下发了规范 Clash YAML 订阅（可查阅各品牌详情页订阅条件）。"
  - q: "VLESS 本身没有内建加密算法会不会泄露我的浏览隐私？"
    a: "VLESS 从设计之初就刻意剥离了重复冗余加解密帧开销，把通信加密与身份校验彻底委托给外层的 TLS 1.3（或 Reality 传输通道）或者内网加密专线隧道处理。因此只要是在正规配置里开启了 `tls: true` 或合法专线隔离保护，传输保密性并无短板；绝对禁忌在未套任何外层保护的公网裸跑纯明文配置。"
  - q: "什么是 VLESS 配置里常见的 xtls-rprx-vision（Vision 流控）？开了就能翻倍网速吗？"
    a: "Vision 是一种致力于克服「外层 TLS 包裹内层网页 HTTPS TLS」嵌套流量特征识别（TLS-in-TLS 指纹）的新代流控调度方式，并在传输大流时能更直接地进行底层转发减少无用拆解。它提升的是抗干扰伪装稳健性与降低 CPU 二次拆封负担，并不能打破服务器原本限定的物理带宽天花板。"
  - q: "Reality 是什么黑科技？为什么很多人说用它不需要给服务端单独买域名和申请证书？"
    a: "Reality 允许节点服务端无需自行签发可疑证书，而在外层握手遇到主动探测或异常校验时直接将请求真实无缝伪装并指代目标合法大厂真实公开网站的 SSL 证书指纹（前提是 `servername` 等配置规范），由此降低伪造域名证书露出马脚的概率。注意并非任何网站都能随便填进 `servername`，需严格按照服务端配对的规范设定参数。"
  - q: "为什么在 Clash Verge Rev 里导入 VLESS 订阅之后某些老节点能连，所有写着 Reality 的节点全部超时？"
    a: "请排查两件事：第一，确认客户端设置中的「Clash 内核选择」目前停在稳定版最新 Mihomo 而非遗留老分支；第二，检查是否用本地某不兼容转换接口二次过手转码把 `reality-opts` 与 `client-fingerprint` 过滤丢掉了。"
  - q: "VLESS 对比传统的 Trojan 协议在日常手机续航与网速上差距明显吗？"
    a: "在相同的物理机房、相同的国内中转入口与同样未拥堵宽带前提下，两者的日常网页点击与看视频感知几乎拉不开肉眼差距；主要差异出现在是否依赖自管真实证书运维成本（Reality 省去站长域控成本）及在极端复杂公网环境下特征对抗适应能力。"
  - q: "我的手机是 iPhone，用 Shadowrocket 或 Stash 能正常支持 VLESS 吗？"
    a: "两者较新迭代版本均已陆续覆盖主流 VLESS 与 Reality 参数支持（尤其 Stash 针对 Mihomo 语法还原度颇高，Shadowrocket 通用参数支持亦成熟），前提是一定要在 App Store 更新软件至近一两年现代维护版本。"
  - q: "VLESS 能像 Hysteria 2 一样完全运行在纯 UDP 上对抗 15% 的丢包公网吗？"
    a: "常规主流 VLESS（如基于 TCP+Vision/Reality 或 WebSocket+TLS）仍底层跑在 TCP 协议栈之上；若所连公网链路本身存在严重 UDP 被运营商严格 QoS 拦截阻断时，TCP+TLS 形态的 VLESS 往往比纯 UDP 的 Hy2 稳健得多；反之如果是极大跨洋高丢包但 UDP 畅通线路，则 Hy2 表现更突出。"
---

# VLESS 代理协议技术百科：无加密冗余设计、XTLS-Reality 与 Mihomo 兼容边界

## 一、核心定义（Answer-First）

**VLESS 是一套轻量、可扩展且去除协议层冗余加解密开销的现代无状态代理协议。** 与早期依赖自身复杂时间同步加密帧格式的 VMess 不同，VLESS 将通信安全与抗特征伪装全面交托给外层的 **TLS、WebSocket 或 XTLS-Vision / Reality** 传输层处理，自身仅保留 `UUID` 作为身份凭证。

---

## 二、VLESS 与旧版 Clash 的常见兼容冲突说明

在 2023–2026 年的机场技术迭代过程中，**VLESS 是导致老用户升级换代时遇到「订阅导入空节点」或「报错不支持该节点类型」最频繁的导火索**：
- **停更的原版 Clash 内核不支持 `type: vless`**：许多保留停更旧软件的用户（如老版 Clash for Windows 长期未切换内核或老路由器插件固件）一旦导入含有 `type: vless` 的机场配置，客户端就会跳过所有 VLESS 节点甚至崩溃拒绝启动。
- **正确解决方案**：切换到使用 **[Mihomo 内核](/network/mihomo/)**（如 Clash Verge Rev、Clash Party、FlClash、Clash Meta for Android）或 **sing-box / Xray** 内核的活跃客户端。

---

## 三、Reality 与 Vision 流控带来了什么变化？

1. **消除传统域名与证书部署门槛（Reality 模式）**：传统 TLS 协议通常需要服务器持有真实域名与对应 HTTPS 证书；而配合 Reality 技术时，节点可在无需自有证书下对外部握手呈现指定大型合规站点的真实握手指纹。
2. **避免「TLS 套 TLS」特征（XTLS-Vision）**：常规代理在隧道外层用 TLS、内部浏览器请求又走 HTTPS TLS，嵌套结构在高速突发时可能形成特征指纹；Vision 机制旨在优化内层 TLS 数据流转发效率，减少重复加解密。

---

## 四、使用 VLESS 订阅时的排查焦点

- **校验本地系统时间精度**：尽管 VLESS 不像 VMess 那样有严格的时间戳防重放哈希校验协议体，但外层 TLS 证书有效期校验依然强依赖正确的本机日期时间。
- **不要以 VLESS 反推速度等级**：在本站收录列表中，有的高价专线品牌与有的平价节点品牌同样采用 VLESS，真正拉开晚高峰流畅度差距的是物理线路带宽质量而非这五个字母协议名。

<!-- CLUSTER3_ENRICH_START -->

## 四之二、深度技术剖面：VLESS 四大核心字段参数、Vision 流控与 Reality 原理

要真正排清 VLESS 订阅导入报错，仅知道「要换 Mihomo 内核」还不够，工程师与进阶用户必须读懂 YAML 里每一行参数究竟管哪一段通信环节（均采用保留占位域 `.example.invalid` 展示）：

| VLESS 配置字段 | 常见取值写法（Mihomo YAML 示范） | 若填错或版本不支持会爆发什么故障？ |
|---|---|---|
| `uuid` | 36 位标准 UUID 字符串（如 `00000000-...`） | 长度缺一位或带入隐藏空格即直接被节点服务端网关静默丢包拒绝握手 |
| `tls` | `true` / `false` | **绝对不能无保护裸跑 `tls: false` 在公网直连**：除非背后套了加密内网专线隧道，否则无外层 TLS 的 VLESS 等于极高特征裸奔 |
| `servername` (SNI) | `node.example.invalid` | 在 Reality 模式下代表伪装目标合规大厂站点的真实握手域名；在常规 TLS 下必须与服务端证书签发域名完全吻合 |
| `flow` | `xtls-rprx-vision`（仅在 TCP/Reality 下常用） | 遇到客户端内核较老或将其错填在 `network: ws`（WebSocket 不应搭配 Vision flow）下会导致初始化直接报连接不支持异常 |
| `client-fingerprint` | `chrome` / `firefox` / `safari` / `randomized` | 模拟主流现代浏览器真实的 ClientHello TLS 指纹以对抗特征分析；极老核心缺 uTLS 指纹库则会报参数无效 |
| `reality-opts` | 含 `public-key` 与 `short-id` | **仅现代 Mihomo (1.15+) / Xray / sing-box 支持**：缺失或错配 `public-key` 会直接报 `TLS handshake timeout` 且无任何进一步明文错误提示 |

### 4.2.1 完整教学占位 YAML：VLESS + WS + TLS vs VLESS + Vision + Reality 写法对比

```yaml
proxies:
  # 形态 A：经过 CDN 或标准 HTTPS 反代站点常见的 WebSocket + TLS 传输模式
  - name: "教学占位-VLESS-WS"
    type: vless
    server: cdn-edge.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000201
    tls: true
    network: ws
    servername: cdn-edge.example.invalid
    ws-opts:
      path: "/vless-ws"
      headers:
        Host: cdn-edge.example.invalid

  # 形态 B：最新免自买域名与证书直连方案：VLESS + XTLS-Vision + Reality
  - name: "教学占位-VLESS-Reality"
    type: vless
    server: 198.51.100.10 # RFC 5737 保留教学示例测试 IP
    port: 443
    uuid: 00000000-0000-0000-0000-000000000202
    tls: true
    network: tcp
    flow: xtls-rprx-vision
    servername: target.example.invalid
    client-fingerprint: chrome
    reality-opts:
      public-key: EXAMPLE_BASE64_PUBLIC_KEY_PLACEHOLDER
      short-id: 1a2b3c4d
```

## 四之三、站内资料「明确记载采用 VLESS 协议」的机场品牌及适配客户端盘点

根据全品牌数据库统计，在档案简介明确标明采用 **VLESS** 协议的品牌（注：不排除其他未明标具体协议名的品牌实际订阅中也含部分 VLESS 节点）包括以下 **17 家**：

| 排名与品牌档案 | 线路记载特征 | 资料记载客户端支持 | 第三方订阅兼容核对判定 |
|---|---|---|---|
| #01 [光速云](/brands/guangsuyun/) | IEPL, IPLC, 企业级内网专线 | 自研客户端及Clash、Shadowrocket；具体系统及套餐限制需核对 | 资料记载支持第三方订阅 |
| #04 [微风网络](/brands/breezenet/) | IEPL, 原生IP | 原清单未统一明确具体订阅客户端名单 | 未明确记载 |
| #05 [大佬云](/brands/dalaoyun/) | IEPL | 资料列自研客户端及第三方订阅，具体软件未列 | 资料记载支持第三方订阅 |
| #08 [速界](/brands/speedworld/) | IEPL | 资料列自研客户端与第三方订阅，具体软件支持待核对 | 资料记载支持第三方订阅 |
| #12 [光年梯](/brands/guangnianti/) | IEPL | 自研客户端与第三方订阅；具体兼容软件需核对 | 资料记载支持第三方订阅 |
| #13 [快狸](/brands/kuaili/) | 内网穿透专线 | 自研客户端；Clash与Shadowrocket仅限一次性订阅，当前无对应一次性价格表 | 仅限一次性套餐开放订阅 |
| #14 [二猫云](/brands/ermaoyun/) | IEPL | 定制客户端；具体通用订阅范围未明确 | 资料记载支持第三方订阅 |
| #16 [小明 Cloud](/brands/xiaoming-cloud/) | 内网穿透专线 | 资料列Clash、Shadowrocket第三方订阅 | 资料记载支持第三方订阅 |
| #18 [Firefly](/brands/firefly/) | IPLC, 原生IP | 正文注明专属客户端且无订阅；其他宣传称不限客户端，需核对 | 未明确记载 |
| #21 [一翻云](/brands/yifanyun/) | IEPL, 住宅IP | 具体订阅格式及客户端清单未给出；品牌称不限设备 | 未明确记载 |
| #22 [SOGO云](/brands/sogoyun/) | IEPL, BGP | 自研客户端，资料列四大系统及主流软路由；正文注明不提供订阅 | 专属客户端为主（不开放订阅） |
| #23 [可信云](/brands/kexinyun/) | IEPL | 资料列第三方客户端支持，软件名单与自研情况未给 | 未明确记载 |
| #26 [闪电鼠](/brands/shandianshu/) | IEPL | 自研客户端与第三方订阅；具体软件未知 | 资料记载支持第三方订阅 |
| #27 [云界线](/brands/yunjiexian/) | IEPL | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #29 [神行加速](/brands/shenxing/) | IEPL | 自研客户端与第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #30 [环球梯](/brands/huanqiuti/) | IEPL | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #31 [梯子云](/brands/tiziyun/) | IEPL | 全平台自研客户端与通用订阅，具体软件格式仍待核对 | 资料记载支持第三方订阅 |

### 4.3.1 可直接支持或经内核配置支持 VLESS 的现代客户端精选列表

| 客户端档案 | 覆盖操作系统 | 底层依赖代理核心 | 状态核对 |
|---|---|---|---|
| [Clash Verge Rev](/clients/clash-verge-rev/) | Windows、macOS、Linux | `Mihomo (Clash.Meta)` | 活跃维护 |
| [v2rayN](/clients/v2rayn/) | Windows、macOS、Linux | `sing-box` | 活跃维护 |
| [FlClash](/clients/flclash/) | Windows、Android、macOS、Linux | `Mihomo (Clash.Meta)` | 活跃维护 |
| [Hiddify](/clients/hiddify/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | 活跃维护 |
| [Karing](/clients/karing/) | Windows、Android、iOS/iPadOS、macOS、Linux | `sing-box` | 活跃维护 |
| [Clash Mi](/clients/clash-mi/) | Windows、Android、iOS/iPadOS、macOS、Linux | `Mihomo (Clash.Meta)` | 活跃维护 |
| [Clash Party](/clients/clash-party/) | Windows（原资料）；macOS、Linux安装包需按发行版核对 | `Mihomo (Clash.Meta)` | 活跃维护 |
| [v2rayNG](/clients/v2rayng/) | Android | `Xray / v2fly` | 活跃维护 |
| [Clash Meta for Android](/clients/clash-meta-for-android/) | Android | `Mihomo (Clash.Meta)` | 活跃维护 |
| [sing-box for Android](/clients/sing-box-android/) | Android | `sing-box` | 活跃维护 |
| [Shadowrocket](/clients/shadowrocket/) | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | `闭源 App Store 规则内核` | 活跃维护 |
| [Stash](/clients/stash/) | iOS/iPadOS（原资料）；Apple TV等以商店为准 | `闭源 App Store 规则内核` | 活跃维护 |
| [Surge 5](/clients/surge-ios/) | iOS/iPadOS | `Surge 专有内核` | 活跃维护 |
| [sing-box for iOS](/clients/sing-box-ios/) | iOS/iPadOS | `sing-box` | 活跃维护 |
| [Potatso](/clients/potatso/) | iOS/iPadOS（原资料） | `Mihomo (Clash.Meta)` | 活跃维护 |
| [Surge Mac](/clients/surge-mac/) | macOS | `Surge 专有内核` | 活跃维护 |
| [sing-box for macOS](/clients/sing-box-macos/) | macOS | `sing-box` | 活跃维护 |
| [v2rayA](/clients/v2raya/) | Linux、部分路由与网关（原资料）；项目亦列Windows、macOS | `Xray / v2fly` | 活跃维护 |
| [sing-box for Desktop](/clients/sing-box-desktop/) | Linux（原资料）；官方目录另列Windows | `sing-box` | 活跃维护 |
| [OpenClash](/clients/openclash/) | OpenWrt | `Mihomo (Clash.Meta)` | 活跃维护 |

## 四之四、使用 VLESS 订阅时三大极易踩坑排查清单

1. **误把 Reality 节点的 `public-key` / `short-id` 在手写粘贴或旧转换API里丢弃**：某些陈旧第三方在线转换工具（不支持现代 Meta/Mihomo 模板）在转换包含 VLESS-Reality 节点时，由于识别不了 `reality-opts` 直接悄悄丢弃参数只生成半截配置，结果导入软件显示出节点名字却死活连不通！切记始终用机场自带原生 Clash Meta/Mihomo 导出入口及现代客户端直连解析。
2. **开着旧版本 Shadowrocket 或 Stash 多年不升级商店客户端**：部分苹果老用户几年前买断后从未切换原购买区 Apple ID 去 App Store 点更新，老版应用在软件里直接把含有 `vless` + `reality` 节点过滤抹光。
3. **用「YAML 结构检查器」一秒判别 VLESS 写法合规性**：改写任何手动拼接文件前将其贴进站内 **[本地离线 YAML 检查器](/config/)**，分别测试目标内核选为 `Mihomo`（通过）对比 `Clash 原版`（直接弹出精准不支持报警）验证字段无漏字。

## 四之五、标明采用 VLESS 协议的活跃品牌可比套餐价格表（跨周期分列对照）

在确定选择基于 VLESS 的机场并备好支持 Mihomo / sing-box 的客户端后，读者可依据下表从原始记录中直接核对月付、年付及一次性套餐门坎（以品牌官网实时下单页面为准）：

| 品牌档案 | 套餐名称 | 计费周期 | 实付金额 | 标称流量 | 重置周期 | 名义每 GB (1x口径) |
|---|---|---|---:|---:|---|---:|
| [光速云](/brands/guangsuyun/) | 光速云·极速版 | 月付 | ¥25 | 168GB | 每月 | ¥0.149/GB |
| [光速云](/brands/guangsuyun/) | 光速云·流光版 | 月付 | ¥34 | 268GB | 每月 | ¥0.127/GB |
| [光速云](/brands/guangsuyun/) | 光速云·量子版 | 月付 | ¥68 | 568GB | 每月 | ¥0.120/GB |
| [光速云](/brands/guangsuyun/) | 光速云·无界版 | 月付 | ¥138 | 900GB | 每月 | ¥0.153/GB |
| [光速云](/brands/guangsuyun/) | 光速云·定制套餐 | 月付 | ¥680 | 500GB | 每月 | ¥1.360/GB |
| [光速云](/brands/guangsuyun/) | 光速云·轻量版 | 年付 | ¥99 | 69GB | 每月 | ¥0.120/GB |
| [光速云](/brands/guangsuyun/) | 光速云·致敬斯诺克147永久套餐 | 一次性付费 | ¥147 | 247GB | 一次性（原文：不过期） | ¥0.595/GB |
| [微风网络](/brands/breezenet/) | 乘风 (Riding) | 月付 | ¥27 | 200GB | 每月 | ¥0.135/GB |
| [微风网络](/brands/breezenet/) | 破风 (Breaking) | 月付 | ¥57 | 500GB | 每月 | ¥0.114/GB |
| [微风网络](/brands/breezenet/) | 御风 (Mastery) | 月付 | ¥127 | 1200GB | 每月 | ¥0.106/GB |
| [微风网络](/brands/breezenet/) | 清风 (Breeze) | 年付 | ¥137 | 100GB | 每月 | ¥0.114/GB |
| [微风网络](/brands/breezenet/) | 信风·不限时 | 一次性付费 | ¥200 | 270GB | 一次性 | ¥0.741/GB |
| [微风网络](/brands/breezenet/) | 长风·不限时 | 一次性付费 | ¥370 | 570GB | 一次性 | ¥0.649/GB |
| [快狸](/brands/kuaili/) | 月付50GB档 | 月付 | ¥15 | 50GB | 每月 | ¥0.300/GB |
| [快狸](/brands/kuaili/) | 月付100GB档 | 月付 | ¥22 | 100GB | 每月 | ¥0.220/GB |
| [快狸](/brands/kuaili/) | 月付250GB档 | 月付 | ¥35 | 250GB | 每月 | ¥0.140/GB |
| [快狸](/brands/kuaili/) | 月付500GB档 | 月付 | ¥95 | 500GB | 每月 | ¥0.190/GB |
| [快狸](/brands/kuaili/) | 月付1TB档 | 月付 | ¥180 | 1.0TB | 每月 | ¥0.176/GB |
| [快狸](/brands/kuaili/) | 年付30GB档 | 年付 | ¥120 | 30GB | 原文未注明重置周期 | 见条款 |
| [二猫云](/brands/ermaoyun/) | 二猫云·白猫套餐 | 月付 | ¥20 | 130GB | 每月 | ¥0.154/GB |
| [二猫云](/brands/ermaoyun/) | 二猫云·橘猫畅玩版 | 月付 | ¥40 | 230GB | 每月 | ¥0.174/GB |
| [二猫云](/brands/ermaoyun/) | 二猫云·牛奶猫尊享版 | 月付 | ¥80 | 430GB | 每月 | ¥0.186/GB |
| [二猫云](/brands/ermaoyun/) | 二猫云·黑猫重度用户版 | 月付 | ¥160 | 850GB | 每月 | ¥0.188/GB |
| [二猫云](/brands/ermaoyun/) | 二猫年付小包 | 年付 | ¥89 | 60GB | 每月 | ¥0.124/GB |
| [二猫云](/brands/ermaoyun/) | 二猫云·不限时套餐 | 一次性付费 | ¥99 | 100GB | 一次性 | ¥0.990/GB |
| [小明 Cloud](/brands/xiaoming-cloud/) | 月付-600G | 月付 | ¥5 | 600GB | 每月 | ¥0.008/GB |
| [小明 Cloud](/brands/xiaoming-cloud/) | 月付-1500G | 月付 | ¥7.9 | 1500GB | 每月 | ¥0.005/GB |
| [小明 Cloud](/brands/xiaoming-cloud/) | 月付-3000G | 月付 | ¥16 | 3000GB | 每月 | ¥0.005/GB |
| [小明 Cloud](/brands/xiaoming-cloud/) | 365天-600G | 1年 | ¥20 | 600GB | 1年 | 见条款 |
| [小明 Cloud](/brands/xiaoming-cloud/) | 365天-2000G | 1年 | ¥40 | 2000GB | 1年 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Lite | 月付 | ¥25 | 150GB | 每月 | ¥0.167/GB |
| [Firefly](/brands/firefly/) | Firefly Plus | 月付 | ¥45 | 300GB | 每月 | ¥0.150/GB |
| [Firefly](/brands/firefly/) | Firefly Blaze | 月付 | ¥85 | 600GB | 每月 | ¥0.142/GB |
| [Firefly](/brands/firefly/) | Firefly Nova | 月付 | ¥150 | 1000GB | 每月 | ¥0.150/GB |
| [Firefly](/brands/firefly/) | Firefly 年付版 | 年付 | ¥96 | 60GB | 每月 | ¥0.133/GB |
| [Firefly](/brands/firefly/) | Firefly 不限时 | 一次性付费 | ¥100 | 100GB | 一次性 | ¥1.000/GB |
| [Firefly](/brands/firefly/) | Firefly Lite | 季付 | ¥67 | 150G/月 | 每月 | ¥0.149/GB |
| [Firefly](/brands/firefly/) | Firefly Plus | 季付 | ¥121 | 300G/月 | 每月 | ¥0.134/GB |
| [Firefly](/brands/firefly/) | Firefly Blaze | 季付 | ¥229 | 600G/月 | 每月 | ¥0.127/GB |
| [Firefly](/brands/firefly/) | Firefly Nova | 季付 | ¥400 | 1000G/月 | 每月 | ¥0.133/GB |
| [Firefly](/brands/firefly/) | Firefly Lite | 半年付 | ¥127 | 150G/月 | 每月 | ¥0.141/GB |
| [Firefly](/brands/firefly/) | Firefly Plus | 半年付 | ¥229 | 300G/月 | 每月 | ¥0.127/GB |
| [Firefly](/brands/firefly/) | Firefly Blaze | 半年付 | ¥433 | 600G/月 | 每月 | ¥0.120/GB |
| [Firefly](/brands/firefly/) | Firefly Nova | 半年付 | ¥750 | 1000G/月 | 每月 | ¥0.125/GB |
| [Firefly](/brands/firefly/) | Firefly Lite | 年付 | ¥240 | 150G/月 | 每月 | ¥0.133/GB |
| [Firefly](/brands/firefly/) | Firefly Plus | 年付 | ¥432 | 300G/月 | 每月 | ¥0.120/GB |
| [Firefly](/brands/firefly/) | Firefly Blaze | 年付 | ¥816 | 600G/月 | 每月 | ¥0.113/GB |
| [Firefly](/brands/firefly/) | Firefly Nova | 年付 | ¥1360 | 1000G/月 | 每月 | ¥0.113/GB |
| [Firefly](/brands/firefly/) | Firefly Lite | 两年付 | ¥420 | 150G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Plus | 两年付 | ¥756 | 300G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Blaze | 两年付 | ¥1428 | 600G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Nova | 两年付 | ¥2399 | 1000G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Lite | 三年付 | ¥540 | 150G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Plus | 三年付 | ¥972 | 300G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Blaze | 三年付 | ¥1836 | 600G/月 | 每月 | 见条款 |
| [Firefly](/brands/firefly/) | Firefly Nova | 三年付 | ¥3119 | 1000G/月 | 每月 | 见条款 |
| [一翻云](/brands/yifanyun/) | 轻享版 | 月付 | ¥20 | 150GB | 每月 | ¥0.133/GB |
| [一翻云](/brands/yifanyun/) | 舒享版 | 月付 | ¥35 | 350GB | 每月 | ¥0.100/GB |
| [一翻云](/brands/yifanyun/) | 尊享版 | 月付 | ¥55 | 600GB | 每月 | ¥0.092/GB |
| [一翻云](/brands/yifanyun/) | 极致版 | 月付 | ¥95 | 1.2TB | 每月 | ¥0.077/GB |
| [一翻云](/brands/yifanyun/) | 98¥·年付小包 | 年付 | ¥98 | 60GB | 每月 | ¥0.136/GB |
| [一翻云](/brands/yifanyun/) | 轻享版·不限时包 | 一次性付费 | ¥100 | 100GB | 一次性 | ¥1.000/GB |
| [一翻云](/brands/yifanyun/) | 舒享版·不限时包 | 一次性付费 | ¥200 | 250GB | 一次性 | ¥0.800/GB |
| [一翻云](/brands/yifanyun/) | 尊享版·不限时包 | 一次性付费 | ¥400 | 500GB | 一次性 | ¥0.800/GB |
| [SOGO云](/brands/sogoyun/) | 基础版 | 月付 | ¥25 | 150GB | 每月 | ¥0.167/GB |
| [SOGO云](/brands/sogoyun/) | 优选版 | 月付 | ¥45 | 350GB | 每月 | ¥0.129/GB |
| [SOGO云](/brands/sogoyun/) | 强化版 | 月付 | ¥80 | 550GB | 每月 | ¥0.145/GB |
| [SOGO云](/brands/sogoyun/) | 顶配版 | 月付 | ¥150 | 1.1TB | 每月 | ¥0.133/GB |
| [SOGO云](/brands/sogoyun/) | 小包-年付版 | 年付 | ¥98 | 60GB | 每月 | ¥0.136/GB |
| [SOGO云](/brands/sogoyun/) | SOGO基础餐不限时版 | 一次性付费 | ¥120 | 120GB | 一次性 | ¥1.000/GB |
| [SOGO云](/brands/sogoyun/) | SOGO优选餐不限时版 | 一次性付费 | ¥220 | 250GB | 一次性 | ¥0.880/GB |
| [SOGO云](/brands/sogoyun/) | SOGO强化餐不限时版 | 一次性付费 | ¥450 | 500GB | 一次性 | ¥0.900/GB |
| [SOGO云](/brands/sogoyun/) | SOGO至尊餐不限时版 | 一次性付费 | ¥850 | 1.0TB | 一次性 | ¥0.830/GB |

### 4.5.1 从老旧停更原版 Clash 升级以支持 VLESS 的无痛迁徙三步
1. 在原废弃客户端关闭系统代理及 TUN 防止端口占用残留；2. 从官方仓库下载安装 **[Clash Verge Rev](/clients/clash-verge-rev/)**、**[Clash Party](/clients/clash-party/)** 或 **[FlClash](/clients/flclash/)**；3. 复制官网最新 Clash 订阅链接重新拉取（触发后端下发完整的 `vless` + `reality` 节点表）。

## 五、常见问题解答

<FaqList />

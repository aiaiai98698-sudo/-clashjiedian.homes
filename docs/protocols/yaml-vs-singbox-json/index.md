---
title: Clash YAML与sing-box JSON配置格式区别：内核生态、规则写法与转换边界｜clash节点
h1: Clash YAML 与 sing-box JSON 配置文件区别：语法体系、性能哲学与兼容转换边界
description: 对比 Mihomo 体系的 YAML 配置文件与 sing-box 生态的 JSON 配置文件在可读性、严格程度、协议表达能力与机场订阅分发上的现实差异。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "我能直接把 Clash 的 .yaml 文件改个后缀名变成 .json 放进 sing-box 或 HomeProxy 用吗？"
    a: "绝对不能！YAML 与 JSON 不光语法括号缩进不同，Clash/Mihomo 与 sing-box 两套内核在顶层配置结构、`outbounds` 命名体系、`route.rules` 匹配树以及 `.mrs` vs `.srs` 二进制规则格式上截然两套机制，强改后缀只会瞬间全部解析失败。"
  - q: "目前国内商用机场默认支持程度更高的是 Clash YAML 还是 sing-box JSON？"
    a: "在国内机场商业后台中，针对 Mihomo（原 Clash.Meta）的 Clash YAML 订阅仍然拥有最高覆盖面和最悠久规则兼容性；但近年来支持 `sing-box` 客户端 User-Agent 自动识别下发 JSON 模板的新建或升级面板也在快速发展，使用 Hiddify/Karing 等软件前可先查看对应机场支持政策。"
  - q: "sing-box 和 Mihomo 在同样电脑和同样节点上跑测速，哪个速度明显更快？"
    a: "同一节点物理带宽与线路条件下两者实际网络极限吞吐几乎没有可感知差距，区别更多在内存资源控制、规则加载方式以及特定环境（例如 sing-box 对多协议复合生态大一统架构或 OpenWrt nftables 契合度，而 Clash Verge Rev 在中文桌面可视化操作与 JS 扩展脚本上的成熟生态）。"
  - q: "为什么我按照网上的老教程写出来的 sing-box JSON 在最新版客户端启动时报错？"
    a: "sing-box 版本演进迭代极为激进且非常注重架构干净重构（如 `1.10` / `1.11` 版本起彻底清理弃用了旧式 inbound dns 字段及老式 outbound `dns` 写法，全面转向新的 `route` 动作行为 action 体系），因此千万不要乱照搬超过一两年前的旧教程 JSON 文本硬塞进最新版客户端，必须核对当前官方版本变更说明。"
  - q: "YAML 的 `.mrs` 规则集文件能直接放进 sing-box `rule_set` 用吗？"
    a: "不能混用。`.mrs` 是 Mihomo 内核专属二进制紧凑规则文件；sing-box 使用的独立二进制规则格式扩展名为 `.srs`。两者内部编码格式完全不同，混配会立即报错解码失效。"
  - q: "如果不小心在 JSON 里多写了一个结尾逗号，或者加了 `# 注释`，会有什么提示？"
    a: "严格按照 RFC 8259 标准的 JSON 解析器不允许任何行内注释或数组/对象最后一项的尾随逗号（Trailing Comma），遇到后直接整体报错 `unexpected character` 导致所有节点一条也加载不出来；相对而言 YAML 允许任意加 `#` 注释记录笔记，对人工手写微调友好得多。"
  - q: "我想检查手头上那份不知道能不能通的 Clash YAML 配置有没有语法错，在哪里检查最安全？"
    a: "直接打开本站纯粹运行在浏览器客户端内存中的 [Clash YAML 结构检查器](/config/)，无需任何后端上传也不会把您的域名和密码透露到外部，即可检验语法、字段兼容性及策略组环路。"
  - q: "对于既装了电脑、安卓手机又装了 iPhone 的用户，怎么搭配置体系最省心？"
    a: "目前最连贯省心的体系是全面以现代 Mihomo YAML 订阅为核心主线：桌面电脑使用 Clash Verge Rev / Clash Party / FlClash，安卓用 FlClash 或 Clash Meta for Android，iOS 如习惯同款全套 YAML 规则用 Stash（或按机场专用端配 Shadowrocket），软路由用 OpenClash 或 Nikki，全生态规则逻辑心智完全一以贯之。"
---

# Clash YAML 与 sing-box JSON 配置文件区别：语法体系、性能哲学与兼容转换边界

## 一、核心工程定位差异（Answer-First）

**Clash（Mihomo）选择的 `YAML` 以人工阅读和分层规则编辑直观为导向；`sing-box` 选择的 `JSON` 则更偏程序标准化序列化、零缩进歧义与通用多协议模块化。**

---

## 二、系统维度深度对照

| 技术维度 | Clash / Mihomo YAML | sing-box JSON |
|---|---|---|
| **语法严谨性** | 缩进（2 空格）敏感，支持 `#` 注释与锚点复用，人手微调极方便 | 花括号 `{}` 与双引号极其严格，标准 JSON **原生不支持注释**，人工少写一个逗号即全部失效 |
| **规则写法** | `rules` 扁平清单自上而下顺序匹配 | `route.rules` 结构化数组，支持复合对象条件匹配与统一入站/出站解耦 |
| **底层内核与典型客户端** | Mihomo：Clash Verge Rev、Clash Party、FlClash、OpenClash | sing-box：Hiddify、Karing、NekoBox（部分）、sing-box for iOS/Desktop、HomeProxy |
| **机场后台原生态支持** | 国内第三方机场面板事实上的第一标准输出格式 | 近两年快速增长，部分新或全面面板已内置 `sing-box` UA 自动下发 |

---

## 三、跨格式转换时最容易出现的两类故障

1. **忽略客户端真实 UA（User-Agent）导致格式错位**：若在仅适配 Clash 的老订阅后直接切换使用 sing-box 客户端且未触发转换端点，拿回来的纯 YAML 文本在 JSON 解析器中会立即提示 `unexpected token` 语法失败。
2. **字段丢失或高级 DNS 语义错配**：部分转换后端在将复杂 Mihomo `nameserver-policy` 或 `sniffer` 策略转写进 JSON 时可能未对齐最新 `1.10+ / 1.11+` sing-box `route` 架构变化（如弃用旧式 inbound dns tag 写法），导致导出的配置在实际使用时 DNS 循环报错。建议直接优先使用原生支持客户端，或者随时关注机场官方面板提供的独立客户端指南。

<!-- CLUSTER3_ENRICH_START -->

## 三之二、字段级迁移转换对照字典（Mihomo YAML ↔ sing-box JSON）

即使两个生态在底层支持的协议清单高度重合（都完整兼容 VLESS-Reality、Shadowsocks-2022、Trojan、Hysteria 2），它们配置文件内部的结构树、路由写法与 DNS 模型完全走上两条道路：

| 配置功能块 | Clash / Mihomo YAML 写法归属 | sing-box JSON 对应对象路径 | 跨格式转换极易失败的盲区 |
|---|---|---|---|
| **本地入站端口** | `mixed-port: 7890` / `tun:` 顶层平铺 | `inbounds: [{ "type": "mixed", ... }, { "type": "tun", ... }]` | sing-box 将所有入站（SOCKS/HTTP/Mixed/TUN/Redirect）统一抽象进 `inbounds` 数组 |
| **出站节点服务器** | `proxies: [{ name, type, server, port, ... }]` | `outbounds: [{ "tag": "...", "type": "vless", ... }]` | `tag` 对 `name`，且内置直连、阻断、DNS 都要作为独立 outbound item 写全（如 `{ "type": "direct", "tag": "direct" }`） |
| **分组选择器** | `proxy-groups: [{ type: select/url-test }]` | `outbounds: [{ "type": "selector" / "urltest", "outbounds": [...] }]` | sing-box 把策略组一并统一视作出站控制器放进 `outbounds` 中 |
| **分流规则阵** | `rules: [ "DOMAIN-SUFFIX,a.com,组" ]`（简写逗号串） | `route: { "rules": [ { "domain_suffix": ["a.com"], "outbound": "组" } ] }` | **重大差异**：sing-box 严禁单条字符串拼接，必须写成结构化 JSON 键值对；且 1.11+ 版本废弃旧版 `sniff` / `dns` inbound 模式转向 `route.rules` 新式 action 动作（`{"action": "sniff"}` / `{"action": "hijack-dns"}`）！ |
| **规则外部集** | `rule-providers`（`.mrs` 二进制库） | `route.rule_set`（`.srs` 二进制规则集合文件） | `.mrs` 与 `.srs` 二进制文件规格彻底不互通！转格式时若没有把远端 URL 换为对应的 `.srs` 来源包会立刻全部报 404 或解码失败 |
| **注释与扩展能力** | 原生任意行首支持 `#` 注释；桌面端普遍配 Merge/JS 脚本 | **标准 JSON 规范彻底禁止 `#` 或 `//` 注释以及末尾多余逗号！** | 随便在某个 JSON 配置文件手动加一行 `# 我的备注` 或末行留了一个逗号，整个软件当场彻底拒载报错 |

## 三之三、代码实景对照：同一个分流场景下两套配置骨架对比（`.example.invalid`）

```yaml
# 1. Mihomo (Clash YAML) 极简分流规则骨架
mixed-port: 7890
mode: rule
proxies:
  - name: "节点-SG-01"
    type: trojan
    server: sg.example.invalid
    port: 443
    password: demo-token
proxy-groups:
  - name: "节点选择"
    type: select
    proxies: ["节点-SG-01", "DIRECT"]
rules:
  - DOMAIN-SUFFIX,example.invalid,节点选择
  - GEOIP,CN,DIRECT,no-resolve
  - MATCH,节点选择
```

```json
// 2. sing-box JSON 结构示意（注意实际写进标准 .json 配置文件时不可保留本行注释！）
{
  "inbounds": [
    { "type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1", "listen_port": 7890 }
  ],
  "outbounds": [
    { "type": "selector", "tag": "节点选择", "outbounds": ["节点-SG-01", "direct"] },
    { "type": "trojan", "tag": "节点-SG-01", "server": "sg.example.invalid", "server_port": 443, "password": "demo-token" },
    { "type": "direct", "tag": "direct" }
  ],
  "route": {
    "rules": [
      { "domain_suffix": ["example.invalid"], "outbound": "节点选择" },
      { "ip_is_private": true, "outbound": "direct" }
    ],
    "final": "节点选择"
  }
}
```

## 三之四、双阵营客户端清单与「为什么不要轻信陌生在线转换网站」？

对照站内 [28 款代理客户端数据库](/clients/)：
- **专注 Clash / Mihomo YAML 生态主力端**：Clash Verge Rev、Clash Party、FlClash、Clash Nyanpasu、Clash Mi、Clash Meta for Android、OpenClash、Nikki、Stash (iOS)。
- **原生面向 sing-box JSON 生态主力端**：Hiddify、Karing、sing-box (Desktop / Android / iOS)、HomeProxy (OpenWrt)。
- **防泄露与稳定性原则**：千万不要图一时方便把从机场面板拿到的私密 Clash 订阅地址粘贴给来历不明的三方「在线 Clash 转 sing-box 转换站」，那样相当于把你账号 Token 交进对方后端服务器日志（详见 [订阅链接防外泄与隐私边界](/subscriptions/privacy-and-permissions/)）。若一定要换格式，优先选看服务商自己官网面板有没有自带 sing-box UA 分发通道，或者直接挑选原生支持 Mihomo YAML 的对应端免折腾转换。

## 三之五、五组高频实用功能在 Clash YAML 与 sing-box JSON 中的核心语法对照

| 常用工程场景需求 | Clash / Mihomo YAML 实现字段关键词 | sing-box JSON (1.11+) 实现对应写法关键词 |
|---|---|---|
| **全局屏蔽特定内网域名直连不走代理** | `rules:` 加 `- DOMAIN-SUFFIX,lan.example,DIRECT` | `route.rules:` 内写 `{"domain_suffix": ["lan.example"], "outbound": "direct"}` |
| **跳过特定域名的 Fake-IP 生成真实内网 IP** | `dns.fake-ip-filter` 清单 | `dns.fakeip` 配合 `dns.rules` 过滤指派国内 `local` DNS 上游对象 |
| **接管全操作系统命令行及未遵循代理软件** | `tun: { enable: true, stack: mixed, auto-route: true }` | `inbounds:` 内增加 `{"type": "tun", "stack": "mixed", "auto_route": true}` |
| **多节点每隔十分钟防抖自动测速优选** | `proxy-groups` 写 `type: url-test, tolerance: 100` | `outbounds` 写 `type: urltest, tolerance: 100, interval: "10m"` |
| **开启域名嗅探挽救纯裸 IP 发起的连接** | `sniffer: { enable: true, parse-pure-ip: true }` | 在 `route.rules` 首项配置新式 `{"action": "sniff"}` 动作规则 |

### 3.5.1 全数据库 28 款代理客户端格式站位清单（确认选软件不跑偏）

| 客户端档案 | 覆盖系统平台 | 核心引擎 | 格式站位说明 |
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

### 3.5.2 sing-box 1.11+ 与 Mihomo 升级过渡期的三大高发踩坑排错笔记

1. **盲目从老博客复制 `sing-box 1.8` 旧版 JSON 引发新版直接拒载报错**：`sing-box` 团队对向后兼容性较为克制且经常大刀阔斧重构 schema；例如早期写在 DNS 模块和 `route` 里的传统 `sniff` 入站开关及老写法 `outbound: dns-out` 均在新版本被淘汰替换为明确规则动作 `{ "action": "sniff" }` 与 `{ "action": "resolve" }`。如果在最新版 [Hiddify](/clients/hiddify/) 或 [HomeProxy](/clients/openwrt/) 中报错提示 `legacy option deprecated or removed`，根源即在此；
2. **把 Clash YAML 的 JavaScript 覆写脚本误当成通用的配置修改能力**：[Clash Verge Rev](/clients/clash-verge-rev/) 极度强大的全局 `Script / Merge` 功能属于 Mihomo 客户端生态特有扩展；`sing-box` 系列客户端无法执行这类 JavaScript 钩子，转换后仅生成纯静态单次快照 JSON；
3. **混合使用两种生态前务必核实面板后台 UA 适配**：购买支持第三方订阅的服务（例如光速云、星岛梦等记录列表内服务商）时，先确认官方管理面板是只吐出标准 Clash YAML，还是同步兼容了 `sing-box` 原生 UA 输出——避免在客户端报错后再瞎换第三方高风险在线转换工具。

### 3.5.3 同一个 VLESS 占位节点在 Clash YAML 与 sing-box JSON 中的并排实写法对照（安全脱敏示例）

下面以同一个安全保留演示地址 `vless-node.example.invalid:443` 为例，直观展示两个体系截然不同的描述结构——看懂这两段配置即彻底告别盲找万能转换网站的困扰：

```yaml
# 1. Mihomo / Clash Verge Rev 标准 YAML 节点写法（缩进敏感，支持行内注释）
proxies:
  - name: "示例-新加坡VLESS"
    type: vless
    server: vless-node.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000000
    network: ws
    tls: true
    servername: cdn-front.example.invalid
    client-fingerprint: chrome
    ws-opts:
      path: /example-ws-path
      headers:
        Host: cdn-front.example.invalid
```

```json
{
  "outbounds": [
    {
      "type": "vless",
      "tag": "示例-新加坡VLESS",
      "server": "vless-node.example.invalid",
      "server_port": 443,
      "uuid": "00000000-0000-0000-0000-000000000000",
      "tls": {
        "enabled": true,
        "server_name": "cdn-front.example.invalid",
        "utls": { "enabled": true, "fingerprint": "chrome" }
      },
      "transport": {
        "type": "ws",
        "path": "/example-ws-path",
        "headers": { "Host": "cdn-front.example.invalid" }
      }
    }
  ]
}
```

### 3.5.4 新手在两种配置语法之间选型的黄金判断口诀
- **95% 桌面、安卓与 OpenWrt 普通场景选 Mihomo YAML**：插件生态成熟、支持零风险 JavaScript/Merge 局部规则覆写、方便对接全网最广泛机场的 Clash 订阅链接，配合本站在浏览器纯本地不上传脱敏运行的 **[YAML 结构检查器](/config/)** 可快速消除格式隐患；
- **重度多端一体或明确选用 sing-box 内核家族时选原生 JSON**：例如使用 **Karing / Hiddify / HomeProxy** 时，直接向机场后台请求或拉取原生 sing-box 订阅，绝不要把别人发在网页上的来历不明在线转换接口拿来贴个人带 Token 真实链接。

## 四、常见问题解答

<FaqList />

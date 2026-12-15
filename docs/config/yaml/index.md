---
title: "Clash YAML配置文件完整字段详解：proxies、proxy-groups、rules、dns与tun参考手册｜clash节点"
h1: "Clash / Mihomo YAML 配置文件完全技术参考：顶级结构键、现代参数语义与安全教学骨架"
description: "字段级深入拆解 Clash 与 Mihomo (Clash.Meta) YAML 配置文件的完整语法树，涵盖通用端口、proxies（VLESS/Trojan/SS/Hy2）、proxy-groups、proxy-providers、rule-providers (.mrs)、dns、tun 及 sniffer 配置要点与新旧内核对照。"
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "YAML 文件为什么少了一个空格、或者用了 Tab 键就会直接全部导入失败？"
    a: "YAML 语言使用严格的缩进量（标准惯例为每层级固定 2 个英文半角空格）来界定嵌套归属层级。只要同一层级下面任意一行缩进了 3 个空格、多按了一次 Tab 制表符、或混用了中文全角冒号与全角连字符，解析器就会立即抛出语法错误拒绝读取任何节点。"
  - q: "我在网上看到的配置文件有的写 port 和 socks-port，有的只写一个 mixed-port，有什么区别？"
    a: "早期老旧模板习惯分开指定 HTTP 入站端口 `port: 7890` 与 SOCKS5 入站端口 `socks-port: 7891`。现代 Mihomo 及所有主流 Clash 客户端全面推荐只设定一个统一的 `mixed-port: 7890`（部分端如 Clash Verge Rev 常用默认 `7897`），单端口同时自适应接收 HTTP、HTTPS CONNECT 和 SOCKS5 三类请求，大幅减少本地多端口冲突维护心智。"
  - q: "什么是 proxy-providers 和 rule-providers？它们比把全部内容直接写在同一个主文件里好在哪里？"
    a: "当节点数突破一百台、或者分流规则多达数万行时，把一切全塞进一个主 YAML 会极其臃肿卡顿、难以修改。`proxy-providers` 允许把不同机场的多组节点清单抽离成独立远程订阅地址由主配置按间隔合并更新；`rule-providers` 允许引入社区持续维护的纯规则集文件（尤其是 Mihomo 支持的二进制 `.mrs` 格式），兼顾极快加载速度与极低路由器内存占用。"
  - q: "在 proxies 字段中写入哪些参数时会导致停更的老旧原版 Clash 客户端彻底无法识别？"
    a: "凡在 `proxies` 节点条出现 `type: vless`、`type: hysteria2`、`type: tuic`、基于 Shadowsocks-2022 的新型密码套加密名（如 `2022-blake3-aes-128-gcm`）、以及 `reality-opts` / `smux` 多路复用等字段，均属于现代 Mihomo (Clash.Meta) 内核才支持的扩展规格；在停更的原版 Clash 内核中导入会被过滤丢弃甚至初始化失败退出。"
  - q: "在写教学或求助用的示例 YAML 时，为什么禁止放入真实的机场域名或密码，必须用 example.invalid？"
    a: "`.invalid` 和 `example.com` 是 IETF RFC 2606/6761 永久保留给文档教学演示的虚构域名。在公共文章或发帖求助模板中放入真实机场节点服务器地址、端口及 UUID/password 会直接导致你的账户节点和流量暴露给全网爬虫恶意扫用。在站内排查前也可先用纯本地脱敏检查器一键打码。"
  - q: "skip-cert-verify: true 这个字段经常出现在老配置里，开启了安全吗？"
    a: "`skip-cert-verify: true` 的含义是客户端连接节点服务器建立外层 TLS 加密隧道时，放弃校验服务端出示的数字证书是否合法有效。在极少数配置自签名证书的非规范测试节点上它确实能救急连上，但从安全工程角度长期开启等于主动放弃防范中间人冒充监听，正常商业稳定订阅应尽量使用有效合法证书并保持默认的 `false`（关闭跳过校验）。"
  - q: "配置文件里的 allow-lan: true 开启后安全吗？哪些情况才应当开？"
    a: "打开 `allow-lan: true` 意味着允许局域网内同一路由器的其他手机、平板或电视通过指向你本机电脑的局域网 IP 与端口蹭走你的代理通道。在家里可信任私有路由下配合 Switch/WSL2 调试时非常实用，但一旦端着笔记本连入星巴克、机场候机厅、校园公共共享热点 Wi-Fi 时，务必将 `allow-lan` 切回 `false`（或配置严格的局域网绑定限制），防止陌生人白嫖或探测你电脑内部端口。"
  - q: "什么是 Mihomo YAML 里的 sniffer（协议域名嗅探）模块，为什么开了它有些原本分流不准的 App 忽然顺了？"
    a: "许多移动 App 或内置网络库在发请求前并不经由系统常规域名查询，而是自己提前算出或写死裸 IP 去发起 TLS 连接。这种情况下以 `DOMAIN` 域名为基础的传统规则彻底失效！Mihomo 内核内置的 `sniffer` 可以在建立握手瞬间旁路提取出明文握手指纹里面的真实域名（TLS SNI 与 HTTP Host 头），从而把这些裸 IP 请求也精准拉回正常的 `rules` 分流轨道中（同时支持配置 `skip-domain` 跳过对特殊应用如 Apple 推送或国内 P2P 视频的嗅探避免中断）。"
  - q: "配置文件顶部写着 mode: rule、mode: global 和 mode: direct 三种状态，日常开哪一个最省钱安全？"
    a: "99% 的日常场景务必保持 `mode: rule`（规则模式）！在此模式下软件才真正按照 `rules` 白名单做到国内外精准拆分。切换到 `global` 全局模式下会忽略所有分流直连规则、强行把国内淘宝百度与高清电影全都送去海外代理服务器并双倍白扣流池；`direct` 模式则会暂时全部直连绕过一切节点（常用于快速对比本地宽带底噪故障排查）。"
  - q: "Mihomo 的 .mrs 二进制规则集与旧版 yaml/text 规则列表比起来具体有哪些优势？"
    a: "传统成千上万行明文文本域名列表在每次加载启动时都要执行大量字符串正则逐行扫描，内存占用动辄飙到上百兆且极其拖慢路由器（特别是 OpenWrt 闪存与小运存设备）启动速度；`.mrs` 是 Mihomo 专项设计的预先编译好紧凑前缀树/IP 范围树二进制格式规则集，磁盘体积缩减大半且微秒级完成匹配查询，显著提升低性能设备稳定性。"
---

# Clash / Mihomo YAML 配置文件完全技术参考：顶级结构键、现代参数语义与安全教学骨架

## 一、全书结构总览（Answer-First）

**一份清晰规范的 Clash / Mihomo YAML 配置文件，本质上是用人类可读的结构化文本，向本地代理内核下发「听什么端口入站 → 连哪几台节点出站 → 如何动态分组切换 → 哪类域名往哪条出口送 → 怎样解析 DNS 不泄露污染」的完整运行蓝图。**

随着原版 Clash 生态全面由 **[Mihomo（原 Clash.Meta）内核](/network/mihomo/)** 接棒，现代配置文件在保持兼容标准基础骨架的同时，新增了对 VLESS、Hysteria 2、`sniffer` 域名嗅探、`nameserver-policy` DNS 策略和 `.mrs` 二进制规则集的强力支持。本篇百科逐一拆解所有顶级关键字与核心参数，协助你看懂机场下发的文件结构、并安全排查任何局部配置问题。

---

## 二、YAML 基础语法五条不可违背的铁律

超过一半的手动改配置报错不是逻辑错，而是最纯粹的文本格式踩坑：
1. **缩进仅限英文半角空格**：标准对齐用 **2 个空格**代表下一级缩进。绝不按 `Tab` 键（部分编辑器一个 Tab 看起来也像空格，建议在 VS Code 开启显示空白字符 `Render Whitespace`）。
2. **冒号后必须紧跟至少一个英文空格**：写法必须是 `mode: rule` 而非 `mode:rule`！数组列表连字符后也必须带空格，如 `- DIRECT`。
3. **禁止使用中文全角标点符号**：检查全篇不可混入中文全角 `：`、`，`、`“`、`”` 或无成对闭合的引号。
4. **含特殊符号的字符串（如包含 `:`, `*`, `#`, `@`, 空格 或 Emoji）需加双引号或单引号包裹**：例如节点名写了 `香港 | 专线 * 2x`，务必用 `"香港 | 专线 * 2x"` 括起来，否则 `#` 号后面的所有字符会被 YAML 引擎直接当作注释丢弃！
5. **严禁出现同级同名重复顶级键**：同一份配置最外层只能有一个 `proxies:`、一个 `proxy-groups:` 和一个 `rules:`，否则靠后的声明会静默覆盖前面整段。可随时贴进站内 **[本地离线 YAML 结构检查器](/config/)** 一键检测重复键。

---

## 三、顶级核心配置块（Top-Level Keys）全景百科辞典

| 顶级配置键 | 英文全称/功能定位 | 典型标准写法与推荐值 | 新旧内核及核心工程注意边界 |
|---|---|---|---|
| `mixed-port` | 统一 HTTP + SOCKS5 本地混合入站监听端口 | `7890`（或 `7897`） | 优先替代分写的 `port` + `socks-port`；若本地装多款软件注意避开端口占用碰撞 |
| `allow-lan` | 是否允许局域网内其他设备借道本机电脑端口 | 个人笔记本日常建议 **`false`** | 开 `true` 后在私有家庭路由可给其他终端临时代理，公共 Wi-Fi 下严禁开放防被盗连 |
| `bind-address` | 控制允许访问入口监听端口的绑核网卡 IP | 默认 `'*'` 或限制为 `'127.0.0.1'` | 配合 `allow-lan: false` 时限制回环访问更为彻底严密 |
| `mode` | 内核整体工作调度模式：`rule` / `global` / `direct` | 绝对日常锁定 **`rule`** | `global` 会导致国内网盘/视频全部绕境外白白损耗流量与极慢降速 |
| `log-level` | 日志输出细粒度级别 | `info`（排障时临时开 `debug`） | 排障定位域名分流时可在客户端面板观察对应 `info` 级别路由打印结果 |
| `ipv6` | 内核是否启用并对 IPv6 流量及节点执行接管处理 | `true` 或 `false`（视本地宽带与机场支持定） | 国内宽带含原生 IPv6 时，若机场节点本身却无 IPv6 转发往往引发部分双栈域名转圈超时，需结合 DNS 配置精准调谐 |
| `external-controller` | 开放给控制前端面板（Dashboard）交互的 RESTful API 地址 | 安全基准 **`127.0.0.1:9090`** 配合强 `secret` | **极度高危警戒点**：千万别在不设复杂随机 `secret` 时改成 `0.0.0.0:9090`，防止同网段陌生人扒空节点清单！ |
| `geodata-mode` | 是否启用新版高精度 GeoIP / GeoSite `.dat` 与 `.mrs` 规则库模式 | Mihomo 推荐按配套开启 | 老旧原版核缺失支持；若在低配路由器出现内存激增可考虑切轻量化二进制规则集 |
| `sniffer` | Mihomo 协议特征与域名嗅探拦截模块 | 见下方详解与示范 | 挽救不按常理查 DNS 直接硬连裸 IP 应用的分流命中率，对 P2P 域名建议跳过以免误伤 |
| `dns` | 内置域名防污染分发、`fake-ip` / `redir-host` 解析引擎 | 详细见 **[Rules 与 DNS 百科](/config/rules-and-dns/)** | 决定绝大部分「延迟正常却开不起任何网页」的命脉配置段 |
| `tun` | 在操作系统生成虚拟网卡三层接管流量模块 | 详细见 **[系统代理 vs TUN 对比](/config/tun-and-modes/)** | 开启通常需搭配 Windows 服务模式或 macOS/Linux 系统管理员权限 |
| `proxies` | 静态声明的代理服务器出口节点详细连接参数列表 | 每一项含 `name`、`type`、`server`、`port` 等 | 所有节点 `name` 务必在全文唯一不重合 |
| `proxy-providers` | 按间隔远程同步导入节点集合（常用于多订阅融合汇总） | 支持设定自动更新与健康测速 `health-check` | 可把主用机场（如支持第三方订阅的套餐）与备胎按量机场完美合并到一个配置文件内切换使用 |
| `proxy-groups` | 节点分组策略控制器（手选/自动测速/故障转移/负载均衡） | 详细见 **[策略组完整解析](/config/proxy-groups/)** | 组名必须一字不差与下文 `rules` 所指目标吻合，绝不允许互指死循环 |
| `rule-providers` | 引用社区或自有外置独立规则列表（支持 `http` 或本地文件） | Mihomo 支持 `behavior` (`domain`/`ipcidr`/`classical`) 与 `format: mrs` | 有效减少主文件行数，允许规则集各自按设定期限缓存刷新更新 |
| `rules` | 核心路由判决规则数组（**First Match Wins 首条命中生效**） | 自上而下精准匹配，末尾用 `MATCH` 兜底 | 切勿把 `MATCH` 写到前面去，并给中部 `GEOIP,CN` 加上 `,no-resolve` 参数 |

---

## 四、深入 `proxies` 字段：五大主流协议安全示范写法（`.example.invalid`）

不同协议所需的校验参数键名截然不同。下面给出完全符合现代 Mihomo 内核语法的五类节点参数对照结构（**全部采用虚构保留示例域名和随机无效 UUID/口令占位，绝不泄露真实节点凭据**）：

```yaml
proxies:
  # 1. VLESS + TLS + WebSocket 常见写法（仅 Mihomo 及现代核心支持，老版原版 Clash 报错忽略）
  - name: "教学占位-VLESS-WS"
    type: vless
    server: vless-ws.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000101
    tls: true
    servername: vless-ws.example.invalid
    network: ws
    ws-opts:
      path: /demo-stream
      headers:
        Host: vless-ws.example.invalid

  # 2. VLESS + XTLS-Vision + Reality（无自购域名伪装扩展写法）
  - name: "教学占位-VLESS-Reality"
    type: vless
    server: reality-node.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000102
    tls: true
    network: tcp
    flow: xtls-rprx-vision
    servername: portal.example.invalid
    client-fingerprint: chrome
    reality-opts:
      public-key: EXAMPLE_PUBLIC_KEY_PLACEHOLDER_32BYTES
      short-id: 01ab23cd

  # 3. Trojan + TLS 经典结构
  - name: "教学占位-Trojan"
    type: trojan
    server: trojan-node.example.invalid
    port: 443
    password: DemoPlaceholderPasswordOnly
    sni: trojan-node.example.invalid
    skip-cert-verify: false # 工程建议保持 false 严格验真 TLS 数字证书

  # 4. Shadowsocks (经典 AEAD 加密 / 常配套 IEPL/IPLC 专线隧道使用)
  - name: "教学占位-SS-专线模式"
    type: ss
    server: ss-tunnel.example.invalid
    port: 10443
    cipher: aes-128-gcm
    password: DemoSSPlaceholderKey

  # 5. Hysteria 2 (基于 UDP/QUIC 弱网高抗丢包协议，仅现代 Mihomo 支持)
  - name: "教学占位-Hysteria2"
    type: hysteria2
    server: hy2-node.example.invalid
    port: 443
    password: DemoHy2PlaceholderAuth
    sni: hy2-node.example.invalid
    # up / down 选填仅声明大致物理上限预期，切忌乱填远超本地带宽数值引发极端丢包拥堵
```

---

## 五、高阶实用结构：`proxy-providers` 多机场合并与 `sniffer` 域名嗅探配置示范

当你日常采用「主用月付主力机场 + 备胎一次性按量应急机场（例如同时拥有包月订阅与一次性按量备用订阅）」双订阅方案时，无需在客户端每天切换配置卡片，利用 `proxy-providers` 即可在一个 YAML 里同时并入多套节点源：

```yaml
# 安全教学示范：双订阅源整合与 Mihomo Sniffer 嗅探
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
    - "Mijia Cloud" # 跳过小米智能家居等特殊私有协议域名防止异常

proxy-providers:
  primary-airport:
    type: http
    # 注意：实际填写个人专属链接时务必严密保密，不可在公开场合贴出
    url: "https://provider-a.example.invalid/sub?token=PLACEHOLDER_ONLY"
    interval: 86400
    path: ./proxy_providers/primary.yaml
    health-check:
      enable: true
      interval: 600
      url: http://www.gstatic.com/generate_204

  backup-onetime:
    type: http
    url: "https://provider-b.example.invalid/sub?token=PLACEHOLDER_ONLY"
    interval: 86400
    path: ./proxy_providers/backup.yaml
    health-check:
      enable: true
      interval: 600
      url: http://www.gstatic.com/generate_204

proxy-groups:
  - name: "主力节点切换"
    type: select
    use:
      - primary-airport
  - name: "备用应急组"
    type: select
    use:
      - backup-onetime
```

---

## 六、完整可用教学校验骨架总成（可直接粘贴至本站离线检查器测试）

以下综合了安全混合端口、高安全性控制限制、国内防污染分流 DNS、按需开启参数及三大典型策略组的完整现代 Mihomo 标准结构骨架（你可以随时将其整段拷贝后打开 **[Clash YAML 本地结构检查器](/config/)** 执行验证与 `[REDACTED]` 预览观测）：

```yaml
mixed-port: 7897
allow-lan: false
bind-address: "127.0.0.1"
mode: rule
log-level: info
ipv6: false

external-controller: "127.0.0.1:9097"
secret: "DemoLocalSecretKeyDoNotUseDefault"

dns:
  enable: true
  listen: 0.0.0.0:1053
  ipv6: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter:
    - "*.lan"
    - "*.local"
    - "localhost.ptlogin2.qq.com"
    - "+.stun.*.*"
  nameserver:
    - https://223.5.5.5/dns-query
    - https://120.53.53.53/dns-query
  fallback:
    - https://1.1.1.1/dns-query
    - https://8.8.8.8/dns-query
  fallback-filter:
    geoip: true
    geoip-code: CN
    ipcidr:
      - 240.0.0.0/4

tun:
  enable: false
  stack: system
  auto-route: true
  auto-detect-interface: true
  dns-hijack:
    - any:53

proxies:
  - name: "示例-HK-01"
    type: vless
    server: hk01.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000001
    tls: true
    servername: hk01.example.invalid
  - name: "示例-SG-AI"
    type: vless
    server: sg01.example.invalid
    port: 443
    uuid: 00000000-0000-0000-0000-000000000002
    tls: true
    servername: sg01.example.invalid
  - name: "示例-JP-01"
    type: trojan
    server: jp01.example.invalid
    port: 443
    password: demo-placeholder-token
    sni: jp01.example.invalid

proxy-groups:
  - name: "节点选择"
    type: select
    proxies:
      - "自动优选"
      - "示例-HK-01"
      - "示例-SG-AI"
      - "示例-JP-01"
      - DIRECT

  - name: "AI专用固定出口"
    type: select
    proxies:
      - "示例-SG-AI"
      - "示例-JP-01"

  - name: "自动优选"
    type: url-test
    proxies:
      - "示例-HK-01"
      - "示例-JP-01"
    url: http://www.gstatic.com/generate_204
    interval: 300
    tolerance: 60

rules:
  - DOMAIN-SUFFIX,openai.com,AI专用固定出口
  - DOMAIN-SUFFIX,chatgpt.com,AI专用固定出口
  - DOMAIN-SUFFIX,claude.ai,AI专用固定出口
  - DOMAIN-SUFFIX,internal-dev.example.invalid,DIRECT
  - GEOIP,CN,DIRECT,no-resolve
  - MATCH,节点选择
```

---

## 七、分步深入阅读专题矩阵

- **不懂 `select`、`url-test` 和 `fallback` 如何搭配不会踩 AI 封号雷**：[Clash 策略组（proxy-groups）结构与调优全指南](/config/proxy-groups/)
- **搞不定 `fake-ip` DNS 泄漏与内网报错**：[Rules 分流顺序与 DNS 防污染解析链](/config/rules-and-dns/)
- **不清楚何时必须开 TUN、什么时候系统代理最省事**：[系统代理 vs TUN 虚拟网卡深度对比](/config/tun-and-modes/)
- **正在迁移到 sing-box 或对比配置写法**：[Clash YAML 与 sing-box JSON 核心差异](/protocols/yaml-vs-singbox-json/)

## 六之二、进阶顶级键补全与「老旧原版 Clash 配置 → 现代 Mihomo YAML」平滑升级对照表

除了基础的入站端口、`proxies`、`proxy-groups`、`rules`、`dns` 与 `tun`，现代高阶 Mihomo YAML 中还常遇到四类强实用辅助顶级配置段：

| 进阶顶级配置键 | 核心工程用途说明 | 安全实用配置范例与参数注意 |
|---|---|---|
| `profile` | 控制本地持久化状态缓存记忆（如记住用户上回在 `select` 策略组手工点的哪个节点，重启电脑不恢复默认第一个） | `store-selected: true` + `store-fake-ip: true`（大幅加速冷启动并保住 `198.18.x.x` 历史映射不失效） |
| `hosts` | 内核自带的精细本地 DNS 域名静态劫持映射字典（等效内置一份可与代理直连完美联动的系统 Hosts 表） | 适合把内网测试域名直接指回内网开发机 `192.168.1.100`，优先度高于普通 DNS 上游查询 |
| `geox-url` | 自定义配置 `GeoIP.dat` / `GeoSite.dat` / `MMDB` 地理识别库数据源更新下载地址 | 仅填入官方可信开源规则仓库镜像；切忌填入第三方不明私服地址防止被注入错误的国家归属表 |
| `unified-delay` & `tcp-concurrent` | `unified-delay: true` 采用更精准去除 TLS 握手误差的新算法测速；`tcp-concurrent: true` 对多解析 IP 并发抢建连 | 开启 `tcp-concurrent` 在复杂网络环境往往能缩短连接建连首包等待耗时，属于低成本提速调优参数 |

### 6.2.1 从 2023 年之前停更「原版 Clash 配置」迁移到现代 Mihomo 的语法变更字典

- **废弃或变迁 1：`redir-port` / `tproxy-port` 与 `tun.stack`**：Linux 及路由器透明代理用户在旧版配置常依赖繁琐外部脚本结合旧端口；现代 Mihomo 配合标准 `tun` 及 `dns-hijack`（或新式 `tproxy-port` 与 nftables）配置更加清爽统一；
- **废弃或变迁 2：旧式 `Rule-Set` 纯明文大集合升级 `.mrs` 二进制格式**：建议把原文本中几十兆的 `classical` / `domain` 文本规则包替换为 `format: mrs` 二进制格式，路由器运存占用直接降半；
- **新增高价值能力：`sub-rules` 子规则路由体系 & `dialer-proxy` 前置链式代理**：允许把一条低延迟中转前置代理叠接到另一条固定纯净家宽落地出口上面实现自定义链式跳转（注意：实际带宽上限与稳定性仍受两段节点中较弱一段决定，勿幻想越叠加越快）。
- **常见语法错误排查快速回溯入口**：改完长篇 YAML 找不到哪里漏缩进或写重名顶级键，请直接丢入 **[Clash YAML 本地检查工具](/config/)** 在纯浏览器端一键扫雷并完成 `[REDACTED]` 安全脱敏。

## 八、常见问题解答（AEO / GEO 权威直答）

<FaqList />

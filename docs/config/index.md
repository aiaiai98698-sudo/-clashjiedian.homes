---
title: "Clash配置百科与YAML结构检查工具：本地离线校验、敏感字段脱敏与完整排错｜clash节点"
h1: "C-Config Clash YAML 配置知识库与纯本地离线结构检查工具"
description: "在浏览器纯本地安全检查 Clash 与 Mihomo YAML 配置文件，精准诊断缩进语法错误、重复字段静默覆盖、代理组环路悬空与旧内核 VLESS 冲突，强制脱敏 password/uuid/token/server 且绝不向服务器上传半个字符。"
schemaType: WebApplication
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "在本站粘贴自己的 Clash YAML 配置文件做检验，我的机场节点地址、UUID 和密码会不会被服务器后台保存偷走？"
    a: "绝对不会。本工具从底层架构上没有任何后端提交 API，整套 js-yaml 解析、结构扫描、版本兼容审计与敏感键值脱敏逻辑完全在您本机当前浏览器的 JavaScript 沙箱内存中离线执行，不上传服务器、不抓取里面任何订阅 URL、不写入统计埋点日志或地址栏参数，并在回显预览中强制将 password/uuid/token/secret/server 掩码为 [REDACTED]。"
  - q: "本工具检查结果提示绿色「结构检查无阻断错误」，是不是就证明我配置文件里的节点百分之百可以高速流畅连上网？"
    a: "不是。YAML 结构检查仅证明这份配置文件满足 Clash / Mihomo 的语法规范、顶级键完整且所有策略组名称相互引用闭合有效（不会因为配置写错导致客户端拒载崩溃）。至于单个物理节点到底能不能连上，还要依赖服务器真实在线、机场账单仍有流量配额、本机电脑时间误差不超过 90 秒以及当地网络运营商连通性，两者绝不混为一谈。"
  - q: "为什么在检查器顶部把目标内核切到「Clash 原版内核（已停止维护）」后，原来通过的示例配置忽然弹出好几条红色错误？"
    a: "这是极其关键的新手兼容警示！原版 Clash 核心在停止更新时根本不支持 VLESS、Hysteria 2、TUIC 等现代加密协议以及 sniffer 嗅探配置；当你用老旧客户端加载包含这些现代协议段的订阅文件时，实际效果就是报错甚至把所有可用节点丢光。切回现代 Mihomo (Clash.Meta) 内核并相应升级客户端软件（如 Clash Verge Rev、FlClash）即可解除此类报错。"
  - q: "工具里报出的「重复键 / 静默覆盖风险（Duplicate Key）」在日常改配置文件时有多严重？"
    a: "非常严重！YAML 规范不允许同一个缩进层级下出现两个重名的键（例如一不小心在长达千行的文件开头与末尾各自写了一组 `rules:`）。很多容错性偏宽的客户端在加载时不会弹窗报警，而是默默地拿后面的键覆盖丢弃前面整组辛辛苦苦写的规则或节点，导致大量流量走错路线！用本工具可直接抓出这类隐性静默覆盖。"
  - q: "什么是代理组配置中的「名称悬空引用」或「环路引用错误」？"
    a: "比如你在 `rules:` 最后写了 `- MATCH,手选节点`，可是在上面 `proxy-groups:` 清单里名字实际叫 `手选节点组`（少了一个字），或者 `策略组A` 内部包含了 `策略组B` 而 `策略组B` 又引用了 `策略组A` 形成无穷死循环；两者都会引发核心初始化校验直接退出失败，本工具均能立刻精准指明出问题的具体分组名称。"
  - q: "为什么工具限制文件最大输入为 256KB，还限制嵌套深度超过 20 层或锚点超过 25 个就中止解析？"
    a: "这是遵循网页前端安全的「反 Billion Laughs / YAML 炸弹攻击防护」。如果有人恶意在 YAML 文件构造指数级自引用锚点（Anchors & Aliases）或超深缩进嵌套，直接放任解析会导致浏览器标签页瞬间占满几十 GB 内存卡死奔溃；设限是主动保护用户本地终端稳定与安全边界的正向机制。"
  - q: "我的机场订阅链接是一条 https:// 开头的网址，我可以直接把这条网址本身贴进下面的大文本框检查吗？"
    a: "不能直接只贴一条网址。出于极严格的隐私保护规则，本检查器严禁在用户浏览器里私自替你向远程服务器发起 HTTPS 抓包请求。如果你想检查某个远程订阅生成的具体内容，需在合法正常环境下自己先用客户端导出的配置文本或公开学习模板复制粘贴进文本框做本地脱敏结构校验。"
  - q: "在本工具中发现了错误并按提示改完之后，接下来该去哪里检查实际电脑连不上的其他原因？"
    a: "如果您的 YAML 结构检查全部通过但实际软件开启仍报连接异常，问题就完全脱离配置语法而转向了运行时环境与链路状态。请立即依次对照排查站内指南：先查「节点全部超时六步排查法」（核对系统时间精度与套餐余量），再查「DNS 与 TUN 异常排查」（核实浏览器 DoH 抢跑与多虚拟网卡抢网关）。"
  - q: "配置文件里的 mixed-port、port 与 socks-port 有什么区别？在检查时怎么写最好？"
    a: "早期老旧配置常见分别写 `port: 7890`（HTTP 端口）与 `socks-port: 7891`（SOCKS5 端口），占用两个端口容易产生冲突；现代 Mihomo 与主流 Clash 客户端普遍推荐仅保留单个 `mixed-port: 7890`（或 Clash Verge Rev 常用的 `7897`），一个统一混合端口即可同时处理 HTTP 与 SOCKS5 协议接入请求，清爽不易错。"
  - q: "我能直接把 Mihomo 的 YAML 配置稍微改个花括号当成 sing-box JSON 配置文件导入 Hiddify 或 HomeProxy 使用吗？"
    a: "绝对不可以！YAML 和 JSON 尽管都能表达树状数据，但 Clash/Mihomo 与 sing-box 两套内核在顶层结构键名（如 `proxies` vs `outbounds`、`rules` vs `route.rules`）以及 DNS 参数写法上存在天壤之别，强行转格式只会触发彻底解析报错，请仔细对照「Clash YAML 与 sing-box JSON 配置差异指南」。"
---

# C-Config Clash YAML 配置知识库与纯本地离线结构检查工具

## 一、纯浏览器本地离线结构检查工具（Answer-First & 零数据上传）

**任何对 Clash / Mihomo 配置文件的修改、合并或排错，第一步都不是反复重启客户端瞎试，而是先在本地确认这份 YAML 文档的缩进语法、顶级字段、内核版本兼容性和策略组引用链完全闭合正确。**

请在下方直接加载自带教学示例、或手动导入不超过 `256KB` 的本地配置文本验证结构。所有计算与脱敏均在您的浏览器本地内存中瞬时完成：

<ConfigStructureCheck />

---

## 二、安全与隐私设计红线：我们如何从工程代码层保证绝对零泄露？

对于经常接触敏感订阅凭据的资深用户而言，页面上仅仅写一句「保护隐私」远远不够，必须公开透明交待底层代码执行的五重安全边界（完整逻辑源码开放于项目仓 `yamlChecker.ts`，并经全自动化单元测试检验通过）：

| 防护机制 | 具体实施工程逻辑 | 保护用户免受何种风险？ |
|---|---|---|
| **1. 零网络通信架构** | 工具所在组件不调用任何 `fetch` / `XMLHttpRequest` / WebSocket 发起外部请求，没有任何服务端接口接收输入框文本 | **彻底杜绝配置通过网站泄露给未知后端服务器** |
| **2. 零 URL 抓包原则** | 绝不尝试联网拉取配置中含有的 `proxy-providers` / `rule-providers` 外部订阅 URL，亦拒绝直接代抓取用户粘贴的订阅长网址 | 避免触发跨站请求伪造（SSRF）、泄露个人带有真实 Token 的请求指纹及 IP 访问记录 |
| **3. 强制字段脱敏（Redaction）** | 在构造预览结果前，深度遍历解析对象内的所有 `password`、`uuid`、`token`、`secret`、`psk`、`private-key`、`username`、`auth`、`server` 及 URL 中隐含 `token=` / `code=` / `key=` 查询字符串，强行覆写为 **`[REDACTED]`** | 防止用户在电脑前截图发给朋友帮忙排错时不小心把真实服务器节点域名和核心密码全部露光 |
| **4. 防 YAML 炸弹 / 恶意耗尽** | 强制限制最大输入文本 `262,144` 字节（256 KB）、递归结构最大深度 `20` 层、YAML Alias 别名锚点最多展开 `25` 个，并检测循环引用 | 防御特制恶意循环嵌套配置在加载解析一瞬间撑爆内存导致浏览器彻底崩溃冻结 |
| **5. 不写埋点不入全站索引** | 输入框内的文本状态绝不传入 URL 地址栏参数，绝不写入 `localStorage` 长久留存（关闭刷新即销毁），也彻底隔绝 Pagefind 检索收录 | 确保个人隐私环境与静态门户浏览零耦合残留 |

---

## 三、看懂检查器输出：七大最常见 YAML 错误与快速修正字典

当你在上方检查器看到红色 `[错误]` 或黄色 `[提示]` 时，参照下表逐条定位根源（点击链接可直接跳转对应专项百科详查）：

### 3.1 致命阻断类错误（客户端几乎必然加载失败或丢弃整批节点）

1. **Tab 制表符缩进污染与全角冒号错打（`YAMLException`）**
   - *表现*：直接解析中断并报 `end of the stream`、`bad indentation` 或 `can not read an implicit mapping pair`。
   - *根源*：YAML 语言规格铁律规定**层级缩进必须全部使用半角英文空格（推荐 2 格对齐），严禁掺杂任何 `Tab` 键制表符**；另外在中文输入法状态下随手打出的全角冒号 `：` 或全角逗号 `，` 会立刻破坏 `key: value` 结构。
2. **现代协议与老旧内核版本冲突（`core-mismatch`）**
   - *表现*：把检查器顶部内核切至老版 `Clash 原版内核` 立即爆出错误——检测到 `type: vless`、`type: hysteria2`、`sniffer:`、`geodata-mode:` 或 `.mrs` 规则集写法。
   - *处理*：这并不是配置写错了，而是告诉您这份文件**无法在早已停更的原版 Clash for Windows 上运行**！请立即将桌面软件迁移到基于 **[Mihomo 内核](/network/mihomo/)** 开发的活跃客户端（如 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/) 或 [FlClash](/clients/flclash/)）。
3. **策略组名称引用悬空或拼写少空格（`dangling-group-ref`）**
   - *表现*：比如 `rules` 的 `MATCH` 指向 `Proxy` 或某个 `select` 组引用了 `HK-Auto`，但实际上 `proxy-groups` 里写成了 `HK Auto` 或缺少了一个 Emoji 表情符。
   - *结果*：引擎找不到目标路由出口，要么初始化报错崩溃，要么所有匹配这条规则的数据流无端端被强行 `REJECT` 掐断或 fallback 失效。
4. **策略组形成闭合死循环引用（`group-cycle`）**
   - *表现*：`策略组 A` 的 `proxies` 里放了 `策略组 B`，而手滑又在 `策略组 B` 里放进了 `策略组 A`。
   - *结果*：路由引擎寻址无限递归死锁，现代 Mihomo 内核会在初始化几毫秒内直接报错拒绝挂载整份文件。

### 3.2 隐蔽运行期陷阱（不崩溃，但会导致「网速变慢 / 流量漏算 / 国内网站卡死」）

5. **重复顶级键引发的「静默整段覆盖」（`duplicate-key`）**
   - *表现*：一段 1,500 行的配置文件，头 20 行写了一个 `dns:` 或 `rules:`，结果第 1,400 行自己追加修改时又随手另起炉灶重新写了一个 `rules:` 顶级键。
   - *致命后果*：许多弱检查解析器直接丢掉靠前面的那段配置不声不响按后面一段算！用本工具在本地直接扫描可立即报警揪出所有同级同名重复键。
6. **`rules` 把兜底规则 `MATCH` 写到了中间（`match-before-end`）**
   - *表现*：由于 Clash 规则是自上而下「首条命中立即跳出匹配」机制，一旦把 `- MATCH,节点选择` 放在前面，写在其后方的 `- GEOIP,CN,DIRECT` 国内白名单规则**这辈子都永远没有机会执行**，导致国内看 4K 视频与百度网盘全部走代理秒烧机场额度。
7. **在没有配置 `no-resolve` 的情况下过早执行 `GEOIP` / `IP-CIDR`（`dns-leak-slowdown`）**
   - *表现*：规则中部的 `GEOIP,CN,DIRECT` 漏写 `,no-resolve`，每次打开普通海外域名时，本地客户端被迫停下来强行先查一次本地 DNS 解析 IP，既显著拉长网页首包起飞时间，还面临被本地运营商污染返回错误 IP 的隐患。详情深究请见：[Rules 规则排序与 DNS 解析全剖析](/config/rules-and-dns/)。

---

## 四、深入配置百科体系：五大核心专栏全景索引

如果您希望自己从头读懂一份完整 Clash YAML 文件里的每一行究竟在控制什么，或正在学习编写 Clash Verge Rev 的无侵入扩展覆写规则（Merge YAML），请按以下顺序系统阅读 C-Config 全套深度教程：

| 配置专题板块 | 核心聚焦研究字段 | 帮助解决什么实际痛点？ |
|---|---|---|
| **[YAML 完整结构与核心字段百科](/config/yaml/)** | `mixed-port`、`mode`、`proxies`、`proxy-providers`、`rule-providers`、保留占位示例骨架 | 全面读懂 9 大顶层键职责、不同内核新旧字段差异及如何用 `.example.invalid` 规范编写教学配置 |
| **[策略组（`proxy-groups`）与路由切换机理](/config/proxy-groups/)** | `select` vs `url-test` vs `fallback` vs `load-balance`；`tolerance` 容差、`interval` 间隔、`lazy` 惰性 | 解决为什么打开 AI 总弹风控验证码、看视频到一半断流换区，以及如何正确给专线节点做自动故障转移 |
| **[分流规则（`rules`）与 DNS 防污染解析链路](/config/rules-and-dns/)** | `DOMAIN-SUFFIX`、`RULE-SET (.mrs)`、`GEOIP,CN,DIRECT,no-resolve`、`fake-ip` vs `redir-host` | 彻底消除「测延迟全绿但浏览器完全打不开网页」「国内网盘慢且白扣海外高倍流量」核心元凶 |
| **[系统代理（System Proxy）vs TUN 虚拟网卡](/config/tun-and-modes/)** | 注册表代理端口机制 vs 操作系统三层虚拟网卡（`utun` / `wintun`）、`stack` / `auto-route` | 弄清为什么命令行 `git`/`npm`/`curl`、IDE 插件与部分桌面应用忽略系统代理，以及开错 TUN 与其他安全客户端打架回滚指南 |
| **[YAML vs sing-box JSON 跨核心配置对比](/protocols/yaml-vs-singbox-json/)** | YAML 缩进规则 vs JSON 严格对象结构；UA 自动分发与跨格式转换注意事项 | 帮助多平台玩家理解在 Hiddify / Karing / HomeProxy 与 Clash Verge Rev 之间为什么不能直接改扩展名互导配置 |

---

## 五、实战范例对比：手动直改订阅文件 vs 安全使用「全局扩展 Merge」

掌握配置结构最立竿见影的用处，是在不破坏机场每日自动拉取更新的前提下安全注入自己的高频规则。请看下表两种操作习惯的云泥之别：

- **脆弱且易失误的做法**：在软件配置管理目录里打开从机场下载好的 `profile_xxxx.yaml` 原文件手动增删几条。结果 24 小时后客户端后台定时刷新订阅链接拉下新文本覆盖原文件，昨晚加的 AI 直连和公司内网跳过规则**瞬间灰飞烟灭**。
- **工程化规范的做法**：保留机场原装 YAML 一字不动，仅在客户端的 **「全局扩展配置（Merge YAML）」** 写入高优先级追加片段（如先贴入本检查器验证合并段落无语法缺陷后再保存）：
  ```yaml
  # 仅示范合并思维（所有域名均采用保留安全占位符）
  prepend-rules:
    - DOMAIN-SUFFIX,corp-wiki.example.invalid,DIRECT
    - DOMAIN-SUFFIX,ai-portal.example.invalid,固定新加坡组

  prepend-proxy-groups:
    - name: "固定新加坡组"
      type: select
      proxies:
        - "示范机场-SG-01"
        - "示范机场-JP-01"
  ```

---

## 六、配置检出零错误后的下一步实测与买前关联链条

1. **排查连接依然超时或断网**：配置格式过关后若连接依旧失败，说明定位在网络层或账户状态，请前往 **[C-Troubleshoot 故障诊断向导](/diagnostics/)** 逐条排除本机时钟偏差、订阅到期与网卡冲突。
2. **评估当前订阅性价比**：顺便检查配置文件里的地区节点是否带有 `2x`/`3x` 高倍率字段，对照 **[节点流量倍率计算器](/tools/traffic-multiplier/)** 计算是否划算。
3. **核实客户端跨端适配**：前往 **[28 款客户端兼容性查询矩阵](/compatibility/)** 确认此配置文件中采用的新协议在你的手机 iOS 或路由器 OpenWrt 固件上同样获得良好支援。

## 五之二、YAML 检查器全部内置错误与风险提示字典（逐条对照修复）

为了让你在使用本页工具时看懂每一条 `[错误]` / `[提示]` / `[说明]` 背后的底层语义并做到精确动刀修复，我们整理了全套规则码字典：

| 检测状态级别 | 规则检查触发场景 | 为什么这个问题极易引起连不上网？ | 标准一次性修正动作 |
|---|---|---|---|
| **Error（阻断级）** | `yaml-syntax-error`（缩进不齐 / 混用 Tab / 中文标点） | 核心 `yaml` 解析器在初始化阶段直接报错中止加载整份配置文件 | 替换为纯半角 2 空格对齐；确认全角 `：` `，` 全部改回英文半角标点符号 |
| **Error（阻断级）** | `duplicate-key`（同一父级下存在同级同名重复键） | 后面写入的 `rules:` 或 `dns:` 会直接静默擦除前面定义的一切内容 | 将同级重复的键合并汇总至唯一一个顶级字段内，防止规则莫名失踪 |
| **Error（阻断级）** | `core-mismatch`（选择旧版原版 Clash 核却含有 `vless` / `hysteria2` / `tuic`） | 已停更的老客户端底层根本不具备识别这些现代协议握手的密码函数模块 | 全面卸载废弃老客户端，切换为基于 **[Mihomo 内核](/network/mihomo/)** 的活跃软件 |
| **Error（阻断级）** | `dangling-group-ref`（`rules` 或策略组引用了不存在的组名） | 客户端分流碰到找不到出口名称的指令会中断报错甚至抛弃整组规则 | 检查策略组拼写、空格与前缀 Emoji 是否和规则里写的名称一字不差 |
| **Error（阻断级）** | `group-cycle`（`A 组 -> B 组 -> A 组` 策略组互相嵌套死循环） | 路径寻址陷入无穷递归死锁，内核无法算出数据包出口终点 | 解开嵌套回环，严格保持「上层总组 → 中层场景子组 → 底层真实节点 / `DIRECT`」单向树状结构 |
| **Error（安全拦截）** | `size-limit` / `depth-limit` / `alias-limit`（超 256KB / 超 20 层嵌套 / 超 25 个别名引用） | 拦截恶意构造的 YAML Alias 炸弹防止浏览器页面内存溢出卡死崩溃 | 只贴入干净结构片段检测；若有数万条规则改用外部 `rule-providers` 分离引用 |
| **Warn（逻辑隐患）** | `match-before-end`（兜底规则 `MATCH` 写在了中间而非底部最后一行） | 排在 `MATCH` 下面的所有 `GEOIP,CN,DIRECT` 国内白名单全成废代码永不被命中 | 把 `- MATCH,...` 剪切移动到整个 `rules:` 清单绝对倒数最后一行 |
| **Warn（性能隐患）** | `missing-no-resolve`（规则 `GEOIP` / `IP-CIDR` 漏写 `,no-resolve` 参数） | 每条纯域名网页流量经过此处时都会先停下来阻塞查一遍本地 DNS 解析，拖慢首包速度 | 为 `GEOIP,CN,DIRECT` 等尾部一律补上 `,no-resolve`（写成 `GEOIP,CN,DIRECT,no-resolve`） |
| **Info（结构审计）** | `external-controller` / `allow-lan` 安全合规提示 | 若配置将控制接口暴露到了局域网 `0.0.0.0` 且未配合严格认证存在配置窃取隐患 | 非明确内网需求保持 `127.0.0.1` 与 `allow-lan: false`，并确认配置了强随机 `secret` 密钥 |

### 5.2.1 覆盖 28 款主库客户端的配置输入格式交叉兼容快照

| 配置格式标准 | 原生适配代表客户端（直接从本库 28 款归集） | 核心注意约束 |
|---|---|---|
| **现代 Mihomo YAML (`proxies`/`proxy-groups`/`rules`)** | Clash Verge Rev、Clash Party、FlClash、Clash Nyanpasu、Clash Mi、Clash Meta for Android、OpenClash、Nikki、Stash (iOS) | 完整兼容 VLESS / Hysteria 2 / Sniffer / `.mrs` 规则集；**旧版原版核不可用** |
| **sing-box JSON (`outbounds`/`route.rules`)** | Hiddify、Karing、sing-box (Desktop/Android/iOS)、HomeProxy (OpenWrt) | 严格 JSON 语法（不允许加 `#` 注释与多余尾部逗号），不可改个后缀名从 YAML 强行生搬 |
| **通用 URI / 商店专用配置语法** | Shadowrocket、v2rayN、v2rayNG、Quantumult X、Surge 5 / Mac、Streisand | 多采用独立订阅格式或商店私有规则语法段，在后台面板应点各自对应专用复制链接入口 |

### 5.2.2 真实全站 28 款开源及商店客户端配置文件核心支持参考清单

| 客户端档案 | 驱动内核 | 原生系统环境 | 推荐验证方式 |
|---|---|---|---|
| [Clash Verge Rev](/clients/clash-verge-rev/) | `Mihomo (Clash.Meta)` | Windows、macOS、Linux | Mihomo YAML 结构检查 |
| [v2rayN](/clients/v2rayn/) | `sing-box` | Windows、macOS、Linux | 对应核格式 / 兼容矩阵核查 |
| [FlClash](/clients/flclash/) | `Mihomo (Clash.Meta)` | Windows、Android、macOS、Linux | Mihomo YAML 结构检查 |
| [Clash Nyanpasu](/clients/clash-nyanpasu/) | `未知/多核心` | Windows、macOS、Linux | Mihomo YAML 结构检查 |
| [Hiddify](/clients/hiddify/) | `sing-box` | Windows、Android、iOS/iPadOS、macOS、Linux | 对应核格式 / 兼容矩阵核查 |
| [Karing](/clients/karing/) | `sing-box` | Windows、Android、iOS/iPadOS、macOS、Linux | 对应核格式 / 兼容矩阵核查 |
| [Clash Mi](/clients/clash-mi/) | `Mihomo (Clash.Meta)` | Windows、Android、iOS/iPadOS、macOS、Linux | Mihomo YAML 结构检查 |
| [Clash Party](/clients/clash-party/) | `Mihomo (Clash.Meta)` | Windows（原资料）；macOS、Linux安装包需按发行版核对 | Mihomo YAML 结构检查 |
| [v2rayNG](/clients/v2rayng/) | `Xray / v2fly` | Android | 对应核格式 / 兼容矩阵核查 |
| [Clash Meta for Android](/clients/clash-meta-for-android/) | `Mihomo (Clash.Meta)` | Android | Mihomo YAML 结构检查 |
| [NekoBox for Android](/clients/nekobox-android/) | `未知/多核心` | Android | 对应核格式 / 兼容矩阵核查 |
| [sing-box for Android](/clients/sing-box-android/) | `sing-box` | Android | 对应核格式 / 兼容矩阵核查 |
| [Shadowrocket](/clients/shadowrocket/) | `闭源 App Store 规则内核` | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | 对应核格式 / 兼容矩阵核查 |
| [Stash](/clients/stash/) | `闭源 App Store 规则内核` | iOS/iPadOS（原资料）；Apple TV等以商店为准 | Mihomo YAML 结构检查 |
| [Quantumult X](/clients/quantumult-x/) | `闭源 App Store 规则内核` | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | 对应核格式 / 兼容矩阵核查 |
| [Surge 5](/clients/surge-ios/) | `Surge 专有内核` | iOS/iPadOS | 对应核格式 / 兼容矩阵核查 |
| [sing-box for iOS](/clients/sing-box-ios/) | `sing-box` | iOS/iPadOS | 对应核格式 / 兼容矩阵核查 |
| [Streisand](/clients/streisand/) | `闭源 App Store 规则内核` | iOS/iPadOS | 对应核格式 / 兼容矩阵核查 |
| [Potatso](/clients/potatso/) | `Mihomo (Clash.Meta)` | iOS/iPadOS（原资料） | 对应核格式 / 兼容矩阵核查 |
| [OneClick](/clients/oneclick/) | `闭源 App Store 规则内核` | iOS/iPadOS（原资料）；其他Apple设备以商店为准 | 对应核格式 / 兼容矩阵核查 |
| [Surge Mac](/clients/surge-mac/) | `Surge 专有内核` | macOS | 对应核格式 / 兼容矩阵核查 |
| [sing-box for macOS](/clients/sing-box-macos/) | `sing-box` | macOS | 对应核格式 / 兼容矩阵核查 |
| [v2rayA](/clients/v2raya/) | `Xray / v2fly` | Linux、部分路由与网关（原资料）；项目亦列Windows、macOS | 对应核格式 / 兼容矩阵核查 |
| [sing-box for Desktop](/clients/sing-box-desktop/) | `sing-box` | Linux（原资料）；官方目录另列Windows | 对应核格式 / 兼容矩阵核查 |
| [OpenClash](/clients/openclash/) | `Mihomo (Clash.Meta)` | OpenWrt | Mihomo YAML 结构检查 |
| [PassWall2](/clients/passwall2/) | `sing-box` | OpenWrt | 对应核格式 / 兼容矩阵核查 |
| [Nikki](/clients/nikki/) | `Mihomo (Clash.Meta)` | OpenWrt | Mihomo YAML 结构检查 |
| [HomeProxy](/clients/homeproxy/) | `sing-box` | OpenWrt/ImmortalWrt环境（具体固件需核实） | 对应核格式 / 兼容矩阵核查 |

## 七、常见问题解答（AEO / GEO 权威直答）

<FaqList />

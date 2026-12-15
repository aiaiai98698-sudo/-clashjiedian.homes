---
title: "Clash分流规则(rules)与DNS防污染配置完全解析：解决假延迟、DNS泄露与国内不直连｜clash节点"
h1: "Clash / Mihomo 分流规则（rules）优先级秩序、rule-providers 与 DNS 解析防泄露全景攻略"
description: "系统拆解 rules 自上而下首条命中原则、MATCH 与 no-resolve 关键标志、Mihomo .mrs 二进制规则集优势，以及 fake-ip 与 redir-host 模式下 dns nameserver-policy 协同原理与断网自检方法。"
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "为什么我把国内直连规则写在了配置文件下面，结果打开 B 站和淘宝依然全走了境外代理节点还狂扣流量？"
    a: "绝大多数情况原因出在两处：要么是不小心在策略顶部误选成了 `Global（全局）` 模式；要么是在 `rules:` 列表中部提早写了兜底规则 `- MATCH,节点选择`。Clash 规则遵循严格的自上而下「First Match Wins（首条命中即跳出）」机制，写在 MATCH 下方的任何直连指令全部视为死代码，永远不会得到匹配机会！"
  - q: "为什么教程总反复强调规则中的 `GEOIP,CN,DIRECT` 后面强烈建议加上 `,no-resolve`？"
    a: "当用户请求的是域名（例如一个普通海外站点 `example.com`）并顺序经过 `GEOIP,CN,DIRECT` 时，如果你没有加 `,no-resolve`，客户端为了搞明白该域名 IP 是不是在中国境内而被迫中途暂停流转发、先向本地系统 DNS 发起一次实际解析查询，不仅每次网页加载多拖慢一次查询 RTT，在无加密保护环境下更容易撞上本地被污染 DNS 结果从而把不该直连的请求送偏！加上 `,no-resolve` 会明确告知引擎：「此刻如果手头还不知道它的真实 IP，先跳过这行继续往下面判断」，把境外域名的解析推迟交由远端代理节点本身去纯净执行。"
  - q: "开启 `fake-ip` 模式后抓包总看到浏览器连向 `198.18.0.x` 这段奇奇怪怪的 IP，这是被黑客劫持还是病毒？"
    a: "都不是！`198.18.0.0/15` 是国际网络标准文档 RFC 2544 专门划定保留用于测试与内网映射的专用保留段，不归属于公网任何商业公司。Mihomo 开启 `fake-ip` 增强模式后，在应用请求域名瞬间立刻从这片保留段签发一个假 IP 应付本机操作系统，同时把真正原始域名直接送给海外节点去在目标地真实 DNS 解析连接，从而兼具极佳的首包响应速度并大概率消除本地运营商侧 DNS 污染风险。"
  - q: "既然 `fake-ip` 这么快，为什么部分企业办公软件、校园内网系统或者 PT 下载器开了之后反而提示打不开或连不上？"
    a: "因为极少数专有软件（例如公司安全内网终端、部分需要直接读取真实局域网物理 IP 做认证的插件、STUN 实时语音 P2P 探测或校园认证页）在收到 `198.18.x.x` 虚拟占位地址时会判定异常拒绝握手。解决方法极简单：只需在配置的 `dns.fake-ip-filter` 清单里把对应内网域名（例如 `+.corp.example.invalid` 或 `*.lan`）添加进去，强制它们拿真实物理 IP 直连即可。"
  - q: "客户端列表显示节点绿色 `28ms`，可是打开浏览器任何海外（甚至国内）网站全提示 ERR_NAME_NOT_RESOLVED 或无法访问此网站是怎么回事？"
    a: "这是典型的 DNS 与本地网络解耦合失效故障。三大最高发原因分别是：① Chrome/Edge 等现代浏览器自己偷偷开了「使用安全 DNS（DoH）」，绕过了 Clash 规则管道直接明发包去了被拦截的境外 DoH 服务器导致解析全挂；② YAML 里面的 `dns.enable` 虽开着，但配置里的 `nameserver` / `fallback` 上游 DNS 地址本身断网或不可达；③ 本机曾经崩溃过的老代理留下了残余的虚假系统 DNS 设置（如残留的 `198.18.0.1` 或死端口）。"
  - q: "Mihomo 里的 `nameserver` 与 `fallback` 之间到底是如何配合工作的？为什么不直接全部填 `8.8.8.8` 就完事了？"
    a: "如果你在境内宽带上把全部 DNS 解析一刀切全部只扔给境外的 `8.8.8.8` / `1.1.1.1`，后果是灾难性的：国内视频平台、电商购物 CDN（比如阿里云或淘宝图片节点）会被海外 DNS 误判你在美国从而解析分发到位于北美的慢速镜像服务器！因此正确机制必须依赖「国内域名交给国内可信快速解析（如 `223.5.5.5` 配合 `nameserver-policy`）拿就近极速 CDN IP，境外高敏域名经由安全渠道或代理侧解析防止污染」。"
  - q: "`RULE-SET` 引入外部规则列表和直接写成百上千条明文 `DOMAIN-SUFFIX` 规则有什么差异？"
    a: "直接往主配置里硬塞几千几万行文本规则不仅让人工修改崩溃、超出部分工具编辑器卡顿，还会大幅拉长每次启动初始化的正则构建耗时。利用 `rule-providers` 挂载社区或自行整理的分模块外部清单（尤其是 Mihomo 支持编译好的 `.mrs` 二进制规则格式），可以实现毫秒级字典查表，且各业务分支规则互不干扰按期后台自动热更新。"
  - q: "同一个域名既命中了上面的规则集，又跟下面的规则冲突了，以哪一条算？"
    a: "永远以排在 `rules:` 列表最靠前的第一条匹配结果（First Match Wins） 生效！一旦从第 1 行向下扫描碰到了符合条件的那一条指令（比如第 5 行的直连豁免），内核立即跳出剩余规则扫描并照单放行或转发，哪怕第 500 行的某个大合集里写了相反指令也毫无影响。"
---

# Clash / Mihomo 分流规则（rules）优先级秩序、rule-providers 与 DNS 解析防泄露全景攻略

## 一、核心工程逻辑总括（Answer-First）

<strong>为什么同一台手机、同一个机场订阅，高手用起来既不卡顿国内高清视频又能极速稳住 AI，而新手却频繁陷入「网页转圈打不开」「国内网盘慢且白耗光月度流量」？90% 的差距全藏在 `rules`（分流秩序）与 `dns`（域名如何变成 IP）这两大配置协同之中。</strong>

整套链路的核心原理可以浓缩为三条铁律：
1. <strong>分流规则铁律（自上而下，首条即决）</strong>：`rules` 列表永远由上到下逐行检索匹配，<strong>命中的第一条立刻结束匹配并执行出口动作</strong>；因此「私有特定例外规则（如内网直连 / AI 固定出口）务必放最上面 → 外部规则集 / 国内域名直连放中间 → 带有 `,no-resolve` 的 `GEOIP,CN,DIRECT` 放倒数第二 → `MATCH,默认策略组` 永远独占最后一行」。
2. <strong>DNS 分工铁律（内外各找其主）</strong>：国内域名必须由境内高效直连 DNS 拿取离你家省城最近的 CDN 镜像；海外被干扰域名的最终解析应通过加密通道或在落地侧由<strong>`fake-ip`</strong> 机制安全完成，绝不拿海外 DNS 去解析淘宝百度，也绝不拿未加密本地默认 DNS 去裸查境外高敏站点。
3. <strong>规则体积效率铁律</strong>：在现代 **[Mihomo（Clash.Meta）内核](/network/mihomo/)** 体系下，尽量以 `rule-providers` 搭配二进制 `.mrs` 规则集替代动辄数万行的纯明文规则堆叠，尤其能救活低闪存软路由和安卓后台记忆限制。

---

## 二、常见 `rules` 匹配指令词典与性能优先级对比

不同的规则语法不仅决定筛选颗粒度，也决定代理内核每毫秒需要花费多少 CPU 算力逐行比对：

| 规则前缀关键字 | 匹配方式说明 | 真实安全示范写法（占位域名） | 匹配速度与是否触发 DNS 查询 |
|---|---|---|---|
| <strong>`DOMAIN`</strong> | 全字精确匹配指定完整主机名（不含子域名） | `DOMAIN,api.example.invalid,AI固定组` | <strong>极快</strong>（纯字符串精确哈希比对，零 DNS 查询） |
| <strong>`DOMAIN-SUFFIX`</strong> | 后缀匹配（同时命中根域名及所有各级子域名） | `DOMAIN-SUFFIX,openai.com,AI固定组` | <strong>极快</strong>（前缀倒排树查询，最推荐高频手写规则前缀） |
| <strong>`DOMAIN-KEYWORD`</strong> | 包含任意关键词片段即匹配 | `DOMAIN-KEYWORD,internal-repo,DIRECT` | 较快（子串检索；<strong>谨防词太短误伤无关国内网站</strong>！） |
| <strong>`DOMAIN-REGEX`</strong> | 基于正则表达式精确筛选域名形态 | `DOMAIN-REGEX,^media-[0-9]+\.example\.invalid$,代理组` | 较慢（正则回溯耗算力，仅少量特定规则使用） |
| <strong>`RULE-SET`</strong> | 调用 `rule-providers` 外部预定义整包规则池 | `RULE-SET,cn_domain,DIRECT` | 极快（当使用 Mihomo <strong>`.mrs`</strong> 二进制编译包时比文本快十倍以上） |
| <strong>`PROCESS-NAME`</strong> | 精准抓取发出该网络连接的操作系统进程文件名 | `PROCESS-NAME,curl.exe,AI固定组`（限桌面/Android 且需关闭部分冲突设置） | 快（极适合单独强制某款命令行软件或游戏直连/走代理，<strong>路由器不适用本机进程名</strong>） |
| <strong>`IP-CIDR` / `IP-CIDR6`</strong> | 按具体目标网段与子网掩码精准拦截或放行 | `IP-CIDR,192.168.0.0/16,DIRECT,no-resolve` | 快（<strong>纯域名请求走到这里若没加 `,no-resolve` 会被迫本地先 DNS 查 IP 拖慢速度!</strong>） |
| <strong>`GEOIP`</strong> | 通过本地地理库判定目的 IP 所属国家代码 | `GEOIP,CN,DIRECT,no-resolve` | 中等（典型用来当最后一道国内兜底防线，务必带 `,no-resolve`） |
| <strong>`MATCH`</strong> | 无条件匹配上述所有规则都没拦住的剩余全部请求 | `MATCH,日常默认出口` | O(1) 兜底，<strong>必须永远置于整个 `rules` 数组的最后一行</strong>！ |

---

## 三、深度剖析 DNS 链路：彻底看懂 `fake-ip` 与 `redir-host` 之争

绝大多数「面板显示延迟绿色 25ms，打开任何网页却一直白屏或报 `ERR_NAME_NOT_RESOLVED`」的故障，完全和机场节点快慢无关，根因全都出在 DNS 环节。下面对比 Clash/Mihomo 中两大截然不同的解析运行模式：

### 3.1 `redir-host` 模式（传统实查再转交模式）
1. 浏览器请求 `docs.example.invalid` 时，本地内核先拦下域名向配置的 `nameserver`（与 `fallback`）同时或按策略查询出一个真实公网 IP（假设查回 `203.0.113.5`）；
2. 内核随后拿着域名与 `203.0.113.5` 去自上而下过 `rules` 规则表；
3. 如果命中的是海外代理组，内核将域名转发给海外节点连接。
- <strong>短板所在</strong>：一旦域名未走代理预解析直接碰撞到被运营商干扰或投毒的本地 UDP 53 端口 DNS，或者 `fallback` 海外加密 DNS 本身在当前网络断流超时，整个请求第一步就僵死或拿回假 IP 造成后续连接彻底报废；而且必须先完成一次本地 DNS 往返后才能进入代理建连，首包响应天然慢一拍。

### 3.2 `fake-ip` 增强模式（现代 Mihomo 与流畅体验事实标准）
1. 浏览器刚发出 `docs.example.invalid` 解析请求的 <strong>0.01 毫秒内</strong>，内核根本不傻等公网远程查询结果，而是立刻在自己内存维护一张映射表并瞬时返回给操作系统一个保留虚拟地址<strong>`198.18.0.42`</strong>（来自 RFC 2544 专用测试段 `198.18.0.0/15`）；
2. 操作系统开开心心立刻把访问数据包直接丢给 Mihomo 内核发向 `198.18.0.42`；
3. Mihomo 查自己内部映射字典瞬间反查回这包原来对应域名就是 `docs.example.invalid`：
  - 如果规则判定要 <strong>直连（`DIRECT`）</strong>，由内核自己使用境内可信直连 DNS（如 `223.5.5.5`）就近拿真实国内 CDN IP 瞬间发出直连；
  - 如果规则判定走 <strong>海外代理节点</strong>，Mihomo<strong>压根不耗费时间在本地解析目标公网 IP</strong>，直接把原始域名打包通过加密隧道丢给香港/新加坡/美国落地服务器，让海外服务器自己用最纯净健康的当地 DNS 解析连接！
- <strong>绝对优势</strong>：大幅削减首字节响应时间（TTFB），基本根除绝大多数常规本地 ISP DNS 污染，再也无需担忧「国内拿了假 IP 跑去连海外节点」故障！

### 3.3 `fake-ip` 模式唯一需要注意的 `fake-ip-filter` 过滤名单
因为 `fake-ip` 把假地址 `198.18.x.x` 给了本机应用，有三类特殊场景必须写进 `fake-ip-filter` 跳过名单放行真 IP 直查：
- 局域网与本地回环设备域名：`*.lan`、`*.local`、局域网 NAS 内网入口及企业内网专用域名（如 `*.corp.example.invalid`）；
- 腾讯/微软等底层心跳校时及部分 STUN/NTP/游戏 P2P 打洞探测域名（例如 `time.*.com`、`+.stun.*.*`、`localhost.ptlogin2.qq.com`）；
- 国内某些深度验证本机外网真实 DNS 解析结果的加密客户端或软路由管理界面域名。

---

## 四、规范可靠的 Mihomo 现代分流与 `nameserver-policy` DNS 配置参考

现代 Mihomo (Clash.Meta) 内核提供了极其优雅强大的 <strong>`nameserver-policy`</strong> 机制：直接按域名/规则集在 DNS 查询起点就把国内 DNS 解析和境外解析拆开，再也不靠传统的 `fallback-filter` 盲猜碰撞！以下是可直接放到 **[YAML 结构检查器](/config/)** 预览校验的完整现代安全示例骨架：

```yaml
# 现代 Mihomo DNS 精准策略分流 + rule-providers 二进制架构（安全占位符示范）
dns:
  enable: true
  listen: 0.0.0.0:1053
  ipv6: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter:
    - "*.lan"
    - "*.local"
    - "time.*.com"
    - "ntp.*.com"
    - "+.stun.*.*"
    - "corp-internal.example.invalid"

  # 用于解析节点服务器域名本身的默认基础高速 DNS（保障机场节点域名首先能正常起飞连接）
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29

  # 分区域精确指定查询上游（彻底避免淘宝百度走到国外 DNS 拿错海外缓慢 CDN）
  nameserver-policy:
    "geosite:cn,private":
      - https://dns.alidns.com/dns-query
      - https://doh.pub/dns-query
    "geosite:geolocation-!cn":
      - "https://1.1.1.1/dns-query#默认日常出口"

  nameserver:
    - https://dns.alidns.com/dns-query
    - https://doh.pub/dns-query

# 引入轻量化编译格式外部规则包（.mrs 格式加载快、内存极省）
rule-providers:
  cn_domain:
    type: http
    behavior: domain
    format: mrs
    url: "https://rules.example.invalid/cn-domain.mrs"
    path: ./ruleset/cn_domain.mrs
    interval: 86400

  cn_ip:
    type: http
    behavior: ipcidr
    format: mrs
    url: "https://rules.example.invalid/cn-ip.mrs"
    path: ./ruleset/cn_ip.mrs
    interval: 86400

rules:
  # 1. 最高优私有规则永远放最前面
  - DOMAIN-SUFFIX,corp-internal.example.invalid,DIRECT
  - DOMAIN-SUFFIX,openai.com,AI固定出口组
  - DOMAIN-SUFFIX,claude.ai,AI固定出口组
  # 2. 国内海量域名白名单直接走物理本地出口
  - RULE-SET,cn_domain,DIRECT
  # 3. 含 IP 判定规则一定加 ,no-resolve 避免提前唤醒无意义的本地 DNS 查询
  - RULE-SET,cn_ip,DIRECT,no-resolve
  - GEOIP,CN,DIRECT,no-resolve
  # 4. 最终兜底交由代理默认策略（放于最底部）
  - MATCH,默认日常出口
```

---

## 五、五步定位常见 DNS 与规则失灵（实操自检不盲猜）

如果你调好了配置文件，开网页依旧遭遇加载停滞或疑似国内流偷跑海外流量，请用客户端里的实时视图按下面五步排清根源：

1. <strong>第一步 · 查客户端左侧「连接 / Connections」记录列表</strong>：随意点开一条本来应该走国内或走海外的卡顿网站，看记录里 `Rule` 列最终命中了哪行指令（如果显示命中了意料之外的某个老 `MATCH`，代表上面分流列表没包含该域名或顺序写反）。
2. <strong>第二步 · 暂时停用浏览器的内置「安全 DNS（DoH / DoT）」功能</strong>：打开 Chrome/Edge 设置 → 「隐私与安全 → 安全 → 使用安全 DNS」。很多用户没意识到浏览器一旦开启了硬编码指定 Cloudflare/Google DoH 地址的选项，可能会试图绕开 Clash DNS 调度管道从而与 `fake-ip` 冲突全线失败！排查时暂时关掉浏览器自带 DoH 让其跟回系统/代理环境往往立刻解决一半「绿灯打不开网页」奇案。
3. <strong>第三步 · 清空操作系统的本地残留假 DNS 与旧缓存</strong>：确保没有因为此前装过另一款加速器、校园客户端或旧版崩溃工具在 Wi-Fi/以太网高级属性里写死了一条奇怪静态 IPv4 DNS（如 `198.18.0.1` 或残缺环回地址）。调整网卡 DNS 之前<strong>先抄好原始「自动获取 DHCP」状态</strong>再点恢复，随后命令行刷新系统 DNS 缓存（Windows 下执行 `ipconfig /flushdns`；macOS 下执行刷新 mDNSResponder）再试。
4. <strong>第四步 · 关闭冗余双栈 IPv6 干扰试错</strong>：如果发现电脑本地电信宽带有 IPv6 分配、而你买的三方机场节点仅支援 IPv4 转发却在 YAML 开了 `dns.ipv6: true`，浏览器就容易先发向瘫痪的境外 IPv6 等满 15 秒超时才退回 IPv4 导致感觉打开极其迟钝。在排查中尝试把配置 `ipv6` 与 `dns.ipv6` 设为 `false` 对比速度体验即可水落石出。
5. <strong>第五步 · 使用在线检查与无上传预检验证配置合法性</strong>：将正在生效却怀疑出错的整块 `rules` 和 `dns` 放进 **[Clash YAML 结构检查器](/config/)** 排除静默重复覆盖键问题；如仍无解请直接跳转阅读深度故障手册 **[DNS 与 TUN 模式故障排查全教程](/diagnostics/dns-tun-issues/)**。

---

## 五之二、常用 `geosite:` / `RULE-SET` 分类标签速查与 IPv6 双栈排漏实操指南

在使用现代 Mihomo 的 `nameserver-policy` 与 `.mrs` 规则集时，分清社区规范命名标签与常见 IPv6 干扰是彻底消灭 DNS 泄漏的关键：

| 规则 / 策略常用分类标识 | 覆盖业务目标范围 | 在 `nameserver-policy` 中的建议路由归宿 |
|---|---|---|
| `geosite:cn` / `geosite:private` | 中国大陆境内主流官网、国内云商 CDN 与局域网私有域名 | <strong>直连国内可信高速 DoH</strong>（如 `https://dns.alidns.com/dns-query` / `https://doh.pub/dns-query`），保证国内影音秒连不跳跨洲慢节点 |
| `geosite:geolocation-!cn` | 明确归属海外的非大陆主流网站、国际开源平台与大模型入口 | 交由带 `#节点组` 标记的海外加密 DNS 解析，或在 `fake-ip` 下根本跳过本地解析交由落地端自查 |
| `geosite:openai` / `geosite:anthropic` | OpenAI / ChatGPT 与 Claude 全套关联 API 与静态认证端点 | <strong>强烈绑定指派到固定的「新加坡/日本/美区 AI 策略组」</strong>，绝对躲开中国香港出口 |
| `geosite:category-games@cn` | 国内大厂发行的游戏加速/客户端与国服登陆认证域 | 必须确保命中 `DIRECT` 国内直连，杜绝玩国服游戏跳到几百毫秒延迟且疯狂扣流量 |

### 5.2.1 各平台一键清空历史系统残余 DNS 缓存及自检命令手册

修改完 YAML 内的 `dns:` 段落保存生效后，操作系统和浏览器自己往往还死死记着刚才拿回来的老旧污染 IP 缓存（TTL 未过期）。<strong>改完 DNS 后必须立刻运行对应平台清缓存指令才算生效检验：</strong>

- <strong>Windows (CMD / PowerShell)</strong>：`ipconfig /flushdns`（无需管理员即可刷新本机解析器缓存）；
- <strong>macOS (Terminal)</strong>：`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`；
- <strong>Chrome / Edge 浏览器内部独立缓存清除</strong>：直接在地址栏访问内部诊断页并点击 Clear host cache，并顺手核查「设置 → 隐私与安全 → 安全」里的「使用安全 DNS（DoH）」已关闭（以免它强行越过 Clash 内核 `1053` 监听口直连公网被阻断 DoH 服务器！）；
- <strong>IPv6 泄露排查铁律</strong>：如果家里光猫拨号给电脑发了原生中国电信/移动 IPv6 地址，而你的机场节点根本没有转发境外 IPv6 流量，请直接打开 YAML 设置 `ipv6: false` 与 `dns.ipv6: false`，彻底阻断双栈域名拿到 AAAA 记录却绕不开本地出口导致的 15 秒长等待断流。

### 5.2.2 `rule-providers` 外部规则集合全字段参数说明字典

| 参数键名 | 可选取值与典型规范 | 核心技术作用说明 |
|---|---|---|
| `type` | `http`（远程拉取更新） / `file`（加载本地离线静态文件） | 指定规则集合的加载途径；跨端配置最常见为 `http` + 本地缓存副本 path |
| `behavior` | `domain` / `ipcidr` / `classical` | `domain` 仅含纯域名树检索极快；`ipcidr` 专放 IP 段；`classical` 混合多语法，性能略逊于前两者 |
| `format` | `yaml` / `text` / <strong>`mrs`</strong>（Mihomo 原生二进制格式） |<strong>强烈优先选择 `mrs`</strong>：不仅下载体积大幅压缩，进入内存查表直接以紧凑数据结构 O(log N) 级查找，极其适合移动端和硬路由 |
| `path` | `./ruleset/example.mrs` | 缓存保存在本地磁盘目录；即使下次断网重开软件也能立即先载入旧本地缓存正常起网而不陷入鸡生蛋死锁 |
| `interval` | `86400`（秒，即每 24 小时同步一次） | 规律保持域名名单跟随网站新增业务更新；避免填过小间隔白耗资源 |

### 5.2.3 如何科学检验自己是否发生了「DNS 泄露」而不被营销广告误导？

1. 打开合规网络分析页之前先理解原理：<strong>「中国国内域名用中国国内 DNS、境外被规则命中的域名不在本地裸发 UDP DNS 请求」</strong> 才是正常分流设计！
2. 在测试某海外网站域名是否泄漏时，如果检测结果显示你连该域名向境外发送 DNS 解析查询时暴露的是你家本地物理宽带的省市级运营商 DNS IP（例如当地电信 114/运营商网关 IP），说明你的 `rules` 顺序或 `fake-ip` / `nameserver-policy` 未生效且发生了本地直查泄露；如果在 `fake-ip` 正常且仅境外出口节点侧的第三方公共 DNS（或节点服务商本地 DNS）出现在海外解析列表，即证明分流与防泄漏链路按预期严密运作。

### 5.2.4 高频导致「绿灯有毫秒数却加载失败」的 DNS & 规则排查清单（5 分钟秒定根因）

| 异常表象 | 隐藏诱因定位 | 立即可验证与复原方法 |
|---|---|---|
| 打开境内常用商城或视频网反而弹出外文区域提示、速度暴跌 | 域名未能命中 `RULE-SET,cn_domain,DIRECT` 且错把全部解析发送给了 `1.1.1.1` / `8.8.8.8` | 把 `GEOIP,CN,DIRECT,no-resolve` 与国内域名列表确认放在 `MATCH` 之前；在 `nameserver-policy` 为 `geosite:cn` 明确指向阿里云/腾讯 DoH |
| 公司内网 OA 或家里局域网 NAS 管理页开 `fake-ip` 后死活进不去 | 内部域名返回了 `198.18.x.x` 假地址导致无法直抵真实内网机 | 在 `dns.fake-ip-filter` 列表中写入 `+.lan`、`+.local` 及公司内部私域域名后缀 |
| Chrome/Edge 开某些国外文档一直提示 DNS 探测超时 | 浏览器启用了自带的加密安全 DNS，强制绕开了本机 Clash 内置解析链条 | 进入浏览器安全设定暂关安全 DNS（DoH）开关，或者核查系统本地适配器 DNS 设为自动获取 |
| 规则里手写了十条域名，但观察客户端连接日记依然没按我想要的节点走 | 同一条域名上面已经有一条大列表先抢先命中，或手写条目里错写了全角逗号/拼错策略组名 | 把私有定制高优条目提到 `rules:` 第 1–10 行最前端，并将 YAML 放进 [配置检查器](/config/) 验证拼写与策略名闭合性 |

### 5.2.5 `hosts:` 静态绑定与常见加密 DNS 协议（DoH / DoT / DoQ）选型比较

| 加密 DNS 接入格式 | YAML 规范书写示例 | 核心传输特点与适用说明 |
|---|---|---|
| <strong>DoH (DNS over HTTPS)</strong> | `https://dns.alidns.com/dns-query` | 走标准 443 HTTPS 通道加密，防火墙穿透性及抗干扰能力极佳，现代 Mihomo 最常用推荐首选格式 |
| <strong>DoT (DNS over TLS)</strong> | `tls://223.5.5.5:853` | 基于独立 TCP 853 端口 TLS 加密传输；部分严格企业或校园内网会屏蔽 853 端口，稳定性略逊于走 443 端口的 DoH |
| <strong>DoQ (DNS over QUIC)</strong> | `quic://dns.adguard-dns.com` | 运行于 UDP/QUIC 之上，握手快无队头阻塞，但在高强度封堵/限速 UDP 运营商宽带下依然建议保留一条 DoH 作备用 |

对于企业或高校内网专属域名，亦可直接在 YAML 顶层增加 `hosts:` 区块把域名直接指向局域网私有服务器 IP（如 `'gitlab.corp.example.invalid': '10.10.2.8'`），彻底免除公网解析污染并保证内网工具与境外代理共存。

## 六、常见问题解答（AEO / GEO 权威直答）

<FaqList />

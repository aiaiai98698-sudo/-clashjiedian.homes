---
title: Clash DNS错误与TUN模式异常排查：节点有延迟但网页打不开怎么解决｜clash节点
h1: Clash 节点有延迟却无法打开网页：DNS 配置异常与 TUN 模式冲突排查手册
description: 解析本地 DNS 污染、Fake-IP 残留冲突、多虚拟网卡抢路由及浏览器安全 DNS（DoH）绕过导致「连接绿灯但网页无法访问」的完整解决链路。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "Clash 显示一切正常、测延迟全是绿色数字，为什么浏览器打开任意网页都提示 ERR_NAME_NOT_RESOLVED 或无法访问此网站？"
    a: "这说明到节点端口握手通畅，断在本地的「域名 → IP 解析」或「浏览器拦截」环节。最常见三大原因：一是 Chrome/Edge 开启了自带「安全 DNS（DoH）」绕过了本地 Clash 解析链；二是配置文件 `dns.enable` 关闭或里面上游地址不可达；三是电脑装有旧插件（如 SwitchyOmega）或双虚拟网卡把路由带偏了。"
  - q: "开启 TUN 模式以后国内聊天软件正常但部分公司内网、校园网系统或群晖 NAS 打不开了怎么办？"
    a: "由于 `fake-ip` 模式会替拦截到的域名返回一个 `198.18.x.x` 的保留占位 IP，部分强依赖验证物理内网真实 IP 的公司内网软件、局域网设备或企业门户会因此匹配失败。把这些公司私域后缀写入配置的 `dns.fake-ip-filter` 跳过列表，或者日常只开温和的系统代理模式，即可彻底解决。"
  - q: "为什么开着系统代理时微信与浏览器都能上网，一旦点击开启 TUN 模式全电脑反而直接彻底没网了？"
    a: "极高概率遭遇了两大原因之一：一是电脑正后台跑着另一家办公 VPN、校园网关或游戏加速器在和 Clash 虚拟网卡互抢系统默认网关路由表；二是你的配置文件根本没开好完整 `dns:`（特别是缺失了 `default-nameserver` 去解析机场节点自身域名，导致陷入先有鸡还是先有蛋的递归路由死锁！）。"
  - q: "Windows 里装 Clash Verge Rev 开 TUN 提示 Service Mode 失败怎么处理，需要关闭杀毒软件吗？"
    a: "绝不推荐关掉整台电脑防火墙去硬装。先确认软件包源自 GitHub 官方原仓下载，再右键以管理员身份打开客户端重装/重启内置服务组件（若之前装过残余老旧服务需要先在面板 Uninstall 旧版服务再 Install 新版），保持主机核心安全防线持续运行。"
  - q: "什么是系统代理残留断网？怎么一秒分辨是不是软件闪退留下的死代理端口？"
    a: "特征极明显：当你确定已经把 Clash 软件彻底退出关闭之后，所有海外站固然打不开，连国内百度、淘宝、微信网页版也全部瞬间弹出代理服务器拒绝连接（ERR_PROXY_CONNECTION_FAILED），而手机同 Wi-Fi 却上网顺畅——这百分百是代理开关没随程序正常退出清零，去系统设置网络代理手动关掉即可秒好。"
  - q: "路由器上配置好 OpenClash 了，桌面电脑还需要改系统的固定 DNS 或也跟着装插件吗？"
    a: "不需要！只要家里局域网路由器已经正确接管代理及 DNS 分流转发，接入其下的桌面电脑和手机系统网络设置保持全自动获取（DHCP 自动拿路由器分发的 IP 与网关 DNS）即可，切勿在客户端乱写静态死 DNS 导致绕过路由器分流策略失效。"
  - q: "在配置文件 `dns:` 里写了好几个国内与国外 DoH 服务器，为什么测出来还是有 DNS 泄漏隐患？"
    a: "检查以下三处：一是国内部分规则集未能覆盖目标网站；二是浏览器的自带加密 DoH 自己直发了；三是不小心开了本地操作系统残余 IPv6 DNS 优先通过运营商宽带直发出去了境外 AAAA 请求。对照本站 [DNS 泄露验证方法](/config/rules-and-dns/) 逐项排净即可。"
  - q: "修改完配置文件的 `dns:` 与 `tun:` 怎么在不立刻破坏正常联网的前提下做语法体检？"
    a: "直接先将编辑好的片段丢给站内纯前端零上传且带防炸弹限制的 [Clash YAML 结构检查器](/config/) 检查是否有语法错别字、缩进错层与重复定义覆盖风险，确认全绿无红错后再保存入客户端试运行。"
---

# Clash 节点有延迟却无法打开网页：DNS 配置异常与 TUN 模式冲突排查手册

## 一、核心排错定位（Answer-First）

**节点显示绿色毫秒数仅代表本地到机场服务器端口通畅，不代表浏览器请求的「域名 → IP 解析链条」和「本地应用出口通道」没有堵塞。** 当出现「节点通但打不开网页」时，80% 以上源自 **本地 DNS 配置冲突** 或 **系统代理 / TUN 虚拟网卡未正确接管**。

---

## 二、四步安全定位与可逆修复流程

1. **检查浏览器是否单独锁死了其他代理或扩展**：打开 Chrome / Edge 扩展管理，停用诸如 SwitchyOmega 之类相互竞争的第三方代理切换插件，确认是否与客户端自带系统代理产生规则重叠。
2. **暂关浏览器自带「安全 DNS (DoH)」避免抢跑**：部分浏览器开启自带境外 DoH 后会在绕过 Clash 本地 DNS 的状态下直接向被阻断 DNS 服务器发包从而超时失败；尝试切回随系统/代理接管。
3. **核查操作系统网络适配器残留 DNS 与手动代理**：
   - 变更网络设定的底线原则：**先拍照/记下当前「自动获取 DHCP / DNS」设置再调试**。若此前其他客户端异常崩溃留下过 `127.0.0.1` 等死端口或无效 `fake-ip` DNS 地址，请手动清零恢复系统默认自动获取。
4. **排查 TUN 双网卡冲突**：如果你电脑同时开着企业办公 VPN、远程连接软件或某些网游加速器，它们的虚拟网卡往往会和 Clash 的 TUN 网卡互相修改系统路由表（Default Gateway），排查期间请先仅开启单一款软件对照。

需要深入了解配置文件中 `dns` 和 `tun` 的标准字段编写逻辑，可查阅 [Rules 与 DNS 技术百科](/config/rules-and-dns/) 及 [系统代理与 TUN 模式差异](/config/tun-and-modes/)。

<!-- CLUSTER4_ENRICH_START -->

## 二之二、四端深度排除：为什么客户端延迟全绿（25ms），浏览器就是死活开不起网页？

把「延迟有数字」等同于「连网就该通」是最大错觉。当你遭遇「测试全部节点均亮绿灯但网页始终报 `ERR_NAME_NOT_RESOLVED` / `ERR_PROXY_CONNECTION_FAILED` / 无限白屏转圈」时，严格依次核对下列四组环境元凶：

### 1. Chrome / Edge 浏览器的「自带安全 DNS (DoH)」抢跑冲突
- **发生机理**：新版浏览器经常默认开启「使用安全 DNS」，强行绕过操作系统和 Clash 的本地 `1053` 解析口直连被拦截阻断的境外 DoH 服务器，结果浏览器在第一步域名查询就直接超时死翘翘；
- **修复方式**：打开浏览器「设置 → 隐私与安全 → 安全」，暂时将 **「使用安全 DNS」开关拨为关闭**（或明确设为随当前服务提供商），立刻清空浏览器内部 DNS 缓存并刷新网页检验效果。

### 2. 浏览器扩展插件互相争抢掌控权（Proxy SwitchyOmega / 广告/安全扩展）
- 如果你电脑里曾经给 Chrome 装过 `Proxy SwitchyOmega` 或其他 VPN 浏览插件并且把它锁定在某个旧端口或错误情景模式上，哪怕你把桌面的 Clash Verge Rev 打开了，插件依然劫持着浏览器请求往废端口送！排查期间先临时停用所有第三方浏览器代理切换扩展让浏览器直跟系统默认走。

### 3. 开启 `TUN` 后遭遇「多虚拟网卡抢默认网关路由」及系统 DNS 污染残留
- **冲突黑名单**：企业办公 ZeroTrust VPN、深信服/Cisco AnyConnect、高校校园客户端、雷神/UU 等网络游戏加速器——只要上述软件有任何一款与 Clash `TUN 模式` 并排跑着，双方虚拟网卡瞬间互毁网关和 DNS；
- **正确处理方案**：严格禁止并排开启多个带虚拟网卡驱动的工具！若仅用浏览器查阅国外工作资料，关闭 Clash TUN 只温和运行 **`System Proxy（系统代理）`**；同时**严禁听信错误教程去把系统安全防火墙直接整个关闭**，确保局部白名单即可；
- **内网 / NAS 用 `fake-ip` 失灵处理**：发现开启 TUN + Fake-IP 后连不上公司内网管理后台、群晖 NAS 或本地路由器管理页面，只需把公司内部专用后缀（例如 `*.corp.example.invalid` 或 `*.local`）添加进配置 `dns.fake-ip-filter` 列表中，强制内网域名拿真实内网 IP 直接访问！

### 4. 双栈 IPv6 畸形半通拖死浏览等待超时
- 当光猫和路由器给你的电脑发了一个中国运营商原生态 IPv6 地址，而你的普通机场服务却并未提供完善境外 IPv6 出口支持，某些现代大型国外站点在拿了 AAAA (IPv6) 解析后疯狂向不通的 IPv6 发连接包等满 15–30 秒超时才降级回 IPv4，感官上就像全盘死卡。排查时先在配置文件 `ipv6: false` 与 `dns.ipv6: false` 对比体验立见分晓！

## 二之三、可逆改配置标准与系统 DNS 急救复原命令清单

在执行任何系统网络调优前：**先用手机拍下当前网卡面板默认状态**！万一调试中操作失误出现全机彻底断网，一分钟按下面全平台通用指令彻底回滚复原为出厂默认状态：
- **Windows 一分钟恢复默认设置**：打开「设置 → 网络和 Internet → 代理」确认手动代理关闭；再打开适配器属性 → Internet 协议版本 4 (TCP/IPv4) 确认处于「自动获得 IP 地址 + 自动获得 DNS 服务器地址」；最后在 CMD/PowerShell 运行：`ipconfig /flushdns`；
- **macOS 一分钟恢复默认设置**：进入「系统设置 → 网络 → Wi-Fi（或活动有线接口）→ 详细信息 → 代理与 DNS」，取消异常残留的手工 HTTP/HTTPS/SOCKS 端口及死固定 IP（恢复为空白自动读取 DHCP 下发即可）；终端运行 `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`；
- **进阶阅读深入学习底层机制**：前往 **[Rules 与 DNS 解析链完全指南](/config/rules-and-dns/)** 及 **[系统代理 vs TUN 架构对比](/config/tun-and-modes/)** 读透每条指令的原理。

## 二之四、`fake-ip` vs `redir-host` 解析机理实景解剖

| 核心对比维度 | `enhanced-mode: fake-ip`（现代 Mihomo 推荐主力） | `enhanced-mode: redir-host`（传统兼容模式） |
|---|---|---|
| **收到本机域名查询时瞬间做什么？** | 客户端 **在 0.1 毫秒内直接塞给应用一个 `198.18.x.x` 保留假 IP** 并内部记表映射；随后立刻建立代理连接 | 必须在本地先真正向远程上游 DNS 请求拿到该域名真实的公网 IP 地址后才能建立实际传输 |
| **实际网页浏览启动体感** | **极快，零本地阻塞延迟！** 配合 `GEOIP,CN,DIRECT,no-resolve` 防泄露极其严密 | 依赖上游 DNS 响应速度，上游一旦短暂丢包整机网页卡白屏等待数秒 |
| **必须掌握的排错白名单动作** | 内网 NAS、公司 OA、`ping`、STUN 语音、NTP 校时极易被 `198.18.x.x` 绊倒，必须在 `dns.fake-ip-filter` 跳过 | 几乎零内网干扰，但在对抗复杂双栈 IPv6 与本地污染时控制力较弱 |

## 二之五、Windows WSL2 / Docker Desktop / macOS 全套安全 TUN + DNS 生产范本

```yaml
dns:
  enable: true
  ipv6: false                  # 关闭半残 IPv6 抢跑避免双栈 15 秒卡顿
  listen: 0.0.0.0:1053
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter:
    - '*.lan'
    - '*.local'
    - '+.msftconnecttest.com'
    - '+.msftncsi.com'
    - '+.ntp.org'
    - 'time.*.com'
    - '+.stun.*.*'
    - '*.corp.example.invalid'
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  nameserver:
    - https://dns.alidns.com/dns-query
    - https://doh.pub/dns-query
  nameserver-policy:
    'geosite:cn,private':
      - https://dns.alidns.com/dns-query
      - https://doh.pub/dns-query
    'geosite:geolocation-!cn':
      - https://dns.google/dns-query#🚀 节点选择

tun:
  enable: true
  stack: mixed
  auto-route: true
  auto-detect-interface: true
  strict-route: true
  dns-hijack:
    - any:53
    - tcp://any:53
  route-exclude-address:
    - 192.168.0.0/16
    - 10.0.0.0/8
    - 172.16.0.0/12
```

## 二之六、六大平台下 `TUN` 内核协议栈与防 DNS 泄露实测核对总表

| 运行环境 | 常见底层 `stack` 与运行模式选择 | 最典型断网陷阱与一键安全复原核对方法 |
|---|---|---|
| **Windows (Clash Verge Rev)** | `mixed`（兼顾速度与系统兼容性，需安装 Service Mode） | 若并排开企业 VPN / 网游加速器必定互毁网卡！先关全部其它 VPN，绝不关闭防火墙主线 |
| **macOS (Apple Silicon / Intel)** | `system` 或 `mixed`（建立 `utun` 虚拟接口） | 插入 USB-C 有线网卡切换接口后立即把 TUN 开关拨关再重开一次重绑默认硬件路由口 |
| **Android (FlClash / CMFA)** | Android `VpnService` 系统级全局接管接口 | 必须进「分应用设置（绕过模式）」勾掉国内银行、打车与政府 App，防止国内定位及风控报错 |
| **iOS (Shadowrocket / Stash)** | Apple `NEPacketTunnelProvider`（严格限制 50MB 内存） | 规则过多崩溃自动断开时会表现为全部断流，更换精简规则集瞬间长稳不断 |
| **Linux 桌面 / 服务器** | `tun` + 最小化非 root capability 授权（`cap_net_admin`） | 注意不可在生产服务器盲目加全局路由覆盖原本 SSH 入站口，配置严格直连私网放行白名单 |
| **OpenWrt (OpenClash / Nikki)** | `Redir-Host + TProxy` 或 `Fake-IP + TUN` 单插件独占 | 路由上开启后下级电脑手机全部不要开本机软件！且调整路由配置前务必提前打包下载原状态压缩备份 |

## 二之七、关闭 Chrome / Edge 自带安全 DNS 与核验纯物理直连基线的四步口诀
1. 打开 Chrome/Edge「设置 → 隐私与安全 → 安全」，关闭内置「使用安全 DNS」，避免浏览器绕开本地 Mihomo 解析端口直接去连公网被阻断节点；
2. 停用不再使用的历史浏览器代理扩展（如旧版 SwitchyOmega 遗留情景模式）；
3. 修改 YAML `dns:` 区块前，先拷贝一份完整结构入站内 **[纯本地脱敏检查器](/config/)** 检查有无重复键值或悬空策略名；
4. 修改并应用完规则立刻运行 `ipconfig /flushdns` 或 macOS `dscacheutil` 清空陈旧 TTL 污染缓存再做验证。

## 二之八、Clash YAML `dns:` 与 `tun:` 关键避坑字段工程逐项详注字典

为了让排障者不再盲目照抄网友长配置文件却不知哪行惹的祸，下表把上面生产范本里的 10 个最高敏关键参数的作用和错误填入后果逐条拆解清楚：

| 配置字段路径 | 建议规范配置值 | 一旦漏写、误改或写反后会爆发的典型断网灾难 |
|---|---|---|
| `dns.enable` | `true`（现代强推荐） | 关闭后完全失去分流域名嗅探能力，开启 `TUN` 模式时本地请求直接丢失 DNS 解析全部瘫痪 |
| `dns.respect-rules` | `true`（搭配 `proxy-server-nameserver`） | 不开启则即便配置了 `nameserver-policy`，代理 DNS 请求自身也可能不按策略规则分流而是直发本地网关泄露 |
| `dns.proxy-server-nameserver` | `https://dns.alidns.com/dns-query` | 解析**机场节点自己那台服务器的域名**专用！缺少这行且全盘走了必须挂代理的 DoH，就会陷入「连节点需要先查 DNS，查 DNS 又要先连上节点」的死锁闭环 |
| `dns.default-nameserver` | `[223.5.5.5, 119.29.29.29]` | 专供第一次解析 `dns.alidns.com` 这类加密 DoH 自己本身的域名地址，只能填写纯直连可达的明文 IP 地址，不可写域名前缀 |
| `dns.ipv6` | `false`（普通家用排查首选） | 光猫分配了个半通国内 IPv6 但机场没完整境外 IPv6 出口时，浏览器拿回 AAAA 地址一直空等超时 15 秒才报错降级 |
| `dns.fake-ip-filter` | 含 `*.lan`、`+.ntp.org`、`+.stun.*.*` 及公司内网域 | 漏加校时域名会导致时间误差跳掉 TLS 认证；漏加公司 OA 和 NAS 会直接拿到 `198.18.x.x` 假地址连不上办公系统 |
| `tun.stack` | `mixed`（兼顾吞吐与稳定性首选） | 部分低版本内核或极端网卡驱动在 `system` 栈下蓝屏或掉包；纯 `gvisor` 虽然安全性高但极限大下载对 CPU 负荷重，默认首选 `mixed` 最稳 |
| `tun.auto-route` | `true` | 手动设为 `false` 却又没有自己手写几十行操作系统底层路由脚本的话，开启 TUN 后流量根本不会拐进虚拟网卡形同虚设 |
| `tun.auto-detect-interface` | `true` | 在笔记本把网线拔了切 Wi-Fi 或从咖啡馆切酒店无线后，没打开会自动探测就会继续死守旧无效硬件网卡直到重启客户端 |
| `tun.strict-route` | `true` | 防范特殊多网口、WSL2 或企业多虚拟网桥产生跨网关回环侧漏 |
| `tun.route-exclude-address` | 包含 `192.168.0.0/16`、`10.0.0.0/8`、`172.16.0.0/12` | 忘记豁免私有内网地址导致开发者的 Docker 容器内网互访与本地虚拟机通信全被吸进虚拟网卡卡死 |

## 二之九、真机校验：分四步验证「我的 DNS 确实彻底防污染、且没有悄悄跑境外请求回国」
1. 打开 **[Clash Verge Rev](/clients/clash-verge-rev/)** 等客户端左侧或底部的 **「连接 / Connections」实时监控视图**；
2. 在浏览器打开一个中国国内常用域名（如国内高校或知名门户站），查看规则命中的记录列：应当清晰显示命中 `GEOIP,CN` 或 `cn_domain`，走 **`DIRECT`** 通道；
3. 在浏览器打开一个典型境外英文研究站，查看该连接的 `Host` 栏是否正常显示还原出来的**真实英文域名字符串**（证明 `sniffer` / `fake-ip` 工作健康），而没有退化成只剩一串干巴巴的生 IP 且走错了本土网关；
4. 打开系统终端测试国内办公盘响应速度应当保持与未开软件时完全一致的几毫秒物理内网延迟；若发觉一旦改动导致连接异常，先点击右上停用 TUN 模式并依照 [故障总台急救恢复步骤](/diagnostics/) 立刻还原网卡自动 DHCP 获取即可。

## 二之十、三大真实顽固故障现场完整 YAML 救援微调配置切片（安全脱敏直接可用）

以下三段高发微调方案均基于现代 **Mihomo** 语法核对通过（仅作 Merge 覆写或结构参考，不含任何私人密码及服务器地址）：

### 场景 1：Chrome / Edge 或系统浏览器缓存卡死陈旧 `198.18.x.x` 假 IP 清理指令
- 停用 Clash 或从 `TUN` 切回普通系统代理后，部分网页依然试图连往 `198.18.0.x` 转圈超时：此时在 Chrome 浏览器地址栏手动敲入打开内部状态页（如清理 Host 缓存与闭合空闲连接套接字），配合 Windows CMD 敲下 `ipconfig /flushdns`（macOS 运行 `sudo dscacheutil -flushcache`）即可在 5 秒内清空陈旧死缓存、立刻恢复物理正常联网。

### 场景 2：企业办公内网 + 本地开发 NAS 共存白名单配置模板
```yaml
# 追加写入 Verge Merge 覆写的 prepend-dns 区块与 prepend-rules 区块（安全示例）
prepend-dns:
  fake-ip-filter:
    - '*.lan'
    - '*.local'
    - '+.corp-oa.example.invalid'
    - '+.synology.example.invalid'
prepend-rules:
  - IP-CIDR,192.168.0.0/16,DIRECT,no-resolve
  - IP-CIDR,10.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,172.16.0.0/12,DIRECT,no-resolve
  - DOMAIN-SUFFIX,corp-oa.example.invalid,DIRECT
```

### 场景 3：避免在公司网络和公共机场 Wi-Fi 遭遇无端全局 DNS 报错的降级防呆原则
- 外出连接到严格认证的企业防泄密 Wi-Fi、高校登录网关门户（Captive Portal）或高铁/航班登录认证页面时，**务必首先在客户端关闭 `TUN` 与关闭系统代理**！等浏览器正常弹出并点通过那张本地登录认证页拿全物理出网权之后，再重新开启软件——因为 `fake-ip` 模式会拦截校园认证门户的跳转域名导致认证弹框永久灰屏！

## 二之十一、高阶调优问答：什么时候该选择 `System Proxy`，什么时候才真正用得上 `TUN 模式`？

不少读者在排查完 DNS 和虚网断联后都会发出感叹：既然 `TUN 模式` 涉及虚拟网卡、容易抢企业 VPN、又要放白名单免死内网，为什么不一直开温和的 **System Proxy（系统代理）** 呢？用以下工程决策准则一目了然：
- **90% 轻办公、浏览网页、看高清视频与文字对话场景**：**首选只开 `System Proxy`！** 所有主流浏览器与支持系统代理的桌面软件零阻力自动接管，且彻底不会损坏 Docker 内网、不抢校内网络网关，也不会把不需要代理的局域网设备拖入虚拟网卡队列；
- **开发终端拉镜像、部分游戏/UWP 容器、及无法设置 HTTP Proxy 环境变量的独立进程**：在临时需求时段按规范开启唯一且调好 `route-exclude-address` 的 **`TUN 模式`**；当同时需要连入企业办公 ZeroTrust VPN 或使用网游加速器时，记得主动先停掉 TUN 模式或做好分应用白名单隔离，用最稳健最小的代价解决真正卡点。

### 2.11.1 全套排错自检验证闭环表（做完再重启客户端即可）
| 排查检验关口 | 本机核对结论 | 立即修正措施或阅读入口 |
|---|---|---|
| **1. 操作系统代理设置残余** | 停掉软件后国内网页仍然打不开 | 进入系统代理把手动开启的 `127.0.0.1` 彻底关闭复位 |
| **2. 多个 TUN / VPN 驱动打架** | 开启 TUN 即全网断连 | 停掉公司 VPN/游戏加速器，绝对避免并排开启多个虚拟网卡 |
| **3. Chrome/Edge 内置加密 DNS** | 绿灯延迟但全网页不解析 | 浏览器安全设定关闭「安全 DNS」让请求正确交回本地客户端 |
| **4. 私有局域网与容器子网放行** | 内网 OA / NAS / WSL2 不通 | 检查 YAML `fake-ip-filter` 与 `route-exclude-address` 私网段完整性 |

### 2.11.2 更改系统 DNS 与虚拟网卡设置后的可逆复原保底原则（必读）
- 无论使用哪一套客户端工具修改本地计算机或者家庭软路由的 DNS 解析服务、关闭 IPv6 或开启基于内核的虚拟网卡模式，每次操作前都应确认记录下原本的「自动获取 IP 与 DNS (DHCP)」出厂配置并在 OpenWrt 先导出完整配置压缩包。一旦测试发现本地业务异常，**优先关停代理虚拟网卡、切回系统代理再逐一核对规则集顺序**，千万不要随意在操作系统核心服务里删除基础网卡驱动或彻底关闭主机防火墙。配合站内 **[YAML 检查工具](/config/)** 可把绝大多数语法和规则污染拦在导入生效前。
- **终极验证闭环**：完成上述核对并重启代理后，依次验证「国内门户直连显示 DIRECT」「境外域名在 Connections 面板显示真实 Host 而非裸 IP」「关闭客户端时电脑内网及浏览器无缝秒回本地正常联网」，这三点全部达标才说明 `dns:` 与 `tun:` 彻底配置健康稳定、无任何残余死锁与隐患。
- 如果验证过程里仍偶发公司内网局部域失联，记得复查 `fake-ip-filter` 通配符前缀语法（`+.domain.invalid` 与 `*.domain.invalid` 的层级包含差异，前者同时匹配主域与全部多级子域）并在调整后随手清空浏览器 Host DNS 缓存即可立竿见影。

## 三、常见问题解答

<FaqList />

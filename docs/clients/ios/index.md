---
title: "iOS Clash与代理客户端全指南：官方入口、内核对比与配置排错｜clash节点"
h1: "iOS / iPadOS 代理客户端全攻略：Shadowrocket、Stash、Quantumult X、Surge 5 与合规购买边界"
description: "完整收录苹果 iOS 与 iPadOS 端 7 款核心应用档案，系统澄清 App Store 跨区购买独立性、Shadowrocket URI 订阅与 Stash 原生 Clash YAML 的区别，并警示共享账号风险。"
schemaType: "CollectionPage"
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "买机场的时候客服发了个共享外区 Apple ID 让我下载 Shadowrocket，能用吗？"
    a: "存在重大风险！即使在紧急情况下有人声称提供共享账号，也绝不能在手机「系统设置顶部 Apple ID（iCloud）」处登录，防止被他人开启查找锁定设备！最稳妥合规方案始终是自己注册正规地区个人 Apple ID 并绑定正规支付购买正版软件，或查看免费合规的官方 sing-box for iOS。"
  - q: "我在光速云档案看到同时写了支持 Clash 和 Shadowrocket，在 iPhone 上选哪个？"
    a: "两套都能使用对应按钮复制导入。新手常见最省事路径是用 Shadowrocket 复制面板「Shadowrocket/通用一键导入」，而若你想直接用电脑端同款 Clash YAML 策略组分流，则在后台复制「Clash 订阅」放进 Stash。"
  - q: "在 iOS 上安装本站推荐索引的开源客户端软件包含免费机场流量吗？"
    a: "不包含任何免费节点或流量配额。开源及商业软件只是安装在本机设备上的网络连接管理器，要实现跨境代理还必须自行配置自有服务器节点或合规兼容的机场订阅链接。"
  - q: "如何核对某家机场提供的订阅支不支持在 iOS 端某款特定软件导入？"
    a: "一方面检查服务商详情页记载的客户端支持策略（部分服务仅开放自研客户端而不给第三方 YAML），另一方面前往全站「客户端兼容性查询矩阵」按内核和协议核对是否匹配当前版本。"
  - q: "在 iOS 环境遇到无法更新订阅或全部节点超时应该怎么起步排查？"
    a: "首要步骤是检查本机日期时间误差（是否相差超 90 秒）、暂时关闭已损坏全局系统代理后再重拉一次订阅链接，并检查本地客户端的底层内核版本是否能识别 VLESS / Hysteria 2 新协议。"
  - q: "下载 iOS 安装包怎么确保没中第三方下载站的伪装病毒或木马？"
    a: "绝不使用百度/搜索引擎广告位的「中文一键版下载器」及个人未知网盘打包；严格通过下方客户端对照表提供的官方 GitHub Release 仓或官方 App Store / 官网原始地址核验并下载。"
  - q: "如何安全修改 iOS 上的网络设置而不怕不小心改断网？"
    a: "修改系统手工 DNS 或系统代理参数前先记录当前默认的自动获取（DHCP）设定；如开启了 TUN 模式且需切换企业内网或游戏软件，排查完即可先通过客户端 UI 菜单关闭 TUN 并核对原有网络接口已清理干净。"
  - q: "为什么同一个订阅链接在这台 iOS 机器上测速 500Mbps，在老设备上却只能跑出 40Mbps？"
    a: "这涉及硬件本地加解密算力、Wi-Fi 无线频段干扰以及驱动差异（如 2.4GHz 频段瓶颈或低性能路由器单核 CPU 在复杂 Clash 规则下满载限制）。测速验证应先关闭代理测一次直连物理上限做比对基线。"
---

# iOS / iPadOS 代理客户端全攻略：Shadowrocket、Stash、Quantumult X、Surge 5 与合规购买边界

## 核心选型综述（Answer-First）

**目前「clash节点」共收录支持 iOS 环境的网络代理与透明路由软件共计 0 款（覆盖 Clash/Mihomo 原生分支以及多核/商店原生分支）。** 在 iOS 设备部署跨境代理前，不仅需要分清软件版权（开源免费软件不附带节点，商店付费软件不含机场套餐），更要结合该系统独特的底层权限与防火墙机制做出精确配置选择。

## iOS 全量 0 款收录客户端对比矩阵

| 客户端详情 | 底层核心内核 | 生态划分 | 研究关键项 | 维护核验态 | 官方原始发布入口 |
|---|---|---|---|---|---|

### 一、苹果 iOS 生态最核心的前置认知（三大硬性区别）

iOS 系统的封闭沙盒体系与安卓/桌面完全不同，新手切勿按安卓免费下载思维套用：
1. **软件付费与机场服务费彻底分离**：除了官方极少数开源客户端（如 **[sing-box for iOS](/clients/sing-box-ios/)**、部分基础版软件如 OneClick 等限期免费条款外），苹果生态最具代表性的几款工具 **[Shadowrocket](/clients/shadowrocket/) **（俗称小火箭）、**[Stash](/clients/stash/)**、**[Quantumult X](/clients/quantumult-x/)** 与 **[Surge 5](/clients/surge-ios/)** 均属于 App Store 正版商业买断/订阅制软件——**购买机场套餐绝不包含苹果应用商店软件授权，机场也无权直接给你安装正版**。
2. **仅使用合规官方 App Store 通道**：由于中国大陆区 App Store 政策原因相关工具已下架多年，用户通常需持有合法合规非国区（如美区/港区）个人 Apple ID 在 App Store 商店自行购入安装。**绝对警惕并严禁使用网上免费分享的「已购账号」在手机「iCloud 设置」登录**：一旦误登他人 Apple ID 到系统 iCloud（而非仅限 App Store 媒体与购买项目），极易面临被恶意远程锁定设备「查找我的 iPhone 变砖」勒索的毁灭性风险！
3. **订阅格式分化：Shadowrocket vs Stash**：
   - **Shadowrocket（小火箭）**：极其经典轻巧，支持极其繁多协议（含 VLESS/Trojan/SS/Hysteria 2 等），但长期以来与机场后台接口交互习惯偏重通用 Base64 节点列表 + 自己独立写的 `.conf` 分流模块；某些机场甚至会为小火箭和 Clash 分别准备两个完全不同的订阅复制按钮。
   - **Stash**：直接原生态针对 **Clash / Mihomo YAML** 规范开发！如果你在电脑端习惯了 Clash Verge Rev 的标准 `proxies` + `proxy-groups` + `rules` 规则写法，Stash 导入体验最为原汁原味（当然它同样属于收费软件且需核实当前版本对最新字段支持进度）。

### 二、7 款 iOS 端工具精简选型决策表

| 客户端名称 | 获取成本性质（请以 App Store 实时页面核对） | 核心语法亲和度 | 最推荐适配对象 |
|---|---|---|---|
| **Shadowrocket** | 一次性买断付费（热门常驻工具） | 通用 URI + 模块规则 | 绝大部分仅需稳定连网、偶尔导入通用节点且追求轻量省电的普通 iOS 用户 |
| **Stash** | 付费授权 | **原生 Clash / Mihomo YAML** | 已有电脑 Clash 全套自调规则与标准 Clash 订阅的多屏重度同步玩家 |
| **sing-box for iOS** | 官方免费 | sing-box JSON | 不想在 iOS 花钱买第三方工具、且所购机场明确下发 sing-box 订阅的技术向用户 |
| **Quantumult X** | 付费买断 | QX 独有配置格式 + 脚本 Rewrite | 热衷深究去广告脚本、网络重写规则调优的苹果进阶玩家 |
| **Surge 5** | 高阶商业收费订阅 | Surge 独有模块化生态 | 需重度抓包分析、Ponte 内网穿透及跨 Mac/iOS 工程联动的高级专业开发者 |
| **Streisand / Potatso / OneClick** | 按官方商店实时状态 | V2Ray / sing-box / 多格式 | 作为备选轻量多协议补充核对查阅 |

### 三、iOS 端三类主流配置文件（URI / Conf / Clash YAML）导入与转换实战边界

很多 iPhone 用户明明买到的是支持 VLESS 和 Hysteria 2 的大机场，导入手机时依然一团糟，往往源于以下三类格式差异与常见误操作：
1. **Shadowrocket（小火箭）的「通用 URI + 外挂去广告模块 Conf」体系**：Shadowrocket 最初并非为解析 Clash YAML 的 `proxy-groups` 语法树而生。若直接把一段几百行包含复杂 Mihomo `sub-rules` 的 YAML 强塞进旧版 Shadowrocket，部分规则会失效。在机场面板看到专门的 **「Shadowrocket 一键导入/订阅链接」** 时，它通常返回的是经过 Base64 编码的标准化节点链接行（`vless://`、`trojan://`、`ss://`、`hysteria2://`），配合 Shadowrocket 自己内置的「场景分流（配置 -> 规则列表）」使用最为稳妥省电。
2. **Stash 的「原生 Clash / Mihomo YAML」无缝继承**：如果你已经在电脑的 [Clash Verge Rev](/clients/clash-verge-rev/) 调好了一整套规则，希望 iPhone/iPad 一键套用一模一样的 Clash 策略组命名、`proxy-providers` 外部列表甚至覆盖规则（Override），那么 Stash 是整个 iOS 生态对 Clash YAML 语义还原度最高的客户端。但购前也请在 App Store 与官方说明页确认当下版本对最新 Hysteria 2 参数的覆盖进度。
3. **Surge 5 与 Quantumult X 的高级脚本与抓包工作流**：这两款客户端在 iOS 上属于带有强大开发工具性质的「网络分析与重写套件」（例如 MITM 解密 HTTPS 本地调试、HTTP Header/Body 脚本修改、Ponte 私有内网映射），机场常规一键导入链接多由内置转换逻辑输出它们专属的 `.conf` 段落。普通刷视频与 AI 用户完全没有必要为了“显得专业”花高额订阅或买断费购买用不到 10% 功能的 Surge 5，应把预算优先留给真正实用的网络连接服务本身。

### 四、iOS 常见订阅协议拉起机制与安全分流范式（URL Scheme 与按需连接）

| 客户端名称 | 面板一键拉起 URL Scheme | iCloud 配置与节点多端同步 | 电池续航与后台内存表现 |
|---|---|---|---|
| **Shadowrocket** | `sub://` 或通用订阅加号导入 | 支持自带备份及导出配置文件 | **极佳**：C/Swift 原生底层极为轻巧，长待机几乎零额外耗电 |
| **Stash** | `clash://install-config?url=` 或 `stash://` | 支持通过 iCloud 同步跨 iPhone/iPad/Mac 配置档案 | **优良**：开启精简规则集后后台内存控制在苹果 NE 沙盒红线内 |
| **sing-box (SFI)** | `sing-box://import-remote-profile?url=` | 支持本地导入/导出及基础 iCloud 档案库 | **极佳**：Go 核心针对 Apple 设备内存做了专门优化与低占用限制 |
| **Quantumult X** | `quantumult-x:///add-resource?remote-resource=` | 支持 iCloud 同步配置文件与外部脚本引用 | **良好**：若挂载太多重型正则 Rewrite 规则会增加微弱唤醒负载 |
| **Surge 5** | `surge:///install-config?url=` | 原生深度支持跨设备 iCloud 自动实时同步 | **优良**：工程级优化扎实，注意开大量 HTTP MITM 解密抓包会显著增加耗电 |

```conf
# iOS 通用策略分流与国内白名单原则示意（以常用 Rule 规则语义为例，占位符演示）
# 1. 绝不全局代理，保障国内银行/微信/高德地图直连零延迟
# 2. 对话式 AI 工具强制锁定新加坡或日本固定手选分组，禁止在 iOS 蜂窝/Wi-Fi 切换期间随机漂移地区

[Rule]
DOMAIN-SUFFIX,openai.com,AI固定节点组
DOMAIN-SUFFIX,claude.ai,AI固定节点组
DOMAIN-SUFFIX,gemini.google.com,AI固定节点组
GEOIP,CN,DIRECT
FINAL,日常海外节点组
```

### 五、iOS「VPN 常驻图标、耗电发热与微信/国内 App 卡顿」排查规范

1. **为什么锁屏解锁后前两秒消息发不出去？**：苹果 iOS 严格的后台 `NEPacketTunnelProvider`（Network Extension）网络扩展内存限制仅有约 15–50MB。如果在 Stash 或 Shadowrocket 订阅里塞入未经精简的几十万条全量明文域名列表，极易触发 iOS Jetsam 机制把代理扩展强行杀掉再重启（造成瞬间断网重启）。因此 iOS 上**优先使用轻量化规则集（精简直连列表 + `GEOIP,CN` 兜底）** 至关重要。
2. **如何防止国区银行、外卖、乘车码被强行代理慢半拍？**：开启客户端的 **「按需连接（Connect On Demand）」** Wi-Fi/蜂窝白名单规则，或者使用可靠的 `GEOIP,CN,DIRECT` 与常见中国大陆域名直连白名单，绝不要用纯全局代理模式挂机一整天。
3. **App Store 跨区充值与双账号切换注意事项**：切换登录外区 Apple ID 下载或更新正版客户端时，**严禁点击系统顶部的 iCloud 退出登录**！正确安全入口永远在：**打开蓝色 App Store 应用 → 点击右上角头像滑到最底部「退出登录」→ 仅在 App Store 内部登录个人合规外区 ID 更新软件 → 更新完立刻切回本人常用 ID**。整个过程完全不触碰系统相册、通讯录、钥匙串和「查找我的设备」安全锁！
4. **购买前避免「App Store 老版本卡死新协议」**：如果你几年前买过某个老款苹果代理软件之后长期没有登录当初买软件的那个外区 ID 进行更新，那么停留在三年前版本的客户端很大概率同样认不出机场新部署的 VLESS-Reality 或 Hysteria 2 节点，表现为导入完后列表缺项或连接失败——遇到此类情况务必先切换回原买断商店账号更新 App 到最近日期发行版本再测！

### 六、iOS 端「机场自研客户端」与第三方开源/商店客户端真实利弊取舍

全品牌数据库中有多家服务商（如光速云、飞猫云、隐形人等）记载提供自研客户端下载或 iOS 企业签名安装方式，同时另一批品牌支持标准第三方客户端导入。iOS 用户在选型前务必看懂苹果生态下两种方案的生命周期与风险：
1. **苹果商店正版客户端（Shadowrocket / Stash / Quantumult X / Surge 5 / sing-box）**：直接由苹果官方 App Store 分发安装，签名永久随你的外区购买账号保存有效，不会突然在某天早晨弹出「未受信任的企业级开发者 / 证书已吊销无法打开」。缺点是需要一次性或按官方定价自己持有非国区账号，且新用户初期需复制对应订阅地址手动拉取一遍。
2. **TestFlight 公测或企业证书自签客户端**：部分机场提供给新手免买 App Store 软件的临时安装包常依赖苹果 TestFlight 有限名额（90 天过期且名额极易抢满）或者企业签名分发（面临苹果大批量吊销证书风险）。一旦发生掉签，整台手机上已经装好的 App 会突然彻底打不开导致瞬间失联，此时只有通过浏览器回到服务商最新官网重新找备用途径。**因此对于长期重度依赖稳定连网的 iPhone / iPad 用户，拥有一款自己掌控在个人外区 Apple ID 下的正式 Store 应用（如 Shadowrocket、Stash 或官方免费 sing-box for iOS），并将订阅导入兼容支持完善的机场（如光速云等明确列出支持第三方订阅的服务），才是真正一劳永逸的终极方案！**
3. **iOS 17 / iOS 18 新增「私有 Wi-Fi 地址」与加密 DNS 冲突提示**：如开启了系统自带 iCloud Private Relay（苹果私有中继）的同时又在手机端运行 Stash/Shadowrocket 的本地 VPN 分流，两者极易在底层 DNS 与代理接管层打架引发转圈卡顿。日常代理期间建议确认苹果原生态加密中继处于关闭或互不干涉配置下，减少无谓排查折腾。
4. **iOS 蜂窝流量与家庭 Wi-Fi 自动跳过策略（SSID / 按需规则实战）**：假设你回到家里路由器本身已经开启了 OpenWrt（OpenClash / Nikki / HomeProxy）全局透明代理，此时 iPhone 在家连上家庭 Wi-Fi 若还同时开着手机上的 Shadowrocket / Stash 就会发生**手机加密一次 + 路由器再加密一次的双重套娃**，不仅多耗电量且可能导致 Fake-IP 虚拟段互冲。在 Shadowrocket「设置 → 按需连接」或 Stash 配置文件中把家庭客厅的 Wi-Fi SSID 名称写入直连/跳过规则（`ssid-suspend` 或 `on-demand` Wi-Fi 例外），手机回家自动挂起本地工具直连软路由、出门切 5G 蜂窝或连外面咖啡店 Wi-Fi 秒级自动无缝接管，才是高端苹果移动端最丝滑的省电与分流实践。
5. **iOS 客户端跨设备共享本地代理给局域网游戏机或智能电视**：部分付费 iOS 客户端（如 Shadowrocket 与 Stash）均内置了 **「代理共享（Enable Proxy Share / Allow LAN）」** 开关，开启后可在同一 Wi-Fi 环境下由 iPhone 作为轻量局域网 HTTP/SOCKS 网关临时为同局域网 Switch 游戏机或测试设备转发流量；记得关闭前务必关闭局域网共享按钮并在公共热点绝对禁用。

## 全量 0 款支持 iOS 客户端逐一实操档案拆解


### iOS 部署后的稳定性自检与版本维护清单

1. **配置与订阅同步防覆盖**：在 iOS 上如修改过自定义分流或 DNS 参数，务必使用客户端提供的配置覆写（Override / Merge）或规则扩展功能，切忌直接编辑机场远程拉取生成的缓存文件以免在 24 小时自动更新后被覆盖清空。
2. **定期核对内置内核安全性**：确保上游软件所载核心内核（Mihomo / sing-box）持续跟随开源社区修复安全漏洞，不再留恋长期停止更新的历史停维分支。
3. **避免重复多层代理损耗**：如同一家庭局域网内已经在主路由或旁路由开启全屋透明代理，则手机与个人电脑端接入同一 Wi-Fi 时建议开启按需直连豁免或临时断开终端本地客户端，防止双重加解密拖慢网页打开速度。
4. **流量消耗定期对账**：开启客户端的实时连接监控页确认常规国内大体积更新、网盘同步与视频网站均明确命中 `DIRECT` 规则，避免将高倍率海外通道浪费在本该本地直连的大文件加载上。

## 全库 34 家收录品牌在 iOS 端的第三方订阅支持核查表

在选中一款适合 iOS 系统的客户端之后，最后决定能否顺利「扫码或粘贴 URL 同步节点」的是上游机场服务商到底开放自研端还是支持标准第三方订阅。下表汇集了全库 34 家品牌（含历史归档提醒）在原始数据库中的客户端支持状态：

| 编号与品牌档案 | 收录状态 | 档案记载协议 | 资料记载客户端与订阅入口说明 | 数据库订阅策略标识 |
|---|---|---|---|---|
| #01 [光速云](/brands/guangsuyun/) | 第一主推 | VLESS | 自研客户端及Clash、Shadowrocket；具体系统及套餐限制需核对 | 资料记载支持第三方订阅 |
| #02 [暮光加速](/brands/twilight/) | 重点商业推荐 | 未明 | 资料列Windows、macOS、iOS、Android、Linux及多设备在线；具体第三方订阅未确认 | 资料记载支持第三方订阅 |
| #03 [飞猫云](/brands/flycat/) | 重点商业推荐 | 未明 | 专属客户端下载登录；第三方订阅政策未明确 | 资料记载支持第三方订阅 |
| #04 [微风网络](/brands/breezenet/) | 重点商业推荐 | VLESS | 原清单未统一明确具体订阅客户端名单 | 未明确记载 |
| #05 [大佬云](/brands/dalaoyun/) | 重点商业推荐 | VLESS | 资料列自研客户端及第三方订阅，具体软件未列 | 资料记载支持第三方订阅 |
| #06 [星岛梦](/brands/xingdaomeng/) | 重点商业推荐 | 未明 | 品牌资料称不限设备，实际同时在线及第三方订阅条件未明 | 资料记载支持第三方订阅 |
| #07 [极连云](/brands/jilianyun/) | 重点商业推荐 | 未明 | 自研客户端与第三方客户端资料，具体软件未明确 | 未明确记载 |
| #08 [速界](/brands/speedworld/) | 重点商业推荐 | VLESS | 资料列自研客户端与第三方订阅，具体软件支持待核对 | 资料记载支持第三方订阅 |
| #09 [隐形人](/brands/invisible/) | 重点商业推荐 | 未明 | 原文明确专属客户端，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #10 [U1S1](/brands/u1s1/) | 重点商业推荐 | 未明 | 品牌称不限设备同时连接；具体客户端及协议未明确 | 未明确记载 |
| #11 [唯兔云](/brands/weitu/) | 重点商业推荐 | Trojan | 品牌称不限设备，具体客户端兼容名单未给出 | 未明确记载 |
| #12 [光年梯](/brands/guangnianti/) | 重点商业推荐 | VLESS | 自研客户端与第三方订阅；具体兼容软件需核对 | 资料记载支持第三方订阅 |
| #13 [快狸](/brands/kuaili/) | 重点商业推荐 | VLESS | 自研客户端；Clash与Shadowrocket仅限一次性订阅，当前无对应一次性价格表 | 仅限一次性套餐开放订阅 |
| #14 [二猫云](/brands/ermaoyun/) | 重点商业推荐 | VLESS | 定制客户端；具体通用订阅范围未明确 | 资料记载支持第三方订阅 |
| #15 [Roxi](/brands/roxi/) | 重点商业推荐 | 未明 | VIP 3台、SVIP 5台、免费1台同时在线；客户端和协议未给出 | 未明确记载 |
| #16 [小明 Cloud](/brands/xiaoming-cloud/) | 其他收录 | VLESS | 资料列Clash、Shadowrocket第三方订阅 | 资料记载支持第三方订阅 |
| #17 [无忧链接](/brands/worryfree/) | 其他收录 | 未明 | 详细正文为专属客户端；旧汇总第三方订阅说法不同 | 资料存在冲突（需下单核实） |
| #18 [Firefly](/brands/firefly/) | 其他收录 | VLESS | 正文注明专属客户端且无订阅；其他宣传称不限客户端，需核对 | 未明确记载 |
| #19 [宇宙云](/brands/yuzoucloud/) | 历史归档 | VLESS | 使用方式未提供 | 未明确记载 |
| #20 [灵猫网络](/brands/civetnet/) | 其他收录 | 未明 | 专属客户端登录，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #21 [一翻云](/brands/yifanyun/) | 其他收录 | VLESS-Reality, Shadowsocks, Hysteria 2 | 具体订阅格式及客户端清单未给出；品牌称不限设备 | 未明确记载 |
| #22 [SOGO云](/brands/sogoyun/) | 其他收录 | VLESS | 自研客户端，资料列四大系统及主流软路由；正文注明不提供订阅 | 专属客户端为主（不开放订阅） |
| #23 [可信云](/brands/kexinyun/) | 其他收录 | VLESS | 资料列第三方客户端支持，软件名单与自研情况未给 | 未明确记载 |
| #24 [闪跃](/brands/flashleap/) | 其他收录 | 未明 | 专属客户端登录，不提供订阅链接 | 专属客户端为主（不开放订阅） |
| #25 [全球云](/brands/globalcloud/) | 其他收录 | Trojan, Shadowsocks | 专属客户端，无订阅链接 | 未明确记载 |
| #26 [闪电鼠](/brands/shandianshu/) | 其他收录 | VLESS | 自研客户端与第三方订阅；具体软件未知 | 资料记载支持第三方订阅 |
| #27 [云界线](/brands/yunjiexian/) | 其他收录 | VLESS | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #28 [榴莲云](/brands/liulianyun/) | 其他收录 | 未明 | 自研客户端及第三方订阅资料，具体软件未给 | 资料记载支持第三方订阅 |
| #29 [神行加速](/brands/shenxing/) | 其他收录 | VLESS | 自研客户端与第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #30 [环球梯](/brands/huanqiuti/) | 其他收录 | VLESS | 自研客户端及第三方订阅，具体软件未知 | 资料记载支持第三方订阅 |
| #31 [梯子云](/brands/tiziyun/) | 其他收录 | VLESS | 全平台自研客户端与通用订阅，具体软件格式仍待核对 | 资料记载支持第三方订阅 |
| #32 [灵动云](/brands/lingdongcloud/) | 历史归档 | VLESS, Trojan | 当前客户端与订阅支持未知 | 未明确记载 |
| #33 [浪网](/brands/wavenet/) | 历史归档 | 未明 | 客户端、设备与订阅未提供 | 未明确记载 |
| #34 [边缘节点](/brands/edgenova/) | 历史归档 | 未明 | 具体客户端、协议、设备条件未给 | 未明确记载 |

## iOS 端标准安全检查、配置预览与防回滚操作范式

在把机场订阅正式投入 iOS 主力设备或软路由长期运行之前，建议按以下工具顺序进行零风险核验（严禁随意卸载或永久关闭本机安全防火墙；调整任何 DNS/代理注册表前先保存好原始默认配置）：

```yaml
# 适用于 iOS 现代 Mihomo 客户端的基础规则分流示范（安全占位域名）
mixed-port: 7890
mode: rule
dns:
  enable: true
  enhanced-mode: fake-ip
  nameserver:
    - 223.5.5.5
  fallback:
    - https://1.1.1.1/dns-query
rules:
  - DOMAIN-SUFFIX,dev.example.invalid,DIRECT
  - GEOIP,CN,DIRECT,no-resolve
  - MATCH,节点选择
```

1. 使用 **[客户端兼容性查询矩阵](/compatibility/)** 对照你拟买服务采用的协议（VLESS / Trojan / Shadowsocks / Hysteria 2）与候选客户端内核是否真正在同一版次下兼容；
2. 使用 **[Clash YAML 本地结构检查器](/config/)** 对任意公开或导出的配置文件完成缩进校验、重复键过滤与敏感字段全自动 `[REDACTED]` 脱敏检查；
3. 若已经出现连接故障，按低风险顺序排查 **[节点全部超时指南](/diagnostics/node-timeout/)**、**[订阅拉取报错](/diagnostics/subscription-error/)** 或 **[DNS 与 TUN 异常](/diagnostics/dns-tun-issues/)**；
4. 若正在甄选提供规范 Clash 第三方订阅的新服务商，前往 **[34 家全品牌机场目录](/brands/)** 或 **[光速云七档套餐旗舰深评](/brands/guangsuyun/)** 逐一比对支持情况与真实费用结构。

## 常见问题解答（AEO / GEO 权威直答）

<FaqList />

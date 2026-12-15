---
title: "OpenWrt Clash与代理客户端全指南：官方入口、内核对比与配置排错｜clash节点"
h1: "OpenWrt 路由器透明代理全指南：OpenClash、Nikki、PassWall2 与 HomeProxy 架构比较"
description: "完整收录 OpenWrt 软路由生态 4 大核心插件（OpenClash、Nikki、PassWall2、HomeProxy）官网入口，详解 firewall4 nftables 内核冲突、DNS 53 劫持原理、CPU 加解密性能瓶颈及防变砖策略。"
schemaType: "CollectionPage"
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "我家里用的是已经停更的 OpenWrt 19.07/21.02（iptables/fw3），能装最新版 Nikki 或 HomeProxy 吗？"
    a: "不能盲目强装。Nikki 与 HomeProxy 深度原生基于新版 OpenWrt 22.03 及以后全面引入的 firewall4（nftables）防火墙框架构建；老版本 fw3 (iptables) 固件缺少内核依赖无法正常加载透明转发规则，老架构通常需搭配对应的旧固件适配版或升级路由底层版本后部署。"
  - q: "路由器上用 OpenClash 开启了透明代理，电脑上面还需要再同时运行 Clash Verge Rev 吗？"
    a: "不需要且强烈不建议默认双开！「双重代理（套娃）」会让网络流量在路由器内部经历两次加密封装解包、两次 DNS 查询混淆、还可能导致 Fake-IP 虚拟段互撞！路由器已开启接管后，电脑上保持关闭本地客户端直接直连路由器网关即可（除非少数情况电脑端故意绕过路由单独调试特定配置）。"
  - q: "在 OpenWrt 上安装本站推荐索引的开源客户端软件包含免费机场流量吗？"
    a: "不包含任何免费节点或流量配额。开源及商业软件只是安装在本机设备上的网络连接管理器，要实现跨境代理还必须自行配置自有服务器节点或合规兼容的机场订阅链接。"
  - q: "如何核对某家机场提供的订阅支不支持在 OpenWrt 端某款特定软件导入？"
    a: "一方面检查服务商详情页记载的客户端支持策略（部分服务仅开放自研客户端而不给第三方 YAML），另一方面前往全站「客户端兼容性查询矩阵」按内核和协议核对是否匹配当前版本。"
  - q: "在 OpenWrt 环境遇到无法更新订阅或全部节点超时应该怎么起步排查？"
    a: "首要步骤是检查本机日期时间误差（是否相差超 90 秒）、暂时关闭已损坏全局系统代理后再重拉一次订阅链接，并检查本地客户端的底层内核版本是否能识别 VLESS / Hysteria 2 新协议。"
  - q: "下载 OpenWrt 安装包怎么确保没中第三方下载站的伪装病毒或木马？"
    a: "绝不使用百度/搜索引擎广告位的「中文一键版下载器」及个人未知网盘打包；严格通过下方客户端对照表提供的官方 GitHub Release 仓或官方 App Store / 官网原始地址核验并下载。"
  - q: "如何安全修改 OpenWrt 上的网络设置而不怕不小心改断网？"
    a: "修改系统手工 DNS 或系统代理参数前先记录当前默认的自动获取（DHCP）设定；如开启了 TUN 模式且需切换企业内网或游戏软件，排查完即可先通过客户端 UI 菜单关闭 TUN 并核对原有网络接口已清理干净。"
  - q: "为什么同一个订阅链接在这台 OpenWrt 机器上测速 500Mbps，在老设备上却只能跑出 40Mbps？"
    a: "这涉及硬件本地加解密算力、Wi-Fi 无线频段干扰以及驱动差异（如 2.4GHz 频段瓶颈或低性能路由器单核 CPU 在复杂 Clash 规则下满载限制）。测速验证应先关闭代理测一次直连物理上限做比对基线。"
---

# OpenWrt 路由器透明代理全指南：OpenClash、Nikki、PassWall2 与 HomeProxy 架构比较

## 核心选型综述（Answer-First）

**目前「clash节点」共收录支持 OpenWrt 环境的网络代理与透明路由软件共计 4 款（覆盖 Clash/Mihomo 原生分支以及多核/商店原生分支）。** 在 OpenWrt 设备部署跨境代理前，不仅需要分清软件版权（开源免费软件不附带节点，商店付费软件不含机场套餐），更要结合该系统独特的底层权限与防火墙机制做出精确配置选择。

## OpenWrt 全量 4 款收录客户端对比矩阵

| 客户端详情 | 底层核心内核 | 生态划分 | 研究关键项 | 维护核验态 | 官方原始发布入口 |
|---|---|---|---|---|---|
| [OpenClash](/clients/openclash/) | `Mihomo (Clash.Meta)` | Clash / Mihomo 生态 | 路由器规则代理与依赖核查 | 活跃档案记录 | <a href="https://github.com/vernesong/OpenClash" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [PassWall2](/clients/passwall2/) | `sing-box` | 独立多核 / 非直接 Clash 分支 | LuCI、多核心及访问控制 | 活跃档案记录 | <a href="https://github.com/Openwrt-Passwall/openwrt-passwall2" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [Nikki](/clients/nikki/) | `Mihomo (Clash.Meta)` | Clash / Mihomo 生态 | Mihomo透明代理与固件前置条件 | 活跃档案记录 | <a href="https://github.com/nikkinikki-org/OpenWrt-nikki" target="_blank" rel="noopener noreferrer">官方主页</a> |
| [HomeProxy](/clients/homeproxy/) | `sing-box` | 独立多核 / 非直接 Clash 分支 | sing-box路由代理、固件与架构 | 活跃档案记录 | <a href="https://github.com/immortalwrt/homeproxy" target="_blank" rel="noopener noreferrer">官方主页</a> |

### 一、OpenWrt 四大代理插件生态选型与底层差异（Answer-First）

把代理挂在路由器上实现家里电视、Switch、Apple TV、电脑免装软件全自动分流固然爽快，但也因为路由器直接卡在全屋网络总闸口，一旦配错全家人会同时断网。OpenWrt 目前四大核心插件各有鲜明架构定位：

| 插件名称 | 底层核心内核 | 规则与订阅体系亲和度 | 核心工程亮点与适用路由器条件 |
|---|---|---|---|
| **[OpenClash](/clients/openclash/)** | 原生全面转向 **Mihomo (Clash.Meta)** | **100% 标准 Clash YAML** | 老牌最成熟图形界面，覆写插件/面板规则集功能极丰富；但由于功能庞大加上内核缓存文件，对路由器可用 Flash 存储（建议剩余 >64MB）与内存（建议 >256MB）有一定要求 |
| **[Nikki](/clients/nikki/)** | **Mihomo (Clash.Meta)** | **100% 标准 Clash YAML** | 新一代专精轻量化 Mihomo 集成插件，深度契合现代 OpenWrt 22.03/23.05/24.10 `firewall4 (nftables)` 原生架构，减少历史兼容包袱，响应干净利落 |
| **[HomeProxy](/clients/homeproxy/)** | **sing-box** | sing-box JSON 与部分多源导入 | ImmortalWrt / 新版本原生架构契合度极高的官方系后起插件，全面利用原生 nftables 转发与现代 sing-box 规则引擎 |
| **[PassWall2](/clients/passwall2/)** | Xray / sing-box / 混合兼容 | 节点清单与独立分流模块 | 在传统单节点池管理、轻量分流路由与不同国内运营商入口兼容调优上有极深厚用户基础 |

### 二、路由器部署防断网四大硬性红线

1. **严禁同时装并启动两套全局透明代理插件**：例如千万不能同时把 OpenClash 和 HomeProxy/PassWall2 都开启运行。两者会同时争夺 Linux Netfilter 流量转发链与 `dnsmasq` 53 端口劫持权，不仅导致全家彻底上不去网，还会造成 CPU 死循环飙满！
2. **认清硬件真实加密性能（AES/ChaCha20 瓶颈）**：许多两三百元以下老式百兆/入门 MIPS 或低端单核/双核 ARM 硬路由 CPU 没有现代指令集或算力极有限，一旦导入上万条复杂规则集叠加高并发 TLS 握手，测速极可能卡在 30–50Mbps（并非机场网速慢，而是路由器自己算不动加密了！）。真要跑满千兆家宽全屋代理，需配备较好算力硬件（如高性能 ARM 或 x86 N100/J4125 软路由）或者切换更轻快的 `.mrs` 二进制规则集。
3. **处理好 DNS 循环劫持与 ISP IPv6 干扰**：当全家部分手机或智能电视通过国内宽带自带的原生态 IPv6 优先请求境外网站时，若路由器透明代理仅拦截接管了 IPv4 流量而漏掉 IPv6，会出现诡异的「部分网站打得开、部分转圈或 DNS 泄露」。必须清晰规划关闭无用 IPv6 或明确将 IPv6 同步纳入内核分流策略。
4. **任何路由器大改前先执行 LuCI 备份（生成配置备份包）**：改坏网络接口至少保证保留网线直连 LAN 口电脑能够进底层后台或恢复出厂设置回滚。

### 三、OpenWrt 路由器部署上线前四项核心硬件与固件自查清单

| 核查项目 | 合格基线指标参考 | 风险预警表现 | 修复建议 |
|---|---|---|---|
| **底层防火墙框架** | OpenWrt `22.03`+ 默认采用 `firewall4 (nftables)`；`21.02` 及以前为 `fw3 (iptables)` | 错装不匹配内核框架的插件版本导致规则链完全不生效、页面报 iptables 找不到指令 | 安装前确认 `cat /etc/openwrt_release` 发行代号，22.03+ 推荐原生支持 nftables 的新版 OpenClash / Nikki / HomeProxy |
| **Flash 剩余空间** | 建议安装透明代理前 Overlay 可用剩余空间 `>= 64MB`（装全套 GeoSite/GeoIP 建议 `>= 128MB`） | 硬路由小闪存（如 16MB/32MB NOR Flash）刷完内核包瞬间只剩几百 KB，导致配置无法保存 | 使用轻量化方案（精简外置规则包、`mrs` 二进制库）或迁移至扩容 USB / x86 软路由设备 |
| **内存与规则加载量** | 建议运行 RAM `>= 256MB`（跑大型分流+多订阅合并推荐 `>= 512MB`） | 128MB 内存硬路由导入上十万条规则后 OOM Killer 频繁强杀内核进程导致半夜全家断网 | 开启规则惰性加载与 `.mrs` 编译规则集，删去不需要的巨型广告过滤列表 |
| **DNS 53 端口链路** | 清晰设定 `dnsmasq` 转发上游至代理核心端口（如 `7874`），或由核心接管 53 端口并配置国内直连回落 | 忘记关闭光猫拨号自带 ISP IPv6 DNS 推送，导致手机优先向运营商查 DNS 触发境外域名污染与代理失效 | 统一检查客户端与路由器的 DHCPv6 / DNS 广播设定，改错前先导出 `backup-*.tar.gz` 配置压缩包 |

### 四、OpenWrt 硬件算力分级与透明代理模式选择（Fake-IP vs Redir-Host）

| 路由器硬件芯片梯队 | 典型 CPU 架构参考 | 全屋透明加密代理实操吞吐上限预期 | 适配调优与规则建议 |
|---|---|---|---|
| **入门百元级硬路由** | MT7621 (MIPS双核) / 老式低频 ARMv7 | 通常在 **30–120Mbps**（视加解密协议与防火墙 offload 而定） | **强烈不建议加载全量明文大规则库或开启 TLS Sniffing 重嗅探**：改用 Shadowsocks 配合轻量化 `.mrs` 二进制分流规则，否则看 4K 视频直接把路由器 CPU 跑满卡顿掉包 |
| **主流中高端 ARM 路由** | Filogic 820 / Filogic 830 / IPQ807x / RK3568 | 通常可达 **300–700Mbps+**（支持硬件 AES 指令优化更佳） | 可流畅托管标准 Mihomo 生态（[OpenClash](/clients/openclash/) 或 [Nikki](/clients/nikki/)）与 [HomeProxy](/clients/homeproxy/)，兼顾家庭多终端同时在线观影与办公 |
| **高性能 x86 软路由 / MiniPC** | Intel N100 / N5105 / J4125 等 | 可轻松逼近 **1000Mbps–2.5Gbps** 物理线路极限 | 完整胜任多机场策略组合并、复杂全局 DNS 并发清洗、局域网多 VLAN 隔离及高并发容器镜像同步 |

**Fake-IP 模式 vs Redir-Host 模式在路由器端的真实利弊权衡**：
- **Fake-IP 模式**：内网电脑或电视发起网页请求时路由器瞬时给出 `198.18.x.x` 虚拟 IP 映射，无须等海外真实 DNS 查询往返，网页点击第一下反应速度明显最快，也极难发生本地运营商侧 DNS 污染；但要求若家庭 NAS（群晖/威联通）、PT 下载工具或部分公司办公 VPN 需要直连真实 IP，须手动将其域名加进 `fake-ip-filter` 跳过列表。
- **Redir-Host 模式**：先查询获得目标真实公网 IP 地址再交由规则和策略组判断，对局域网 NAS、PT 做种及游戏主机 NAT 类型兼容直观直接，但配置 DNS 上游分流不当极易产生泄露延迟偏长；适合懂得精细控制 `dnsmasq` 与 DoH 上游边界的高阶路由玩家。

### 五、OpenWrt 路由器透明代理崩溃/断网应急恢复五步手册

在家庭路由网关上操作透明代理插件升级或切换 `OpenClash` / `Nikki` / `HomeProxy` 时，务必保留这份可逆安全操作标准，绝不在毫无保护的情况下改写生产网络：
1. **改前导出完整 LuCI 配置归档**：进入「系统 → 备份与升级 → 生成备份」下载本地 `.tar.gz` 压缩包；有 SSH 条件的额外用 `cp /etc/config/dhcp /etc/config/dhcp.bak` 备份一份 `dnsmasq` 原始配置。
2. **发现全局上不去网但 SSH 或路由器管理页 `192.168.1.1` 还能进时**：第一时间先停用运行中的代理插件开关，并检查网络接口 → DHCP/DNS 页面下方的「DNS 转发」框是否残存无效端口（如 `127.0.0.1#7874`）；清理该残余端口并重勾回「使用上游光猫/ISP DNS」，全屋瞬间恢复直连上网，接着再从容排查到底哪里报错。
3. **验证机场订阅内含流量倍率保护全屋流量池**：当全家人同时开着 Apple TV、iPad 与电脑通过路由器看 4K 视频时，流量耗费速度可能是单台手机独享时的数倍。若路由器规则没能把国内爱奇艺/腾讯/B站及大体积系统升级流放走直连（`GEOIP,CN,DIRECT`）或者路由器后台误开了某些高倍率专线默认全局，几天就能刷爆整月额度！建议每周检查一次机场控制面板残余额度与 Clash 面板连接流量流向图。
4. **分设备绕行设置（BYPASS LAN IP）**：OpenClash 与 Nikki 等插件均在后台设置提供「绕过指定局域网 IP / MAC 地址的设备」，把家里的电视机顶盒、NAS 服务器 BT 下载机或不需出国且极重内网端口转发的游戏机加入控制面板直连白名单，能把宝贵路由器算力与机场套餐流量留给真正需要代理的生产力终端。

## 全量 4 款支持 OpenWrt 客户端逐一实操档案拆解

### OpenClash（`/clients/openclash/`）

- **底层代理内核**：`Mihomo (Clash.Meta)` · **适用全平台**：OpenWrt
- **核心关注焦点**：路由器规则代理与依赖核查
- **档案技术摘录**：项目说明为OpenWrt的Clash客户端；原资料记录Mihomo/Clash规则代理及透明代理。
- **核对入口**：[查看 OpenClash 完整详情](/clients/openclash/) ｜ <a href="https://github.com/vernesong/OpenClash" target="_blank" rel="noopener noreferrer">访问官方项目/商店入口</a>（最近核对日期：`2026-12-09`）

### PassWall2（`/clients/passwall2/`）

- **底层代理内核**：`sing-box` · **适用全平台**：OpenWrt
- **核心关注焦点**：LuCI、多核心及访问控制
- **档案技术摘录**：项目说明为OpenWrt LuCI代理应用；原资料记录Xray、sing-box及访问控制。
- **核对入口**：[查看 PassWall2 完整详情](/clients/passwall2/) ｜ <a href="https://github.com/Openwrt-Passwall/openwrt-passwall2" target="_blank" rel="noopener noreferrer">访问官方项目/商店入口</a>（最近核对日期：`2026-12-09`）

### Nikki（`/clients/nikki/`）

- **底层代理内核**：`Mihomo (Clash.Meta)` · **适用全平台**：OpenWrt
- **核心关注焦点**：Mihomo透明代理与固件前置条件
- **档案技术摘录**：本次项目README列出OpenWrt不低于24.10、Linux内核不低于5.13及firewall4。
- **核对入口**：[查看 Nikki 完整详情](/clients/nikki/) ｜ <a href="https://github.com/nikkinikki-org/OpenWrt-nikki" target="_blank" rel="noopener noreferrer">访问官方项目/商店入口</a>（最近核对日期：`2026-12-09`）

### HomeProxy（`/clients/homeproxy/`）

- **底层代理内核**：`sing-box` · **适用全平台**：OpenWrt/ImmortalWrt环境（具体固件需核实）
- **核心关注焦点**：sing-box路由代理、固件与架构
- **档案技术摘录**：项目说明定位ImmortalWrt，明确ARM64/AMD64；不能将其描述为适配全部OpenWrt设备。
- **核对入口**：[查看 HomeProxy 完整详情](/clients/homeproxy/) ｜ <a href="https://github.com/immortalwrt/homeproxy" target="_blank" rel="noopener noreferrer">访问官方项目/商店入口</a>（最近核对日期：`2026-12-09`）


### OpenWrt 部署后的稳定性自检与版本维护清单

1. **配置与订阅同步防覆盖**：在 OpenWrt 上如修改过自定义分流或 DNS 参数，务必使用客户端提供的配置覆写（Override / Merge）或规则扩展功能，切忌直接编辑机场远程拉取生成的缓存文件以免在 24 小时自动更新后被覆盖清空。
2. **定期核对内置内核安全性**：确保上游软件所载核心内核（Mihomo / sing-box）持续跟随开源社区修复安全漏洞，不再留恋长期停止更新的历史停维分支。
3. **避免重复多层代理损耗**：如同一家庭局域网内已经在主路由或旁路由开启全屋透明代理，则手机与个人电脑端接入同一 Wi-Fi 时建议开启按需直连豁免或临时断开终端本地客户端，防止双重加解密拖慢网页打开速度。
4. **流量消耗定期对账**：开启客户端的实时连接监控页确认常规国内大体积更新、网盘同步与视频网站均明确命中 `DIRECT` 规则，避免将高倍率海外通道浪费在本该本地直连的大文件加载上。

## 全库 34 家收录品牌在 OpenWrt 端的第三方订阅支持核查表

在选中一款适合 OpenWrt 系统的客户端之后，最后决定能否顺利「扫码或粘贴 URL 同步节点」的是上游机场服务商到底开放自研端还是支持标准第三方订阅。下表汇集了全库 34 家品牌（含历史归档提醒）在原始数据库中的客户端支持状态：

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

## OpenWrt 端标准安全检查、配置预览与防回滚操作范式

在把机场订阅正式投入 OpenWrt 主力设备或软路由长期运行之前，建议按以下工具顺序进行零风险核验（严禁随意卸载或永久关闭本机安全防火墙；调整任何 DNS/代理注册表前先保存好原始默认配置）：

```yaml
# 适用于 OpenWrt 现代 Mihomo 客户端的基础规则分流示范（安全占位域名）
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

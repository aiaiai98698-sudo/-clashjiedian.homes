---
title: Clash节点与订阅故障诊断中心(C-Troubleshoot)：超时、断网与DNS排查｜clash节点
h1: C-Troubleshoot 节点故障与订阅异常交互诊断中心
description: 从问题现象、系统平台、本地时间与代理冲突入手的循序排障工具与知识库：解决 Clash 节点全部超时、订阅导入失败、DNS 异常与 TUN 不通，绝不盲目归因服务商或要求关闭防火墙。
schemaType: WebApplication
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "使用这个交互故障诊断向导真的检测了我的电脑或手机端口吗？"
    a: "绝对没有！本站严格遵循透明隐私承诺，所有诊断步骤页面均为本地交互式知识引导逻辑，不探测、不采集、不读取您本机的任何端口状态、系统进程或个人上网环境信息；一切检测均由您自己在本机安全环境下照步骤核查验证。"
  - q: "遇到全部节点超时（Timeout）时，应该第一时间立刻去重新买个新机场吗？"
    a: "千万不要急着盲目消费换新机场！高达一半以上的全节点超时事故源于本机计算机时间相差超过 90 秒、旧客户端内核老旧不支持现代 VLESS/Hy2 协议、本地电脑残留冲突端口、或者纯粹套餐账期已过还未刷新订阅。按标准六步排错往往五分钟就能恢复，花钱换新却解决不了本机时钟错误问题！"
  - q: "按网络教程排错的时候提示让我直接把 Windows Defender 或所有杀毒软件与防火墙全关掉，安全吗？"
    a: "非常不安全且完全没有必要！永久关闭防火墙会把整个计算机裸露于局域网与外部恶意探测攻击下。在确认客户端软件包百分百来源于 GitHub 官方唯一认证发布仓前提下，最多只需针对具体那一个核心软件路径设置单个例外规则放行即可，防火墙主防线必须保持常开。"
  - q: "每次重启电脑后Clash连不上、过会却无端端恢复，或者退出程序后整个电脑瞬间连百度都打不开怎么办？"
    a: "退出程序后整个电脑打不开国内网页，属于典型的「程序非正常强杀/关机未恢复操作系统系统代理设置」残余问题！此时去 Windows 设置 -> 网络代理（或 macOS 网络高级设置），确认将手动 `127.0.0.1` 代理开关点掉关闭即可秒通；预防方法是日常通过程序托盘正常点「退出」关闭。"
  - q: "怎么用简单的一两步瞬间判别是我的宽带网断了、客户端配置错了，还是机场服务器挂了？"
    a: "执行「二分法隔离验证」：① 关掉软件本地系统代理与 TUN，浏览器正常打开国内大型网址并跑一次 Cloudflare Speed Test 确定家庭物理网络健康且系统时钟与北京时间一致；② 同一台手机在关闭家庭 Wi-Fi 切换到手机 5G 蜂窝流量的情况下连接同一条订阅——若 5G 秒开而家里宽带全挂，故障 100% 锁定在家里光猫路由设置或当地宽带出口限制；若 5G 和宽带下使用最新 Mihomo 端全部挂，则立即登录机场官网确认余量、有效期与最新公告域名。"
  - q: "配置文件里改了规则保存后不仅无效，重启客户端反而说配置错误全部白板，哪里去查？"
    a: "千万别用记事本瞎改完直接往正式核心里硬顶！先把您的配置文件整段或改动段粘贴到本站本地离线不上传、且会自动将密码打码成 `[REDACTED]` 的 [Clash YAML 结构检查器](/config/) 中排查出缩进、重复顶级键与策略组名称冲突修复再导入。"
  - q: "为什么同一账号在朋友家一切正常、在我家只有部分冷门或者 Hysteria 2 节点超时？"
    a: "主要原因有两种：一是因为 Hysteria 2 跑在 UDP 协议上，您所在公司、学校宿舍或某省份特定宽带套餐对境外大流 UDP 做了严格限速切断；二是因为各地区电信/联通/移动访问同一落地入口的跨网路由质量不同。尝试切回同订阅中基于 TCP 443 封装的 VLESS/Trojan 节点组往往能直接缓解。"
  - q: "改了系统 DNS 或者路由参数之后彻底断网，找不到原状恢复怎么办？"
    a: "因此我们把「可逆回滚」列为排错第一红线：在手动输入任何数字前务必拍照留存原本的「自动获取 DHCP/DNS」默认设置。断网应急时，一律先把客户端系统代理开关与 TUN 模式彻底关停，再回到网卡设置点选回「自动获取 IP 与 DNS」，电脑就会重新拿回出厂初始连通基线。"
---

# C-Troubleshoot 节点故障与订阅异常交互诊断中心

## 一、交互式分步排查向导（Answer-First）

选择你目前遇到的问题症状与正在使用的操作系统平台，向导按<strong>低风险 → 可逆回滚 → 高频排查先后顺位</strong>输出检查条目：

<DiagnosticFlow />

---

## 二、常见五大高发故障专题深度指南

| 故障现象 | 首要高频根因 | 进入独立排查手册 |
|---|---|---|
| <strong>所有节点测延迟全是 `Timeout`</strong> | 系统时间相差 2 分钟以上、旧版客户端不支持 VLESS/Hy2、或订阅太久没更新 | [Clash 节点全部超时排查手册](/diagnostics/node-timeout/) |
| <strong>点击更新订阅报 403 / 502 / YAML Syntax Error</strong> | 开着已失效代理抓订阅、复制错格式（拿到 Base64 而非 YAML）或订阅域名换了 | [订阅导入与更新失败排查](/diagnostics/subscription-error/) |
| <strong>节点绿灯有数字但浏览器就是打不开网页</strong> | DNS 污染、Fake-IP 残留设置、未重启网卡冲突 | [DNS 与 TUN 模式异常修复](/diagnostics/dns-tun-issues/) |
| <strong>网速突然比前几天断崖下跌</strong> | 本地 Wi-Fi 退回 2.4GHz、误选高负载单一地区、未配直连分流走光高倍流量 | [节点速度骤降与高延迟检查](/diagnostics/slow-speed/) |
| <strong>担心遇到假冒官网、订阅外泄或退费纠纷</strong> | 区分网络故障与服务异常，掌握核实官方面板与防骗底线 | [风险情报与消费避坑指南](/intel/) |

---

## 三、排查操作安全红线

1. <strong>绝不直接盲目要求永久关闭防火墙或卸载安全软件</strong>：如果怀疑端口或 TUN 冲突，先以单次诊断白名单或检查 `mixed-port` 端口占用核实，改完若无效请立即恢复原安全配置。
2. <strong>变更网络适配器前记录原始配置</strong>：如修改 Windows/macOS 系统手工 DNS 或代理设置，留存原有「自动获取（DHCP）」记录以便秒级回滚。

<!-- CLUSTER4_ENRICH_START -->

## 三之二、六大常见操作系统与软件层故障现象速查大表（先排除低风险自身因素）

「clash节点」在接诊海量故障排查案例时发现，超过 75% 的突发断网、延迟红灯与打不开网页事件，根本不需要用户去花钱买新机场、重装整个系统、甚至违法违规寻找破解插件——按这张由浅到深对照矩阵排查一遍通常就能五分钟自我收工修复：

| 核心故障分类与症状 | 最高频 TOP 3 本地真实诱因 | 零破坏验证工具与对应深入排查专题 |
|---|---|---|
| <strong>所有节点测速全部 `Timeout` 超时</strong> | ① 双系统或长期未校对导致的电脑时钟偏差超过 90 秒；② 仍在运行早已停更原版 Clash（不认 VLESS/Hy2）；③ 套餐到期/流量清零未刷新订阅 |**[Clash 节点全部超时六步排查指南](/diagnostics/node-timeout/)** |
| <strong>输入订阅链接点更新拉取直接报错</strong> | ① 节点已死状态下还开着全局系统代理自己请求自己更新；② 复制了浏览器看乱码 Base64 而非 Clash 专链；③ 官网更换了新防封域名 |**[订阅导入与更新失败完全解析](/diagnostics/subscription-error/)** |
| <strong>节点测出绿色数字，网页却一直打不开</strong> | ① Chrome/Edge 打开了自家「安全 DNS（DoH）」跳过 Clash 解析；② 桌面曾装双 VPN/加速器抢了 TUN 网卡路由；③ `fake-ip` 内网域未入白名单 |**[DNS 与 TUN 模式故障排查手册](/diagnostics/dns-tun-issues/)** |
| <strong>网速比昨天突然断崖下跌、甚至国内网也卡</strong> | ① 误触切换成了 `Global（全局模式）`；② 本地无线路由器跳回了拥挤 2.4GHz 频段；③ 自动策略组切进了超远洋备用节点或单线晚高峰拥堵 |**[速度骤降与延迟飙高排查手册](/diagnostics/slow-speed/)** |
| <strong>只有部分地区或个别软件不走代理</strong> | ① 终端命令行 `git`/`npm`/`curl`/WSL2/Docker 默认忽略 System Proxy；② 游戏或局域网应用未开启 TUN 模式且未配终端环境变量 |**[系统代理 vs TUN 虚拟网卡深度对比](/config/tun-and-modes/)** |
| <strong>订阅文件手动微调完导入即报错初始化崩溃</strong> | ① 混用 `Tab` 制表符缩进、中文全角冒号；② 顶级键重复出现静默覆盖；③ `rules` 里写了拼错的策略组名称引发悬空报错 |**[纯本地 YAML 结构与脱敏检查器](/config/)** |

## 三之三、排查工程四大绝对不可逾越的安全与真实性边界

1. <strong>本站向导绝不冒充「自动扫描了你的本机设备」</strong>：页面上的所有排查交互均为结构化本地专家决策规则展示。本站网页前端没有任何探测您系统注册表、本地端口或个人系统进程的代码，也不会弹出所谓「检测到您电脑 DNS 被劫持高危」的恐吓弹窗来骗取点击推广链接；
2. <strong>严禁引导用户在排错时「彻底关闭或卸载防火墙/杀毒软件」</strong>：保持系统防火墙安全防守是计算机运行底线；如有确定源自官方开源仓库的安全工具被误拦截，只在规则里针对单一软件路径设定必要局部允许条件，<strong>排查完毕后保持防火墙长期处于开启状态</strong>；
3. <strong>任何调整系统网卡或路由器 DNS 之前先留可逆回滚路径</strong>：修改前截屏记清原有的「自动获取 DHCP」，路由操作前导出完整备份归档包；
4. <strong>故障解决优先于「推销换新机场」</strong>：只有当排查完本地时钟、本地裸宽带直连基线（Cloudflare Speed Test）、客户端内核版本与系统代理残留并明确证实服务商面板公告失效或连续多日高峰不可用时，才建议考虑备选或替代方案。

## 三之四、一键核对全库客户端与订阅策略是否对口（排除源头软件不匹配）

下表总结常见主力软件最易出现特有报错的功能模块（点击即可进入各系统独立教程）：
- <strong>Windows 用户</strong>：重点检查<strong>Service Mode 服务模式权限</strong>与<strong>UWP 微软商店本地环回豁免</strong>，详见 [Windows 客户端中心](/clients/windows/)；
- <strong>macOS 用户</strong>：重点检查<strong>外接有线扩展坞切换网卡重设代理</strong>与<strong>终端 shell 环境变量</strong>，详见 [macOS 客户端中心](/clients/macos/)；
- <strong>Android 用户</strong>：重点检查<strong>国内 ROM 后台电池无限制锁保活</strong>与<strong>绕过中国金融银行应用分应用设置</strong>，详见 [Android 客户端中心](/clients/android/)；
- <strong>iOS 用户</strong>：重点检查<strong>App Store 正版最新更新状态</strong>与<strong>精简规则防止 iOS 后台拓展内存溢出重启</strong>，详见 [iOS 客户端中心](/clients/ios/)；
- <strong>OpenWrt 用户</strong>：重点检查<strong>`firewall4 (nftables)` 兼容与 `dnsmasq` 防环回配置</strong>，绝不双开双插件，详见 [OpenWrt 客户端中心](/clients/openwrt/)。

## 三之五、17 类全场景故障症状速查全典（覆盖网络、客户端、系统、配置与账期）

| # | 具体异常症状描述 | 最优先检验动作（10 秒内做完） | 次级深入验证步骤与专属攻略链接 |
|---|---|---|---|
| 01 | <strong>Clash 所有节点测速全部 `Timeout` 超时</strong> | 检查电脑/路由器系统日期与北京时间是否一致（防双系统慢 8 小时） | 检查是不是还在用停维旧 Clash 核 + 检查官网剩余流量，详见 [全节点超时指南](/diagnostics/node-timeout/) |
| 02 | <strong>仅部分地区/少数几个节点显示超时或失败</strong> | 尝试切回同订阅内另一地区节点（如香港切新加坡/日本）或 TCP 443 | 对比当地网络是否阻断了 Hysteria 2 UDP 端口，或该机房处于短暂检修割接，见 [超时排除](/diagnostics/node-timeout/) |
| 03 | <strong>客户端启动闪退、节点有延迟数值但彻底打不开海外网</strong> | 检查客户端左下/顶部模式开关及 Chrome 浏览器「安全 DNS（DoH）」 | 排除公司 VPN / 网游加速器抢占 TUN 网卡、排查本地 `fake-ip` 配置完整度，见 [DNS/TUN 指南](/diagnostics/dns-tun-issues/) |
| 04 | <strong>粘贴订阅导入立即报错 `YAML unmarshal / syntax error`</strong> | 看清自己复制的是 Clash 专链还是 Chrome 打开看到的 Base64 文本 | 不要在浏览器打开手动复制！直接贴原订阅链接交客户端请求，或送进 [YAML 结构检查器](/config/) 查错误行 |
| 05 | <strong>原本好用的订阅忽然一直拉取更新失败 (`reset / timeout`)</strong> | 先<strong>彻底关闭系统代理与 TUN 模式开关（恢复裸物理直连）</strong> 后再按更新 | 核查是否开着已死代理自己请求自己死循环；或者官网域名更换了防屏蔽备用订阅域，见 [订阅报错专题](/diagnostics/subscription-error/) |
| 06 | <strong>拉取提示 `HTTP 401 / 403 / Token invalid` 订阅网址作废</strong> | 登录官网账号后台检查套餐有没有到期、或之前是否点过重置订阅密钥 | 重新复制最新订阅链接覆盖老条目；同时务必删除家里所有闲置平板/路由旧失效卡防止继续空撞报警 |
| 07 | <strong>手动微调完 YAML 保存加载直接崩溃或部分规则无效</strong> | 核对是否有混用 `Tab` 键、中文全角冒号、同名顶级键覆盖前段 | 把片段贴进完全本地脱敏的 [YAML 结构检查器](/config/)，排查拼写错组名与 `MATCH` 误插在顶部 |
| 08 | <strong>桌面软件双开或刚安装完无法启动（提示服务或端口冲突）</strong> | 查看任务管理器有没有滞留旧进程、或者其它软件占用了 `7890/7897` | 在软件设置换一个空闲混合端口，Windows 查 `netstat -ano`，macOS 查 `lsof -i :7897`，无需卸载系统防线 |
| 09 | <strong>绿灯低延迟，访问任何网站全提示 DNS 错误或解析非常慢</strong> | 执行 `ipconfig /flushdns`（Win）或 `dscacheutil`（Mac）清本地残余缓存 | 核实配置文件 `dns.enable: true`、`nameserver-policy` 及关闭 IPv6 残缺抢跑，详见 [DNS 排除手册](/diagnostics/dns-tun-issues/) |
| 10 | <strong>彻底退出客户端后，电脑连百度、淘宝等国内网也全挂报错拒绝代理</strong> | 去操作系统「网络代理设置」把遗留的手动 `127.0.0.1` 代理开关关掉 | 养成从托盘正常「退出软件」习惯防止强制关机/杀进程留下死端口代理状态 |
| 11 | <strong>开启 `TUN 模式` 反而全机立即彻底断网（但系统代理可通）</strong> | 立即先关掉 TUN 恢复联网，查看电脑是不是开着公司 VPN / 校园客户端 / UU 加速器 | 绝不能并排开两块虚拟网卡驱动！只留单一工具，或在日常网页浏览改用轻量化 `System Proxy` |
| 12 | <strong>浏览器出国丝滑流畅，唯有命令行 `git`/`curl`/`npm`/Docker 走不动</strong> | 在终端窗口单独运行 `export HTTPS_PROXY=...` 测一下是否立即秒通 | 命令行/容器默认不读图形系统代理，需显式写终端变量或按规范开启单套 TUN 模式，见 [TUN 与模式详解](/config/tun-and-modes/) |
| 13 | <strong>昨天 25ms 今天延迟飙高到 200ms+ 甚至掉包严峻</strong> | 先关掉代理用 [Cloudflare Speed Test](/resources/network-diagnostics/) 查家里物理 Wi-Fi | 检查是不是从 `5GHz` 跌回 `2.4GHz` 或路由器正有人 P2P 占满有限的上传带宽，详见 [速度排查](/diagnostics/slow-speed/) |
| 14 | <strong>多线程测速几百兆，看高清视频/载大文件却实际只有 500KB/s</strong> | 检查节点单线程吞吐表现与是不是错选成了高延迟伴随微弱丢包的跨洋节点 | 阅读 [延迟与速度关系解析](/benchmark/latency-vs-speed/) 理解 BDP 拥塞收紧原理，换稳定低抖亚洲专线验证 |
| 15 | <strong>昨天还有 100GB 余额今天突然收到告警快用光</strong> | 检查是不是把 Mode 从 `Rule` 错拨成了 `Global` 拖走了国内大视频网盘 | 检查是否正在使用标有 `2x` / `3x` 倍率节点看 4K，利用 [流量倍率计算器](/tools/traffic-multiplier/) 与正则排雷 |
| 16 | <strong>套餐意外到期且尚未续费，导入的节点突然全红消失</strong> | 回机场官方面板一眼核对有效期限与已用百分比进度条 | 若只作为偶发备用不想每月白浪费月费，对照 [一次性与月付方案选型](/pricing/)，不盲从超长年付 |
| 17 | <strong>重装新版客户端或者升内核之后老旧配置直接大面积报错拒绝兼容</strong> | 把配置文件放进 [YAML 结构检查器](/config/) 并选择顶部对应内核查已废弃关键字 | 将停用老写法升级为现行 [Mihomo 内核规范](/network/mihomo/) |

## 三之六、跨平台一键复原「网络原始正常状态」急救安全卡片
1. <strong>Windows 急救复原</strong>：退出客户端确认托盘无残留 → 打开「设置 → 网络与 Internet → 代理」关闭「使用代理服务器」 → 适配器属性确保 IPv4/IPv6 获取恢复「自动获得 IP 与 DNS」 → CMD 运行 `ipconfig /flushdns`。
2. <strong>macOS 急救复原</strong>：菜单栏退出代理客户端 → 「系统设置 → 网络 → 当前界面 → 详细信息 → 代理」关闭所有手动端口勾选、DNS 清空多余固定 IP 留白 → 终端执行 `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`。
3. <strong>OpenWrt 急救复原</strong>：不要重置刷机！先停止插件主开关并保存应用，重启一次 `dnsmasq` 与 `firewall`，确认全家直连上网无碍再查阅插件运行日志。

## 三之七、覆盖六大系统客户端家族的典型内核报错日志解码对照表

| 所属客户端与常见核心 | 日志中出现的真实关键提示词 | 直接指向的底层排障答案 |
|---|---|---|
| <strong>Clash Verge Rev / Party / FlClash (Mihomo)</strong> | `parse config error: yaml: line X` | 第 X 行缩进错位或存在 Tab / 全角符号；放进 [YAML 检查器](/config/) 一目了然 |
| <strong>Clash Verge Rev (Windows TUN)</strong> | `failed to start service mode` | Windows 本地提权服务版本旧或未安装成功，点击 Uninstall Service 再重新 Install 即可（不关防火墙） |
| <strong>Shadowrocket / Stash (iOS)</strong> | `NetworkExtension memory limit exceeded` | iOS 系统强限制拓展进程 50MB 内存，订阅内含十万行庞大明文正则集超载重启，删减大列表改轻量化规则集 |
| <strong>Hiddify / Karing / HomeProxy (sing-box)</strong> | `inbound/tun: configure tun interface: access denied` | Windows 需普通提权启动，Linux/macOS 未获管理员权限无法建立 `tun0`/`utun` 网卡，改回 System Proxy 即可 |
| <strong>OpenClash / PassWall2 (OpenWrt)</strong> | `iptables / nftables conflict` | 路由器同时安装了两个以上同类代理插件互抢核心防火墙表链，必须只留唯一一款插件运行 |

## 三之八、向客服工单或技术社区发帖求助时的「安全脱敏排障四要素报告模板」
发帖提问前务必把个人隐私与关键环境信息整理妥当，切忌只丢一句「连不上咋办」且绝对不能直接把真实密码与带 Token 链接截进图里：
- <strong>1. 操作系统与客户端精确版本</strong>（如：`Windows 11 23H2 + Clash Verge Rev v2.x / Mihomo v1.x`）；
- <strong>2. 脱敏后的片段检查截图</strong>（先经由 [YAML 本地脱敏检查器](/config/) 生成 `[REDACTED]` 副本后贴出错误行）；
- <strong>3. 本地对照排异结论</strong>（是否已验过系统时间对齐、是否换用手机 5G 测过同一订阅、Chrome 直连基线是否畅通）；
- <strong>4. 核心报错日志最后 10 行</strong>（隐藏所有个人 IP 与域名字段，只留连接错误类型如 `EOF` / `i/o timeout` / `x509`）。

## 三之九、零破坏网络排查常用 CLI 只读检查命令行快速参照手册
不熟悉技术命令的用户也可照抄以下纯查看（<strong>绝不修改系统任何注册表或底层配置文件</strong>）的终端检测指令，15 秒确认断网到底发生在电脑本地还是远端服务商侧：

| 排查检验目标 | Windows (PowerShell) 安全只读指令 | macOS / Linux Terminal 安全只读指令 | 看到什么结果说明需要排查本地？ |
|---|---|---|---|
| <strong>核对精确本机系统日期与时区</strong> | `Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'` | `date "+%Y-%m-%d %H:%M:%S %Z"` | 与当前北京时间偏差 <strong>超过 60 秒</strong> 即会引发 TLS/VLESS/SS-2022 全部超时 |
| <strong>核对本地 7890/7897 代理端口是否被双软件抢占</strong> | `Get-NetTCPConnection -LocalPort 7890,7897,10808 -ErrorAction SilentlyContinue` | `lsof -nP -iTCP:7890,7897,10808 -sTCP:LISTEN` | 同时出现两个不同软件 PID 抢同一端口、或根本没有任何进程监听 |
| <strong>绕开浏览器检验某域名系统解析归宿</strong> | `Resolve-DnsName dns.alidns.com` | `dig +short dns.alidns.com` 或 `nslookup` | 如果拿到 `198.18.x.x` Fake-IP 而客户端其实已经退出，说明有缓存/DNS 残留 |
| <strong>检测系统 HTTP/SOCKS 环境残留变量</strong> | `Get-ChildItem Env:*PROXY*` | `env | grep -i proxy` | 停用客户端后终端仍保留 `127.0.0.1:7890`，导致终端拉取全部报错拒连 |

一旦核实完毕任何隐患，务必同步检查是否遵循「故障排除优先、理性评估服务状态、绝不因为一次未校准时钟就去慌张重复购买新套餐」的排查准则。

## 三之十、新手最常踩坑的「五大错误急救习惯」黑名单（排查前先别这么做！）

在动手修正任何连网故障前，先把以下五条几乎只会越帮越忙的错误尝试从脑海中划掉：
1. <strong>忌一遇到 Timeout 就急着彻底重装系统或清空全部浏览器书签资料</strong>：90% 故障仅卡在电脑时钟慢、旧版本核或本地端口冲突，重装系统不仅白白浪费半天时间，重装后双系统时间偏差照样复现超时；
2. <strong>忌在浏览器不关代理的情况下直接运行网络测速然后狂骂宽带或节点</strong>：每次切换状态检验前养成「先剥离后测底噪」直觉，先确保关掉代理裸跑本土宽带流畅正常；
3. <strong>忌直接从某网盘或者未知小论坛下载名为「一键重置 Winsock 与关闭防火墙全通修复工具.bat」的可执行脚本</strong>：来历不明提权批处理文件常夹带禁用系统防御、植入代理劫持或改动系统 hosts 后门；需要清理缓存或恢复 DHCP 请只使用上面列示的 Windows/macOS 原生自带查看与设置面板操作；
4. <strong>忌在客户端日志报错完全还没看清楚之前就把所有配置删除重新买一套新机场</strong>：如遇域名污染、端口冲突或老客户端停更不识 VLESS，就算连续换买三家一样全盘无法导入使用；
5. <strong>忌拿公司办公 VPN、游戏加速器与 Clash TUN 虚拟网卡并排三开</strong>：多套抢同一条系统默认路由的底层驱动同时开启，必定产生随机断流、DNS 互相改写及间歇性蓝屏或全机瘫痪。

### 3.10.1 手机端突发故障自查一分钟口诀（不关杀毒也不盲删软件）
- 安卓手机端：一检查省电电池白名单是否被系统杀了后台常驻服务进程；二检查是否在「分应用代理」把微信、支付宝、美团和国内网银勾选排除；三切换 5G 蜂窝网与家用 Wi-Fi 对照锁定是不是屋里路由异常；
- 苹果 iOS 端：一检查 App Store 是不是登录了当初购买正版软件（Shadowrocket/Stash）的外区 ID 并及时升到最新版（绝对不要去顶部系统 iCloud 退出登录！）；二排查是不是因订阅载入过长正则黑名单爆掉了苹果 `50MB` NetworkExtension 内存限制触发反复断流重启。

### 3.10.2 排查结束后确认「需要替换机场或备线」时的合规转向基准
- 仅当确认排除过本机系统日期、裸直连网速基线、浏览器安全 DNS 干预、软件版本过旧及官网临时改域公告后，确定属于原服务商长期维护停摆或晚高峰持续跌穿底线，才适合前往 **[品牌并排对比台](/compare/)** 与 **[套餐成本筛选中心](/pricing/)** 挑选月付新方案（并同步留好一条不过期备用副订阅）。切忌仅仅因为一次电脑时间差错、忘记切换 Rule 分流或者路由器老旧 CPU 瓶颈就慌张盲换多家服务商，白白重复浪费月度订阅预算，任何时候按步骤先本地排障都远比冲动换购省钱高效。
- <strong>排障核心原则总结</strong>：始终按「1. 裸宽带直连基线与精确系统时间 -> 2. 客户端最新现代内核（Mihomo / sing-box） -> 3. 账号官网有效期与余量 -> 4. `YAML` 语法结构与规则分流模式 -> 5. 多地区和不同传输端口（TCP 443 vs UDP）交叉验证」的科学次序定位病灶，切忌越过前四步直接去折腾注册表或者卸载安全防火墙。

## 四、常见问题解答

<FaqList />

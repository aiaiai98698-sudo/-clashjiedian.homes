---
title: "Clash系统代理(System Proxy)与TUN虚拟网卡模式区别：终端CLI、UDP接管与冲突回滚｜clash节点"
h1: "系统代理（System Proxy）与 TUN 虚拟网卡模式架构区别、CLI 终端适配及双网卡冲突回滚指南"
description: "从网络七层协议栈彻查「系统代理」与「TUN 虚拟网卡」的底层差异：详解为何 curl/git/npm/Docker 与部分桌面程序忽略系统代理，Windows Service Mode/macOS utun/Linux dev-tun 启动原理，以及防止双 VPN 抢路由断网的可逆回滚手册。"
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "已经打开了 Clash 客户端上面的「系统代理」开关且浏览器都能秒开海外站，为什么命令行里的 git clone、npm install 或 curl 依然报错超时？"
    a: "因为「系统代理（System Proxy）」并不是拦截整机流量的虚拟通道，它仅仅是在操作系统设置（例如 Windows 注册表或 macOS Network Preferences）写入了一条「推荐代理地址 127.0.0.1:7897」的通知告示！浏览器会听话主动把请求交过来，而大量命令行 CLI 工具（git/curl/npm/pip）、部分 IDE 插件、Windows UWP 应用以及大多数网游端出于自身设计习惯会直接无视系统代理、直奔本地默认网卡发包。此时要么在终端窗口手动设置 `HTTP_PROXY` 环境变量，要么开启客户端的「TUN 模式」直接从网络层（三层虚拟网卡）强行捕获它们。"
  - q: "既然 TUN 模式接管得这么彻底，那我日常平时干脆 24 小时一直全天候开着 TUN 模式行不行？"
    a: "完全不必要，很多场景反而是负担！第一，只用浏览器与配合良好的常用软件时，普通系统代理（System Proxy）零虚拟网卡额外数据包封装开销、几乎零系统权限入侵、也不会跟公司企业 VPN 或游戏加速器抢系统默认网关路由表；第二，部分特殊内网认证软件和局域网联机工具在全系统开 TUN 时容易受 `fake-ip` 或路由表重排干扰；日常稳妥实践是平时默认开「系统代理」，明确需要让终端软件、容器或非标应用走代理时再按需开启 TUN。"
  - q: "在 Windows 的 Clash Verge Rev 开启 TUN 时弹窗让先安装「服务模式（Service Mode）」，这是不是病毒或者有危险权限？"
    a: "这属于操作系统正常权限安全隔离要求。在 Windows 下向系统硬件层注入虚拟网络适配器（`Wintun` 驱动）并改写底层 IP 路由网关表，必须拥有管理员 / Windows System Service 级核心权限；非提权运行的普通用户界面软件根本没资格创建 TUN 网卡。只要确保软件安装包源自官方正版 GitHub 仓（如 clash-verge-rev），点击安装内置 Service Mode 仅用于免去每次开软件都弹出用户账户控制（UAC）确认窗口的正常管理组件。"
  - q: "打开 TUN 模式并接管全部程序流量之后，国内软件（如百度网盘下载、微信）是不是也会全部绕国外服务器跑？"
    a: "不会（前提是你保持 `mode: rule` 且规则正确）！TUN 只是负责「把那些本来不遵守系统代理的本地程序数据包也先收拢送到 Mihomo 内核大门口」；数据包进门之后，依然严密遵守你配置文件的 `rules` 判定！只要命中 `GEOIP,CN,DIRECT` 或直连白名单，内核照样将其原路从真实物理网卡直连发出，绝对不会白消耗你的海外节点配额。"
  - q: "开启 TUN 模式之后，为什么反而发现电脑里原本能连上的公司办公 VPN（如 Cisco AnyConnect / 企业 ZeroTrust）或者网游加速器忽然全断开了？"
    a: "这就是经典的「双虚拟网卡默认网关冲突（Routing Table Hijacking）」。商业公司 VPN、校园网客户端、UU/雷神网游加速器和 Clash TUN 模式全都需要注册一张虚拟网卡抢占接管操作系统默认路由与 DNS 出口！两者同时运行必然互相覆盖篡改核心路由规则导致全都失效。遇到此类软件共存需求，关闭 Clash TUN 并只切回温和的应用层「系统代理」，或按各自时间段错开单一开启，才是零冲突安全方案。"
  - q: "我不小心开着 Clash 死机或者直接强杀了后台进程，结果重启发现整个电脑国内所有网站也全部打不开了，怎么急救？"
    a: "九成以上属于异常闪退导致的「残余系统代理端口未自动清理」。虽然你在客户端开着的时候它改写了 Windows/macOS 系统设置里的手动代理 `127.0.0.1:7897`，但强杀退出后进程没机会帮你在退出钩子里改回关闭——结果浏览器傻傻拿着请求去敲一个已经关门没人听的 `7897` 端口！解决只需两步：要么重新打开客户端并正常从菜单点击「退出」，要么进入系统设置 -> 网络代理手动把使用代理服务器开关拨到关闭状态即可瞬间满血复活。"
  - q: "开启客户端里面的 TUN 模式需要专门关闭 Windows Defender、杀毒软件或者彻底卸掉系统防火墙吗？"
    a: "绝对禁止为了用代理直接去永久关闭或卸载整个系统防火墙与安全防护！如果极少数严苛杀毒软件误拦阻挡了虚拟网卡核心驱动进程通信，也仅需在确认安装包来自开源官方真实发布仓库前提下、在安全软件防火墙策略放行对应的单个核心二进制进程或局域网端口，保留完整主机安全防守底线。"
  - q: "什么是 TUN 模式配置文件中的 `stack` 参数（system vs gvisor vs mixed）？日常该选哪个？"
    a: "`stack` 决定了内核到底怎么把虚拟网卡抓回来的三层原生 IP 数据包还原重组为应用层 TCP/UDP 数据流。`system` 利用操作系统原生内核 TCP/IP 协议栈或高性能处理路径，CPU 占用极低且极快，兼容大多数情况；`gvisor` 在纯用户态独立模拟协议栈，虽然内存/CPU 开销微升，但在极其特殊防火墙封堵或奇怪操作系统路由环境下具备高稳定性隔离保障；现代 Mihomo 推荐常见默认首选 `mixed`（TCP 走效率最高的 `system`，UDP 走兼容稳定的 `gvisor`）兼顾极速与稳定。"
---

# 系统代理（System Proxy）与 TUN 虚拟网卡模式架构区别、CLI 终端适配及双网卡冲突回滚指南

## 一、底层架构一针见血对比（Answer-First）

**很多初学网络代理的朋友常误以为「TUN 模式比系统代理更高级、打开以后网速会变快、节点延迟会降低」。这是一个非常典型的工程概念混淆——「系统代理」与「TUN 模式」之间压根没有任何传输性能或网速等级区别，两者唯一的差异在于「究竟通过什么操作系统的控制手段把本机软件的数据包引导进 Clash / Mihomo 内核门内」。**

- **系统代理（System Proxy，应用层声明开关）**：本质上只是软件去系统网络控制面板写下一则「请主动把 HTTP/HTTPS 请求送到 `127.0.0.1:7897`」的**礼貌性告示**。所有主流现代浏览器都自觉遵循该告示，因此绝大多数普通网页浏览场景只需打开系统代理即大功告成，零路由干扰、零权限提权烦恼。
- **TUN 模式（Virtual Network Interface Card，网络层虚拟网卡接管）**：本质是在操作系统网络堆栈中注册安装一张真实存在的虚拟网卡并改写默认路由规则，直接从三层 IP 数据包层面**强行将所有无视系统代理的程序（Terminal 终端命令行工具、Docker、Python 脚本、游戏登录器、底层传输进程及原生 UDP 报文）一律拦收送进 Mihomo 分流内核**。

---

## 二、七大核心技术与实战体验维度对比

| 工程或体验维度 | 系统代理模式（System Proxy） | TUN 虚拟网卡模式（Virtual NIC） |
|---|---|---|
| **所处网络层级** | 应用层环境变量 / OS HTTP(S) SOCKS 接口配置 | 网络层三层 IP 路由 / 操作系统底层虚拟网卡驱动 |
| **执行权限要求** | **普通用户权限即可**，双击打开即直接生效 | **高权限依赖**：Windows 需管理员权限安装 Service Mode 服务；macOS/Linux 需提权授权Helper或 `CAP_NET_ADMIN` |
| **应用软件兼容范围** | 仅覆盖尊重系统代理配置的浏览器、部分主流桌面端（如 Telegram/Slack/VS Code 主 UI 部分组件） | **无视程序配合度，接近全系统软件覆盖**（连 `ping`、原生 `git`、`curl`、`ssh`、部分桌面联机游戏和 UWP 全抓入引擎） |
| **UDP 协议处理能力** | 极有限：绝大多数程序走 HTTP 系统代理时压根不能借道发送标准原生 UDP 报文 | **原生全面接管 TCP + UDP + ICMP 流量**（对于 QUIC、Hysteria 2 与语音/部分多协议应用极关键） |
| **额外系统负载开销** | **极低**：纯应用级 Socket 连接本地转发，无任何虚拟组包开销 | 中低：涉及虚拟接口数据包拆封重组（配合 `mixed` / `system` 栈已高度优化，仅在极老低算力设备上可感知微升） |
| **常见冲突隐患** | 软件强杀或崩溃易导致系统代理开关残留未归零，引发浏览器假断网 | 极易与其他开着虚拟网卡的企业办公 VPN、校园网拨号器及 UU/雷神等游戏加速器相互抢占路由表引起全局断网 |
| **配置修改可逆性** | 一键即可瞬间取消浏览器挂钩 | 关掉开关即注销虚拟路由（需确认不伴随手动硬改物理网卡 DNS 未复原） |

---

## 三、开发场景实战：为什么命令行与 IDE 插件总不走代理？怎么选最优解？

对于软件开发者、科研人员和频繁调用 AI 编程助手（如 Cursor / Claude Code CLI / GitHub Copilot / Homebrew / Docker / Python pip / npm / cargo）的进阶用户来说，「浏览器打开谷歌飞快，转头在终端敲 `git clone` 却卡死报错 `Failed to connect to github.com port 443`」是最令人头疼的第一日常痛点。

在完全不盲目安装来源不明第三方加速工具的前提下，工程界有**两条标准合规且高度可控的解决方法**：

### 解法 A：局部可控环境变量法（不开 TUN，零污染物理网卡）
如果你只希望特定的开发终端窗口走代理，绝不想影响本机上同时跑着的公司内网数据库客户端或企业内部测试服务，最克制的做法是留在「系统代理模式」配合查看软件设置里的 `mixed-port`（假定以安全演示端口 `7897` 为例），只在 `~/.zshrc` / `~/.bashrc` 或 Windows PowerShell Profile 设置快捷切换函数：

```bash
# macOS / Linux Bash & Zsh 终端快捷环境开关（根据真实客户端混合端口调整）
function proxy_on() {
  export HTTP_PROXY="http://127.0.0.1:7897"
  export HTTPS_PROXY="http://127.0.0.1:7897"
  export ALL_PROXY="socks5://127.0.0.1:7897"
  echo "CLI Proxy ON (127.0.0.1:7897)"
}

function proxy_off() {
  unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
  echo "CLI Proxy OFF"
}
```
> 注意事项：很多工具如 `git` 和 `curl` 完美读取上述小写或大写环境变量，但注意在 Ubuntu 等系统使用 `sudo apt` 时要带 `-E`（保留用户变量）或显式指定代理参数；另外 Docker 后台服务进程（`dockerd`）属于系统守护进程，不读当前桌面 shell 变量，需要配在 systemd override 文件内或改用解法 B。

### 解法 B：启用规范配置的 TUN 虚拟网卡 + `fake-ip-filter` 跳过内网
当你的开发环境涉及容器、多语言底层编译工具（Rust/Go/Maven/Gradle）、非标 IDE 子进程甚至模拟器测试（且这些工具各用各的代理配置语法极难全部手动配一遍），直接点开现代客户端（如 **[Clash Verge Rev](/clients/clash-verge-rev/)** 或 **[Clash Party](/clients/clash-party/)**）的安全 **TUN 模式** 是最干脆利落的选择：
```yaml
# 标准现代 Mihomo TUN 模块安全示范骨架（请通过 YAML 检查器预核结构）
tun:
  enable: true
  stack: mixed                # TCP 走 system 高效栈 + UDP 走 gvisor 高容错栈
  auto-route: true            # 自动接管系统路由表
  auto-detect-interface: true # 自动绑定活跃出站物理网卡，避开跨系统硬编码网卡名报错
  strict-route: true          # 严密隔离防止本地 DNS / 路由漏泄
  dns-hijack:
    - any:53                  # 劫持接管强制走常规 53 端口的非标域名查询
```
> 关键配合点：切记在对应的 `dns.fake-ip-filter` 及最顶部 `rules:` 里把公司的私有域名（如 `corp.example.invalid`）与内网网段（`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`）设好直连与跳过，避免开启 TUN 后反而连不上公司内网 Jira / GitLab！详情请结合 **[AI 编程与远程办公网络实战条件](/ai/coding-network/)** 阅读。

---

## 四、三大操作系统开启 TUN 模式差异与安全权限实务

1. **Windows 10 / 11（Service Mode + UWP 回环豁免）**
   - 直接打开「System Proxy」时 Microsoft Store、Xbox 应用与微软边缘系统应用常依然无法联网，这是 Windows 安全沙盒禁止软件主动连通本机 `127.0.0.1` 的隔离设计；可通过软件内置「UWP Loopback 免除工具」一键勾放，或改开 TUN 模式跳过沙盒环回拦截；
   - 开启 TUN 前应通过界面合法提示启用基于开源核心签名的后台 **服务模式（Service Mode）**，千万不要从网盘找第三方来历不明脚本强关系统核心 UAC 或防火墙来试图硬跑网卡驱动！
2. **macOS（Intel & Apple Silicon `utun` 虚拟接口）**
   - 当切换无线 Wi-Fi 到有线网线扩展坞时，System Proxy 因为是按物理硬件服务单独记录配置的，可能需要关再开一遍开关唤醒新接口；而 TUN（`utun`）从总路由维度介入接管，配合 `auto-detect-interface: true` 跨网卡切换更为顺畅；首次激活根据系统版本要求可能触发系统设置「后台扩展/管理员密码授权」认证。
3. **Linux（`CAP_NET_ADMIN` 与无桌面终端环境）**
   - 对于没有标准 GNOME/KDE 系统代理守护进程的轻量级桌面（例如 Wayland 下的 Hyprland 或纯终端服务节点），System Proxy 几乎等于摆设；正确选择是用环境变量配合 `v2rayA` / 授权允许 `mihomo` 获取 `/dev/net/tun` 能力开启 TUN，同时避开服务器原有 Docker `docker0` 网桥网段。

---

## 五、防故障底线：修改网络参数及处理冲突前的「可逆回滚三部曲」

在排查或开启任何网络接管功能时，必须将「哪怕改错也要能在 30 秒内无损退回原状」当作最高工程原则：

1. **改任何系统网卡静态设置或路由前先留存初始快照**
   - 记住你本地宽带原本的状态是「自动获取 IP 地址（DHCP）」与「自动获取 DNS 服务器地址」；
   - 在路由器 OpenWrt（OpenClash / Nikki / HomeProxy）操作前务必导出 `LuCI backup-*.tar.gz`；
   - 在修改 `~/.zshrc` 前做好原文件备份（`cp ~/.zshrc ~/.zshrc.bak`）。
2. **严禁要求或直接全盘卸载/停用系统自带防火墙与安全软件**
   - 安全软件是抵御主机被外部攻击与勒索的关键城墙。如确认某安全组件精准误拦截了正版开源客户端的特定虚拟驱动（前提必须已核实软件出自唯一官方 GitHub 仓），仅在白名单规则里针对那单一进程核实放行即可，不可直接拿「关掉 Windows Defender」充当排障懒人包！
3. **双虚拟网卡冲突或强制杀进程断网的一分钟自救**：
   - *症状 A（强制退出后全屋/全电脑直连也断网）*：立即核查浏览器与系统「代理设置」是否还挂着空壳 `127.0.0.1:7897` 手动代理，勾选取消并点击保存立即秒通；
   - *症状 B（打开 Clash TUN 后公司内网 VPN 或加速软件一起歇菜）*：关闭 Clash TUN 模式并重启一下物理网卡或重新连接公司 VPN（把系统默认网关归还给单一虚拟网卡控制者）；若想一边上国内公司内网一边日常检索，使用温和的「System Proxy（配合浏览器独立规则切换）」最能实现互不侵犯协同共存。

---

## 六、相关深入指南联动排查

- **仍然遇到绿灯有延迟却无论开哪个开关浏览器全报错 DNS/连接错误**：请按照步骤点击进入 **[DNS 与 TUN 模式故障专项排查指南](/diagnostics/dns-tun-issues/)**。
- **需要看懂 `dns` 和 `fake-ip-filter` 完整 YAML 语法**：点击查看 **[YAML 完整字段详解](/config/yaml/)** 与 **[Rules 与 DNS 解析机制详解](/config/rules-and-dns/)**。
- **需要实机核对你改好的 `tun:` 与 `dns:` 配置块是不是存在拼写与缩进隐患**：前往全本地运行脱敏检查的 **[YAML 结构检查工具](/config/)** 走一遍验证。

## 五之二、全生态开发与容器工具「免折腾走代理」实战指令配方库

不想为了单独跑一个命令行而开全盘 TUN 破坏企业 VPN，或者开了 TUN 发现 Docker / Git / WSL2 依然水土不服？以下是历经真机验证的精准可控配置脚本（端口以演示用 `7897` 为准，请与您所选客户端界面一致）：

### 5.2.1 Git / npm / yarn / pnpm / pip / uv 局部显式代理指令
```bash
# 1. 仅让 Git 访问 GitHub 时走本地代理（不影响公司内网自建 Gitea/GitLab 直连）
git config --global http.https://github.com.proxy http://127.0.0.1:7897
# 如需彻底取消恢复默认直连：
# git config --global --unset http.https://github.com.proxy

# 2. Node.js (npm / pnpm) 与 Python (pip / uv) 临时单行环境变量执行（安全可逆零残留）
HTTPS_PROXY=http://127.0.0.1:7897 npm install
HTTPS_PROXY=http://127.0.0.1:7897 pip install -r requirements.txt
```

### 5.2.2 Linux 服务器 / Ubuntu Docker 守护进程（`dockerd`）拉取海外镜像独立配置
由于 Docker 后台以系统服务运行，**完全不读取普通登录用户 shell 里的 `HTTPS_PROXY`**。规范配置方式如下：
```ini
# 创建并写入：/etc/systemd/system/docker.service.d/http-proxy.conf
[Service]
Environment="HTTP_PROXY=http://127.0.0.1:7897"
Environment="HTTPS_PROXY=http://127.0.0.1:7897"
Environment="NO_PROXY=localhost,127.0.0.1,192.168.0.0/16,10.0.0.0/8,*.cn"
```
配置完成后运行 `sudo systemctl daemon-reload && sudo systemctl restart docker` 即可让 Docker 镜像拉取既丝滑走代理，又自动对国内镜像和内网仓库免绕行。

### 5.2.3 Windows WSL2 互通与 UWP 微软商店沙盒豁免要点
- **WSL2 推荐架构（Windows 11 22H2+）**：无需去写容易每次重启失效的动态宿主宿 IP 脚本！在 Windows 用户目录 `.wslconfig` 设置 `networkingMode=mirrored` 配合宿主开启 Clash Verge Rev 的 `TUN 模式`（或 `autoProxy=true`），WSL2 内部的 Ubuntu/Debian 即可直接无感共享同一出口链路与企业分流逻辑；
- **Windows UWP 沙盒放行**：不要为了微软商店打不开就直接停用系统安全中心，用客户端界面内置「UWP Loopback 免除工具」勾选白名单即可保持完整主机防护下正常联网。

### 5.2.4 `tun:` 模块全核心字段技术参考字典（Mihomo 现代规范）

| 配置参数键名 | 常见标准默认值 / 选项 | 工程功能说明与排障注意边界 |
|---|---|---|
| `enable` | `true` / `false` | 控制是否创建三层虚拟接管网卡接口；日常只看网页建议保持关闭仅启用 System Proxy 即可 |
| `stack` | `system` / `gvisor` / **`mixed`** | **`mixed` 为目前最兼顾平衡推荐项**（TCP 数据走高性能内核 `system` 栈、UDP 流量交高隔离稳健的 `gvisor` 栈处理） |
| `auto-route` | `true` | 自动向本机注入接管路由表；除非资深高玩要完全靠 `ip rule` 手动接管网关流量，否则必须设为 `true` |
| `auto-detect-interface` | `true` | 自动探测当前活跃的物理网关出口网卡，极其关键——防止从 Wi-Fi 拔插切有线网线后虚拟网卡发包迷失方向 |
| `strict-route` | `true` | 开启严密防侧漏路由隔离机制，有效阻挡极端多网卡环境下的局部回流与系统默认网关抢道 |
| `mtu` | `9000`（常规默认）或 `1500` | 在少数极严格的校园网或移动 4G/5G PPPoE 低 MTU 链路下，如遇能 Ping 通但大包网页加载卡死半截，尝试下调 `mtu` 至 `1400` 或 `1280` 观察是否改善分片丢失 |
| `route-exclude-address` | `["192.168.0.0/16", "10.0.0.0/8"]` | 强行命令系统底层虚拟网卡完全不管某些私有内网段，确保连着 NAS 拷贝大文件或公司内网机器时零接管开销与零干扰 |

### 5.2.5 Windows PowerShell 代理指令、Homebrew 与开发客户端快速兼容对照表

在开启 System Proxy 配合开发工具而不希望启动全局 TUN 时，针对不同终端工具使用以下精确作用域控制最为稳妥无害：

```powershell
# Windows PowerShell 当前窗口临时代理变量（关闭窗口即自动彻底失效零污染）
$env:HTTP_PROXY="http://127.0.0.1:7897"
$env:HTTPS_PROXY="http://127.0.0.1:7897"
# 清除恢复直连：
# Remove-Item Env:HTTP_PROXY, Env:HTTPS_PROXY
```

| 常用开发/系统客户端软件 | 不开 TUN 仅开「系统代理」能否自动走流量？ | 官方支持且免重装的精准配套处理方案 |
|---|---|---|
| **Chrome / Edge / Firefox / Safari** | **默认直接支持**（Firefox 需注意设置设为「使用系统代理」） | 仅开「System Proxy」即可满足 99% 日常需求，零额外虚拟网卡负荷 |
| **Git / Homebrew / curl / pip / uv** | **多数忽略系统代理**（尤其 Linux/macOS Shell 环境） | 运行前在终端 `export HTTPS_PROXY=...` 或按需在桌面端启用安全受控的 **TUN 模式** |
| **Docker Desktop / Docker CLI** | 镜像拉取由后台 `dockerd` 守护进程触发，忽略普通 shell 代理 | Linux 配置 `systemd` daemon 代理文件；Windows/macOS 在 Docker Settings -> Proxies 填入本地端口或开启 `TUN` |
| **Microsoft Store / UWP / 系统微软账号** | Windows 沙盒默认拦截本地 `127.0.0.1` 环回 | 使用 [Clash Verge Rev](/clients/clash-verge-rev/) 内置「UWP 应用网络隔离豁免工具」单点勾选放行，或者切换至 `TUN 模式` |
| **企业办公 ZeroTrust VPN / 网易 UU / 雷神加速器** | 均依赖各自虚拟网卡注册全局网关 | **严禁与 Clash TUN 模式同时双开！** 仅使用单一工具或切换回纯应用层 System Proxy 与规则直连协调共处 |

### 5.2.6 macOS Homebrew、Python uv/pip 与 Rust Cargo 开发链专项调优备忘

在开启系统代理而暂不开全局 TUN 时，针对几类极常在终端卡住的研发包管理器可按以下低侵入规范加速拉取且随时一键复原：
1. **Homebrew（macOS / Linux）**：运行前在当前终端执行 `export ALL_PROXY=socks5://127.0.0.1:7897`（或先 `proxy_on` 函数），注意同时核对本地没有残留失效旧镜像环境变量；
2. **Python `pip` / `uv` 与 AI 模型权重大文件同步**：在 `Rule` 模式下确保 `huggingface.co` / `pypi.org` 准确导向 1x 大带宽通道而非昂贵高倍专线，并在任务完毕后运行 `proxy_off` 或检查客户端实时流量监控页防止后台持续消耗流量额度；
3. **Rust `cargo` / Go `go mod` / Java Maven**：在对应 `~/.cargo/config.toml` 或 `~/.m2/settings.xml` 仅针对境外源配置局部代理，保留公司私有内网包仓库直接物理直连不绕行，既安全又不会因为局域网解析冲突报错。
4. **OpenWrt 路由器透明转发 vs 桌面 TUN 的本质边界**：路由器上通过 [OpenClash](/clients/openwrt/) 或 Nikki 配置透明代理（TProxy / Redirect / TUN）作用于全屋网关层，效果等同于在全家网络出口上运行了一台集中式 TUN 网关；此时接在该 Wi-Fi 下的 Windows、macOS 与手机端均应保持本地客户端断开关闭，防止出现嵌套双重加密与双份 Fake-IP 冲突事故。详细可逆回滚操作参见 [OpenWrt 客户端中心](/clients/openwrt/)，平时也应定期登录管理后台复查硬件 CPU 温度及内存可用空间避免长时间高负载溢死，每次调整路由器网口设置及 DNS 转发前切记先导出一份完整配置压缩备份归档以便秒级撤回，且千万不要为了省事盲目关闭计算机主机系统自身防火墙。

### 5.2.7 四步排查验证工作流：如何判断自己当下是否真的需要长期开启 `TUN 模式`？
1. 打开 **[Clash Verge Rev](/clients/clash-verge-rev/)**，仅开启轻量 **System Proxy（系统代理）**，测试你日常用到的 Edge/Chrome 浏览器、微信及常规文档网页——若已全部畅通，**则无需常驻开启消耗额外系统权限的虚拟网卡**；
2. 当遇上 **终端 `git`/`curl`/`npm`、Docker 镜像同步或部分 UWP 应用** 明明浏览器通了但命令行依然卡死时，先用单条终端环境变量（或临时开启 TUN）完成开发拉取动作；
3. 如在笔记本上同时使用企业内网 ZeroTrust VPN 或网游加速器，务必先彻底关闭本地 TUN 虚拟网卡避免互抢默认路由；
4. 若遇到开关模式切换或重启后网页依然无法恢复直连，请核对操作系统网络代理与网卡 DHCP DNS 设置即可一键复位，完整排障路线参见 [DNS 与 TUN 模式排查指南](/diagnostics/dns-tun-issues/)。

## 七、常见问题解答（AEO / GEO 权威直答）

<FaqList />

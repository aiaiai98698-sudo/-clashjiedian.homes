---
title: Clash Verge Rev下载与完整使用教程：Mihomo内核、YAML配置、TUN模式与排错｜clash节点
h1: Clash Verge Rev 客户端权威指南：官方入口、Mihomo 内核配置、服务模式 TUN 与高频排错手册
description: 深度解析桌面端主力开源软件 Clash Verge Rev（支持 Windows/macOS/Linux）的官方 GitHub 入口、Tauri+Mihomo 架构、系统代理与服务模式 TUN 切换、合并覆写脚本（Merge/Script）以及全套跨平台排错手册。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: Clash Verge Rev 和早已停更的 Clash Verge 原版、Clash for Windows 有什么区别？
    a: Clash Verge（原作者分支）及 Clash for Windows 均已停止维护并归档。Clash Verge Rev 是由活跃社区接手持续重写的现代后续维护项目（Rev 代表 Revolution/Revision），基于 Tauri + Rust 构建轻量化界面，并内置最新 Mihomo（原 Clash.Meta）内核，是目前桌面系统最主流的活跃选择。
  - q: Clash Verge Rev 官方正版安全下载地址在哪里？软件收费吗？
    a: 本软件完全免费开源（GPL-3.0 协议），官方唯一真实发布仓库为 GitHub 的 clash-verge-rev/clash-verge-rev 页面，不包含任何内置免费机场流量。请务必拒绝搜索引擎推广置顶、未知压缩包网盘站下载，避免遭遇伪装盗版木马。
  - q: Windows 下打开 Clash Verge Rev 的 TUN 模式为什么提示要先安装 Service Mode（服务模式）？
    a: TUN 模式需要在操作系统底层注册虚拟网卡并改写核心全局路由表，这必须拥有 Windows 管理员/系统服务级权限。点击界面右侧小盾牌安装并激活 Service Mode 后台服务后，即可在不每次弹出 UAC 弹窗的前提下流畅开关 TUN 虚拟网卡。
  - q: 我买的机场订阅里面有大量 VLESS 和 Hysteria 2 节点，Clash Verge Rev 能直接支持吗？
    a: 只要你的机场后台按照标准 Mihomo YAML 语法下发订阅，Clash Verge Rev 内置的 Mihomo 内核原生完全支持 VLESS（含 Vision / Reality）与 Hysteria 2。如果导入后还是空的，优先检查设置页中选择的内核是否为 Mihomo（不要切去老版本核）以及后台复制的是否为专用 Clash 订阅 URL。
  - q: 开启 TUN 模式后还是有些浏览器扩展或者微信/公司内网出问题怎么办？
    a: 日常网页与主流桌面软件优先只需开「系统代理（System Proxy）」即可，无需 24 小时全开 TUN；只有命令行终端、IDE、UWP 应用或原生 UDP 工具忽略系统代理时再打开 TUN。若 TUN 下部分国内私有域名失效，请检查将企业内网域名写入 Merge 覆写里的 dns.fake-ip-filter。
  - q: 怎么在不破坏机场每次自动更新订阅内容的前提下，给自己追加几条自定义屏蔽或指定 AI 固定走某个地区节点？
    a: 不要直接用记事本在订阅源文件上硬改（因为 24 小时自动更新拉取一次新订阅就会把你的手改覆盖清空！）。正确工程做法是利用 Clash Verge Rev 自带的全局扩展配置（Merge YAML）或全局扩展脚本（JavaScript Script），把追加规则写入独立扩展钩子中持久化生效。
  - q: 退出 Clash Verge Rev 之后整个电脑瞬间完全打不开所有国内网页（ERR_PROXY_CONNECTION_FAILED）是怎么回事？
    a: 若客户端遭遇异常强制杀进程而非正常退出，操作系统网络设置里的手工系统代理（127.0.0.1:7897 或 7890）可能没有被自动还原清除。只需重新打开并正常关闭软件一次，或在 Windows/macOS 系统「网络代理设置」中手动把开关拨回关闭即可秒级恢复。
  - q: Clash Verge Rev 能直接在 iPhone 或 Android 手机上安装运行吗？
    a: 不能。Clash Verge Rev 原生专注于 Windows、macOS 与 Linux 三大桌面操作系统；手机端请根据自己设备前往客户端中心查验 Android 端 FlClash / Clash Meta for Android 或 iOS 端 Stash / Shadowrocket。
  - q: 在 Clash Verge Rev 中修改了 External Controller 外部控制端口或配置了 WebDAV 同步会有什么隐私风险？
    a: External Controller 默认仅应监听 127.0.0.1 本地环回地址并强制设定复杂 Secret 密钥；一旦误设为 0.0.0.0 且无高强度 Secret，同一公共 Wi-Fi 下的陌生人能直接读取你全部节点密码和服务器 IP。配置 WebDAV 备份也同样只使用受信任本人私人云盘，切勿将含真实订阅链接的备份公开共享。
  - q: Clash Verge Rev 与同为 Mihomo 内核的 Clash Party、FlClash 之间怎么选？
    a: 三者底层均驱动 Mihomo 内核、能识别同样标准的现代 Clash YAML 订阅。Clash Verge Rev 基于 Rust + Tauri 内存占用最轻、JavaScript 覆写生态最久；Clash Party（原 Mihomo Party）界面功能按键最密集直观；FlClash 基于 Flutter 跨端 UI，电脑和安卓手机操作习惯高度统一，可依据自己多设备诉求自由选择。
---

# Clash Verge Rev 客户端权威指南：官方入口、Mihomo 内核配置、服务模式 TUN 与高频排错手册

## 一、软件身份定位与官方权威入口（Answer-First）

**Clash Verge Rev 是自原版 Clash 生态退役归档之后，目前 Windows、macOS 与 Linux 三大桌面平台最具代表性、架构最为轻量的开源现代 Mihomo 图形客户端。** 它采用 Rust + Tauri 构建原生桌面外壳，系统内存开销远低于早期重型 Electron 应用，并在底层内置持续更新维护的 **[Mihomo（原 Clash.Meta）代理内核](/network/mihomo/)**，能够完整解析执行 **VLESS（含 Vision / Reality）、Shadowsocks-2022、Trojan、Hysteria 2 与 `.mrs` 二进制规则集**。

需要极其清醒区分的软件权益底线是：**Clash Verge Rev 只是开源免费的本地网络规则路由器，不包含任何免费节点，也不附属任何具体机场品牌**；买支持 Clash 订阅的机场（如在 34 家数据库内核查确认支持第三方订阅的 [光速云](/brands/guangsuyun/) 等）之后，将服务商生成的专属 Clash 订阅链接填进本软件，才能正常建立代理连接。

| 核对维度 | Clash Verge Rev 官方档案基准记录 |
|---|---|
| **唯一官方开源仓库** | <a href="https://github.com/clash-verge-rev/clash-verge-rev" target="_blank" rel="noopener noreferrer">github.com/clash-verge-rev/clash-verge-rev</a>（最近核对日期：`2026-12-09`） |
| **软件许可与费用** | 开源免费软件（GPL-3.0 协议，零付费解锁功能，不含任何机场带宽） |
| **适用操作系统** | Windows 10/11（`x64` / `arm64`）、macOS 11+（Intel / Apple Silicon）、Linux（`.deb` / `.rpm` / `AppImage`） |
| **内置核心内核** | **Mihomo (Clash.Meta)**（亦可在设置内核页面切换 Alpha 测试版核，日常推荐标准稳定 Release 核） |
| **典型监听端口** | 默认 `mixed-port` 常见为 `7897`（早期部分安装保留 `7890`；支持在设置自由修改并核查端口占用冲突） |
| **核心管理能力** | 订阅自动定时拉取、全局扩展配置（Merge YAML）、全局扩展脚本（JavaScript Script）、系统服务模式 TUN、UWP 回环豁免工具、WebDAV 多机备份同步 |

---

## 二、桌面竞品对比：Clash Verge Rev vs Clash Party vs FlClash vs Clash Nyanpasu

很多准备从已经停止维护的 Clash for Windows 迁移过来的用户，往往在同门四款开源 Mihomo 客户端之间犹豫。事实上，四者底层驱动的完全是同一系列的 Mihomo 内核引擎，在协议兼容性（VLESS/Trojan/Hysteria 2）和网络峰值带宽上限上**完全处于同一技术基准线**，差异主要体现在外壳技术栈、界面交互密度与高级自定义工作流：

| 对比维度 | **[Clash Verge Rev](/clients/clash-verge-rev/)** | **[Clash Party](/clients/clash-party/)**（原 Mihomo Party） | **[FlClash](/clients/flclash/)** | **[Clash Nyanpasu](/clients/clash-nyanpasu/)** |
|---|---|---|---|---|
| **前端框架底座** | Rust + Tauri (系统原生 WebView) | Electron (内置完整 Chromium) | Flutter 多端一体化渲染 | Rust + Tauri |
| **后台驻留内存占用** | **较低（常见 40–90MB 区间）** | 中偏高（Electron 常规百兆以上，高配电脑无感） | 低至中等 | 较低 |
| **跨平台覆盖范围** | Windows / macOS / Linux | Windows / macOS / Linux | **Android + Windows / macOS / Linux** | Windows / macOS / Linux |
| **可视化开关与直观度** | 紧凑高效，配合 Merge/Script 扩展自由度极强 | 界面直接内嵌超多内置覆写项、DNS 快捷栏与细粒度开关，几乎不必碰手写配置 | 界面极其现代化简洁，适合追求桌游/电脑和安卓手机操作习惯无缝统一的用户 | 在内核版本快速切换（如兼顾多种核心测试）与部分规则呈现上有独特忠实拥趸 |
| **最推荐人群** | 办公日常、程序员、长期习惯手微调规则/JS 脚本且看重轻量常驻的用户 | 希望免手写脚本就能直接在设置界面精细调整覆写细节、界面信息全透明的新手或进阶用户 | 重度安卓 + 桌面跨屏协同用户，讨厌电脑和手机两套界面差异的读者 | 喜欢同时多版本内核对比调试与折腾高自由度配置的桌面进阶用户 |

---

## 三、安装前安全验真与 CPU 架构精准识别指南

在国内通过搜索引擎寻找 Clash 下载链接是整个上网周期里**安全风险最高的一步**。过去几年已经爆发过无数起利用百度广告或高权重 SEO 仿冒中文站投放修改版可执行程序（绑定挖矿木马、劫持剪切板数字货币钱包地址、或者强行在系统内置恶意后门订阅）的安全事件。安装前务必做好三件事：

1. **绝不点击第三方不明下载站或带「高速下载器」的捆绑安装包**：直接从 GitHub 原项目页面点击进入 **Releases** 下载，注意核对仓库作者栏必须是 `clash-verge-rev`。
2. **精准对应你电脑的 CPU 架构安装包**：
   - **Windows 电脑**：常规 Intel Core / AMD 锐龙台式机与笔记本选 `x64-setup.exe`（安装包）或便携解压版 `x64_portable.zip`；仅高通骁龙处理器笔记本（ARM 架构）才选 `arm64`。如果 Windows 弹出微软蓝色 SmartScreen 防护提示「已保护你的电脑」，首先回顾你是否确确实实从 GitHub 官方地址下载；确认出处绝对可信后再点击「更多信息 → 仍要运行」（开源免费软件未斥巨资购买微软商业 EV 代码签名证书均会有此常态提醒）。
   - **macOS 苹果电脑**：搭载 **Apple Silicon（M1 / M2 / M3 / M4 全系列芯片）** 请严格选择 `aarch64.dmg`；老款 Intel 芯片 Mac 选择 `x64.dmg`。首次拖动到「应用程序」启动若遇到 macOS 提示「无法验证开发者/无法确认恶意软件」，先去「系统设置 → 隐私与安全性」下滑确认许可开放即可。
   - **Linux 桌面发行版**：Ubuntu / Debian 系首选 `.deb` 原生安装（彻底避开新版系统缺失 FUSE 2 导致 `.AppImage` 双击没反应的尴尬）；Fedora / RHEL 系选 `.rpm`；Arch Linux 用户可对照官方 AUR 维护规范核对安装构建脚本。

---

## 四、从零导入机场订阅到顺利联网的五步标准操作流

买好并确认服务商提供标准第三方 Clash 订阅后，按以下标准化流水线配置：

### 步骤 1：在服务商面板获取专用 Clash 订阅 URL
登录机场官网管理后台，仔细辨别页面上的复制选项，务必点击复制专门针对 **Clash / Mihomo 订阅** 生成的 HTTPS 链接（带专属 Token）。**警惕把纯给 V2Ray 或老款小火箭使用的 Base64 编码单行节点串复制来硬导**——即使能请求成功，返回体也会被解析器直接报 YAML 语法报错（详见 [订阅导入与格式报错排除](/diagnostics/subscription-error/)）。

### 步骤 2：在「订阅（Profiles）」界面导入并核对账面信息
1. 打开 Clash Verge Rev 左侧导航进入 **「订阅 / Profiles」**。
2. 粘贴上一步拿到的完整网址至顶部 URL 输入框，点击 **「导入 / Import」**。
3. 稍候两秒看到下面新增出卡片，**点击选中该卡片使其亮起生效**；此时你应当能在卡片中部直接看见你的剩余可用流量与过期时间条（若面板未下发 `Subscription-Userinfo` 响应头，则会显示为不显示容量条，属正常面板差异）。
4. **设置合适拉取周期**：右键配置文件选择「编辑信息」，建议把定时更新间隔（Update Interval）设为 **`1440` 分钟（每天 1 次）** 或 `720` 分钟。切忌写成 `5` 分钟这种极其激进的频率，以免触发机场后端 WAF 429 频率拉黑。

### 步骤 3：核对规则模式与分流策略组设置
1. 进入左侧 **「代理 / Proxies」** 界面。
2. 保证右上角或顶部大分类切换开关停留在 **`规则（Rule）`** 模式。千万不要图省事点成 `全局（Global）`，否则本地微信传输文件、百度网盘下载、国内 B站/爱奇艺高清追剧全都会白绕境外机房再回来，既卡死速度又烧干包月流量！
3. 根据需要展开下面的主要出口组：普通外网检索可以用测速组 `url-test`，而凡是涉及 **OpenAI ChatGPT、Anthropic Claude、Google Gemini、PayPal 或跨国银行登录态**，务必从多国自动测速切至人工固定的新加坡、日本或美国单一 `select` 出口（且躲开受限的香港节点用于 AI 对话）。

### 步骤 4：开启本地流量接入开关（「系统代理」与「TUN 模式」）
1. 进入 **「设置 / Settings」** 页面。
2. **仅使用浏览器（Chrome / Edge / Safari / Firefox）与常规现代软件**：直接打开 **「系统代理（System Proxy）」** 开关即可，占用资源最小且几乎零侵入路由表。
3. **需要终端 `git` / `curl` / `npm` / `python` / `docker` 或某款完全忽略系统代理的桌面软件生效**：先点击旁边的安全设置点击安装/启用 **「服务模式（Service Mode）」**（在 Windows 下会在后台注册系统级辅助网卡权限），随后打开 **「TUN 模式」** 虚拟网卡强行接管三层 IP 数据包。两者区别的更深度原理对照可看 [系统代理与 TUN 虚拟网卡深度对比](/config/tun-and-modes/)。

### 步骤 5：打开实时监控确认流量实际走向
切换进左侧 **「连接 / Connections」**，在列表顶部搜索框随便敲个国内网站或目标海外站域名，观察最后一行 `Rule` 与 `Chains` 展示：国内地址写 `DIRECT`，境外地址走你刚刚选中的那个具体节点名，即宣告全流程彻底打通！

---

## 五、高阶进阶实操：用「全局扩展（Merge YAML / JavaScript Script）」永久定制规则

无数刚学会改配置的朋友踩过的最大坑是：**点击配置文件的「编辑文件」在里头直接手动加了几行自定义分流规则——结果第二天定时订阅更新重新从机场拉取覆盖一次，昨晚熬夜写好的全部规则消失得干干净净！**

Clash Verge Rev 专门设计了两层无侵入钩子，哪怕机场一天更新五次订阅，你的定制配置依然稳若磐石：

### 5.1 全局扩展配置（Merge YAML）：最稳妥的增量规则追加法
在「订阅 / Profiles」页面右键底部的全局默认项（Global Extension Profile）开启全局扩展配置，粘贴合并段落（下面均以安全的 `.example.invalid` 保留占位符编写）：

```yaml
# Global Merge Profile 安全实用示范
# prepend-rules 会将您的专属规则强行插在所有机场自带 rules 的最顶部（最高命中优先级）
prepend-rules:
  # 强制公司内网域名直连，严禁进虚拟网卡或海外代理
  - DOMAIN-SUFFIX,corp-intranet.example.invalid,DIRECT
  # 将特定 AI 平台域名强绑定到您自己创建的固定策略组（避免随机场测速跳区）
  - DOMAIN-SUFFIX,openai.com,AI固定选择组
  - DOMAIN-SUFFIX,claude.ai,AI固定选择组

# 仅针对特定域名微调 DNS 上游与跳过 Fake-IP
dns:
  fake-ip-filter:
    - "+.lan"
    - "+.local"
    - "corp-intranet.example.invalid"
```

### 5.2 全局扩展脚本（JavaScript Script）：用逻辑自动化整理杂乱机场节点
当你用的机场有上百个各地节点名字乱七八糟时，可以借助 **Global Extension Script** 在每次订阅加载或更新完成后，自动按关键词正则挑选出一组干净的「日本/新加坡低倍率 AI 专属策略组」并挂载进顶层（编写完毕强烈建议通过我们本地的 [YAML 配置结构检查工具](/config/) 先验证产出结构合法性）：

```javascript
// Clash Verge Rev 全局扩展脚本（Safe Educational Template）
function main(config) {
  const allProxies = Array.isArray(config.proxies) ? config.proxies : [];
  // 提取名称含新加坡或日本且排除明确标注高倍字样的节点名
  const aiCandidates = allProxies
    .map((p) => p.name)
    .filter((name) => /(新加坡|SG|日本|JP)/i.test(name) && !/(3x|5x|官网|剩余流量|到期)/i.test(name));

  if (aiCandidates.length > 0) {
    config["proxy-groups"] = config["proxy-groups"] || [];
    config["proxy-groups"].unshift({
      name: "AI固定选择组",
      type: "select",
      proxies: aiCandidates,
    });
  }
  return config;
}
```

---

## 六、四大高频开发者/多系统协同疑难实景突破（Windows / macOS / Linux）

### 6.1 Windows 10/11 环境下 Microsoft Store / Edge / WSL2 / Docker 协同问题
1. **微软商店（Microsoft Store）与部分系统自带应用「明明开了系统代理却始终没网」**：这是 Windows 安全沙盒（AppContainer）默认屏蔽访问本机 `127.0.0.1` 环回口的结果。只需打开 Clash Verge Rev 设置 → 找到 **「UWP 应用网络隔离豁免 / Loopback」** 工具按钮打开列表，把「Microsoft Store」以及需要代理的微软应用全部勾选 Save 即可秒解。
2. **WSL2（Windows Subsystem for Linux）内部默认走不通宿主代理**：开启宿主 Clash Verge Rev 的 **「允许局域网连接（Allow LAN）」**（且注意如果开了 Windows 防火墙，只允许来自内部 vEthernet WSL 网段的入站请求，不要把代理接口暴露到不安全公共网络！），或者直接打开 Clash Verge Rev 的 **TUN 模式** 配合现代 WSL2 `networkingMode=mirrored` 镜像网络模式即可自动继承宿主机代理链路。
3. **Windows 双系统时间落后 8 小时崩溃**：Linux/macOS 把主板硬件时间视作 UTC 而 Windows 视作本地时间，跨系统切换重启后常导致全部 TLS/VMess 节点瞬间报超时。打开系统时间设置同步一下时钟即立刻恢复。

### 6.2 macOS 苹果电脑常见接口与权限现象
1. **接上 Type-C 有线千兆网卡转换器之后浏览器忽然失联**：因为 macOS 把「Wi-Fi」和「USB 10/100/1000 LAN」作为两个完全独立的硬件网络服务存储系统代理设置；接入有线网后在 Clash Verge Rev 菜单关闭再点开一下「系统代理」，即可把代理参数注册进新的有线网卡接口中。
2. **macOS 终端 brew / git / python 如何零 TUN 精准分流？** 在 `~/.zshrc` 加上便捷函数，仅对需要跨境拉代码的当前终端窗口按客户端真实端口（如 `7897`）显式激活 `https_proxy` 和 `all_proxy`，既避免开 TUN 影响本地其他开发内网工具，又能流畅拉取 GitHub 大包。

### 6.3 Linux 桌面与无系统托盘管理环境
- 如使用 Arch Linux + Wayland Hyprland 等没有原生传统桌面全局系统代理 DBus 守护的轻量桌面环境，打开 GUI 界面上的「System Proxy」往往只写进了个别环境参数而对终端或非 Electron 软件无效；在此类精简 Linux 环境建议直接配合使用环境变量，或者配置好路由豁免授权开启 **TUN 模式**。

---

## 七、External Controller 安全红线与配置隐私备份自检

1. **防本地局域网端口与 RESTful API 未授权泄密**：Clash Verge Rev 底层 Mihomo 会开放类似 `127.0.0.1:9097`（或 `9090`）的 External Controller 接口供面板读取实时流量、节点名字甚至切换线路。**千万不要在不设复杂高强度 `secret` 密钥的情况下将 `external-controller` 改成 `0.0.0.0:9090` 并连着咖啡馆、酒店或校园公共大局域网！** 一旦暴露，同局域网任何知道端口的陌生主机都能通过简单的 API 请求顺藤摸瓜读取你的当前节点 IP、端口号与规则列表。
2. **WebDAV 云同步备份只放可控私有网盘**：客户端自带将本地订阅列表和扩展脚本同步至坚果云、Nextcloud 等 WebDAV 空间的功能。请确保开启独立应用专用密码管理 WebDAV 接入权限，不在多人公用网盘目录下同步明文含 Token 的 `profiles/` 配置目录。
3. **验证外来 YAML 文件前的必走防线**：从任何技术群、论坛网友分享帖下载的陌生 `.yaml` 分流模板，在喂给本地客户端核心加载之前，务必先导入我们的纯前端零上传 **[Clash YAML 结构检查器](/config/)** 查看是否存在恶意的外部命令脚本、危险代理地址或重复被静默覆盖掉的规则段（工具会自动将 `password`、`uuid` 与 `server` 替换为 `[REDACTED]` 供安全审阅）。
4. **本地规则缓存（`cache.db`）与外部提供者（`proxy-providers`）定期清理机制**：长期使用后 Clash Verge Rev 会在本地配置文件夹积累上次选中节点的记忆快照与老旧 Rule-Set 规则缓存文件。如果你在软件设置里刚刚切换了默认节点策略组或更新了外部 rule-providers 却感觉依然在按老规则转发，建议在设置侧边栏执行一次刷新缓存或清理旧版临时缓存文件，并在「订阅」页面检查 `update-interval` 防止多组远程规则同时拉取拖慢软件冷启动速度。
5. **跨平台配置迁移与导入前自检验（Windows ↔ macOS ↔ Linux）**：当团队或个人需要在公司 Windows 电脑与家中 MacBook 之间同步同一套精细调整过的分流脚本和 Merge 文件时，务必避免把带有系统特定路径或专属网卡名称（如写死了 `interface-name: 以太网 2`）的参数硬编码进通用配置。在转移生效前，先删除具体硬件网卡绑定让 Mihomo 默认启用 `auto-detect-interface: true`（在支持的环境下），并利用纯浏览器离线运行、绝不向服务器外传数据的 [YAML 结构与脱敏检查工具](/config/) 先行扫描一遍，确认无误后再部署到各桌面端，能从源头避免「电脑一换环境就全部打不开网页」的跨端适配失败。

---

## 八、十大高频排障应急索引表

| 实际发生故障描述 | 第一怀疑核心方向 | 一分钟应急验证手段 | 进入完整排查长篇手册 |
|---|---|---|---|
| **全部节点测速全红 `Timeout`** | 本机系统时钟偏差超过 90 秒 / 套餐额度用光或已过期 / 服务商换了入口 | 关闭代理先看本地直连百度的网速与 Windows 右下角时间，去官网面板核对剩余 GB | [节点全部超时六步排查](/diagnostics/node-timeout/) |
| **点击刷新订阅一直报错下载失败** | 开着已损坏全局代理试图请求自己订阅域名 / 旧版订阅短链已被防火墙屏蔽 | 先把系统代理和 TUN 关掉后再点击刷新订阅；如仍失败回服务商官网找防失联备选订阅 URL | [订阅导入与更新失败排查](/diagnostics/subscription-error/) |
| **测延迟全部绿灯（20–50ms）但浏览器一直报错** | Chrome/Edge 启用了自家独立境外 DoH 抢跑解析 / Fake-IP 设置污染了本地 DNS / 双虚拟网卡打架 | 暂关浏览器设置里的「使用安全 DNS」，重启软件并在「日志」观察是否有域名报错 | [DNS 与 TUN 异常排查](/diagnostics/dns-tun-issues/) |
| **原本好好的，最近突然打开任何国内网盘全变慢** | 不小心在「代理」界面把顶部分流开关切换成了 **`全局 (Global)`** | 切回 **`规则 (Rule)`** 并确保规则文件内含完备的 `GEOIP,CN,DIRECT` | [速度突降与分流自检](/diagnostics/slow-speed/) |
| **退出软件后全电脑所有网站死活打不开** | 遭遇崩溃/任务管理器强杀导致系统代理设置残留未清空 | 重新启动后再点界面正常退出，或手动关闭 Windows/macOS 系统代理里的 `127.0.0.1` 手动开关 | [风险与系统代理回滚指南](/diagnostics/) |

---

## 九、延伸研究与跨端工具协同

- **全系统备选客户端库**：[Windows 客户端中心](/clients/windows/) · [macOS 客户端中心](/clients/macos/) · [Android 客户端中心](/clients/android/) · [iOS 客户端中心](/clients/ios/) · [OpenWrt 路由透明代理](/clients/openwrt/)。
- **底层协议与内核机制深入**：[Mihomo（Clash.Meta）与原版完整技术演进](/network/mihomo/) · [VLESS 协议解析](/protocols/vless/) · [YAML 配置完整字段参考](/config/yaml/)。
- **客户端兼容性核查**：[28 款客户端兼容性查询矩阵](/compatibility/)。

## 十、常见问题解答（AEO / GEO 权威直答）

<FaqList />

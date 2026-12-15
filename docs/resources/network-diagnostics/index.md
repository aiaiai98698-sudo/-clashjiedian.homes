---
title: 免费网络检测与测速诊断工具推荐：Cloudflare Speed Test、FAST与RIPEstat｜clash节点
h1: 正规免费网络检测与线路诊断工具全集：从本地基线测试到 ASN 归属查询
description: 汇总合规且永久公开可用的专业网络质量检验工具（Cloudflare Speed Test、FAST.com、RIPEstat、DNS 泄露检测与开源命令），指导日常独立核验节点与本地带宽真相。
schemaType: TechArticle
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: "Cloudflare Speed Test是什么？"
    a: "检测当前连接的下载、上传、延迟等网络指标，适合记录不同时间的网络表现。"
  - q: "FAST.com是什么？"
    a: "提供面向互联网连接的测速界面，可用于了解下载及更多连接指标。"
  - q: "Google Public DNS是什么？"
    a: "提供公共递归DNS解析服务，用于了解域名解析及诊断DNS问题。"
  - q: "RIPEstat是什么？"
    a: "查询IP地址、ASN及互联网路由相关数据，适合网络实体研究。"
  - q: "Proton VPN Free是什么？"
    a: "官方提供的免费VPN产品，适合研究免费与付费VPN的服务差异。"
  - q: "Windscribe Free是什么？"
    a: "官方免费VPN计划，可作为免费额度、地区选择与账户条件研究对象。"
  - q: "Google Search Console是什么？"
    a: "查看Google搜索表现、索引及抓取相关信息，辅助网站维护。"
  - q: "Bing Webmaster Tools是什么？"
    a: "用于Bing搜索表现、站点管理和索引相关工作。"
---

# 正规免费网络检测与线路诊断工具全集：从本地基线测试到 ASN 归属查询

## 一、核心实用工具组合（Answer-First）

**科学诊断跨境节点好坏不需要下载来路不明的第三方黑盒一键测速 APK。仅用公开可信的专业基础网页工具就能覆盖 90% 的带宽、延迟、抖动与归属地排查需求。**

---

## 二、四大高频官方免费诊断平台推荐

| 工具平台 | 官方入口 | 核心用途与研究价值 | 使用局限说明 |
|---|---|---|---|
| **Cloudflare Speed Test** | <a href="https://speed.cloudflare.com" target="_blank" rel="noopener noreferrer">speed.cloudflare.com</a> | 同界面一并测出下行、上行、空载延迟、带负载延迟（Bufferbloat）、抖动与真实 UDP 丢包率 | 重点测量到就近 Cloudflare Anycast 接入点链路表现 |
| **FAST.com** | <a href="https://fast.com" target="_blank" rel="noopener noreferrer">fast.com</a> | Netflix 运维单刀直入测量流媒体真实并发下载上限，界面纯净零广告 | 偏重衡量到达流媒体缓存节点的吞吐表现 |
| **RIPEstat** | <a href="https://stat.ripe.net" target="_blank" rel="noopener noreferrer">stat.ripe.net</a> | 国际权威 Internet 资源查询门户，精准核对任意 IP 地址背后的真实 BGP 前缀、ASN 归属组织与注册机构 | 面向技术研究定位机房 ASN，不直接代表个人账号风控状态 |
| **Ping / Traceroute / MTR（系统自带）** | 系统终端自带 `ping` / `mtr` | 查明数据包在哪一跳（本地路由、省内城域网还是跨境国际口）开始飙高丢包 | 仅衡量 ICMP 响应及路由跳转，部分中间路由禁 Ping 不代表链路死掉 |

---

## 三、进一步阅读延伸

- 结合这些免费工具实践 [晚高峰测速与丢包测试方法论](/benchmark/peak-hour-methodology/)。
- 对比查看本站已收录的 23 份真实测试截图档案：[实测与解锁图证库](/evidence/)。

<!-- CLUSTER5_ENRICH_START -->

## 三之二、全套无隐私入侵网络诊断工程 SOP：如何用免费公共工具在 180 秒内精准定损？

在网络出现延迟波动、特定站点加载空白或怀疑线路绕路丢包时，切勿盲目下载来源未知的「网络修复大师 exe」，也不需要向陌生网页泄漏自己机场配置文件的秘钥。使用国际互联网基础机构公开提供的合规免费检测工具，按下面四步标准流程自查立判：

### 第 1 步 · 使用 Cloudflare Speed Test 建立「裸跑物理宽带基线」（排掉家中路由瓶颈）
1. 彻底关闭桌面或手机上的代理开关（保证本机走真实中国境内物理网关直连）；
2. 访问 <a href="https://speed.cloudflare.com/" target="_blank" rel="noopener noreferrer">Cloudflare Speed Test</a> 并观察完一轮全项测试——重点盯死左下与右上三个核心数字：**`Latency (Unloaded 空载)`、`Loaded Latency (带载缓冲膨胀延迟/Bufferbloat)` 与 `Packet Loss (丢包率)`**；
3. **实操判定线**：如果在完全不开任何代理的情况下，家里物理连接就已经显示出 **`2% 以上 Packet Loss` 或 `Loaded Latency 瞬间飙升上千毫秒`**，故障 100% 锁定在你自己的光猫老化、2.4GHz 穿墙信号微弱或局域网有人狂占上行 P2P——先换回 5GHz Wi-Fi / 插千兆网线或重启光猫，再往下排查机场。

### 第 2 步 · 对比 FAST.com 与单文件实测，拆穿「假高带宽虚荣指标」
1. 开启代理切回你最常疑虑的节点，打开 <a href="https://fast.com/" target="_blank" rel="noopener noreferrer">Netflix FAST.com</a> 看极简瞬时拉流峰值，点开「显示更多信息」记录下 **已加载延迟（Loaded）与上传速率**；
2. 明白工程局限性：**`FAST.com` 连向距离出口最近的 Netflix 边缘缓存节点（CDN）**，它能证明该节点出站到流媒体缓存极顺滑，但不能拿来担保它跨太平洋直连访问北美开发服务器或特定私有接口一样快；日常代码库或 AI 上传表现，应当对照 **[测速工具差异原理详解](/benchmark/speedtest-tools/)** 中的单连接测试口径一并衡量。

### 第 3 步 · 查询 RIPEstat / BGP 与 AS 自治域归属，辨别宣称线路与落地真相
1. 在合法授权排障场景下，通过欧洲网络协调中心权威公共查询门户 <a href="https://stat.ripe.net/" target="_blank" rel="noopener noreferrer">RIPEstat</a> 查询您当前**真实可见合法出口端点**（切忌泄露并向任何第三方上传私有节点密钥）的自治域编号（ASN）与路由广播记录；
2. 理性区分概念：**节点列表里的地区旗帜汉字叫什么，不等于服务器芯片就物理插在哪个国家机房，也不等于你的 IP 在外部平台风控库里就归为原生本土家宽！** 掌握「机房广播 IP vs 原生归属 IP vs 家庭住宅宽带 IP」区别，详见 **[网络线路与原生 IP 研究专篇](/routes/)**。

### 第 4 步 · 本机纯离线安全命令行排查与配置文件健康体检
1. 如果需要检查终端与路由器为什么只有部分应用不走代理、或排查是不是本地配置 `rules:` / `dns:` 写入出错引发假死，立刻返回使用本站在纯本地浏览器内存沙盒运行且强制 `[REDACTED]` 隐私脱敏的 **[Clash YAML 结构检查器](/config/)**；
2. 同时结合 **[全场景故障排查与可逆复原中心](/diagnostics/)** 一分钟确认系统日期时钟、系统代理残余状态和 Chrome 自带安全 DNS 设置。

## 三之三、附表：全站收录 48 项合法公开免费网络检测、开发与学习工具全景库（均非破解及偷盗节点）

为了帮您远离充满病毒木马陷阱的「破解版网络工具站」，下表汇集了全站经审计核对通过的 **全部 48 项合规公开免费资源**（清晰标注免费口径与限制境界；完整卡片检索浏览详见 **[免费资源中心主站](/resources/)**）：

| 资源工具名与编码 | 分类 | 支持平台 | 免费界定口径 | 核心功能用途 | 使用必须注意的客观边界 | 官方入口 |
|---|---|---|---|---|---|---|
| **Cloudflare Speed Test** (`FR-001`) | 免费网络资源与检测 | 浏览器 | 免费公共服务。 | 检测当前连接的下载、上传、延迟等网络指标，适合记录不同时间的网络表现。 | 测量目标、设备、Wi-Fi环境及测试时段都会影响结果；不等于所有应用速度，也不是机场综合排名。 | <a href="https://speed.cloudflare.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **FAST.com** (`FR-002`) | 免费网络资源与检测 | 浏览器 | 免费公共服务。 | 提供面向互联网连接的测速界面，可用于了解下载及更多连接指标。 | 测速消耗流量；对Netflix测速基础设施的结果不等于Netflix账号可用性或视频解锁情况。 | <a href="https://fast.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Google Public DNS** (`FR-003`) | 免费网络资源与检测 | 支持自定义DNS的设备及网络 | 免费公共服务。 | 提供公共递归DNS解析服务，用于了解域名解析及诊断DNS问题。 | DNS不等于VPN，不能保证隐藏IP、解决网络中断或解除服务限制；配置前记录原设置。 | <a href="https://developers.google.com/speed/public-dns" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **RIPEstat** (`FR-004`) | 免费网络资源与检测 | 浏览器 | 免费公共查询。 | 查询IP地址、ASN及互联网路由相关数据，适合网络实体研究。 | 注册地址、路由公告与真实服务器位置不是同一个概念；不应据此断言住宅IP或安全性。 | <a href="https://stat.ripe.net/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Proton VPN Free** (`FR-005`) | 免费网络资源与检测 | 官方支持平台 | 免费基础套餐。 | 官方提供的免费VPN产品，适合研究免费与付费VPN的服务差异。 | 免费节点、设备、功能及地区条件以官方当前页面为准；不承诺平台解锁、匿名性或实际速度。 | <a href="https://protonvpn.com/free-vpn" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Windscribe Free** (`FR-006`) | 免费网络资源与检测 | 官方支持平台 | 免费基础套餐。 | 官方免费VPN计划，可作为免费额度、地区选择与账户条件研究对象。 | 流量额度及验证条件可能变化；不写未经核验的固定GB数，不保证流媒体或AI平台可用。 | <a href="https://windscribe.com/features/use-for-free" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Google Search Console** (`FR-007`) | 免费SEO与网站检测 | 浏览器；需要站点权限 | 免费站长工具。 | 查看Google搜索表现、索引及抓取相关信息，辅助网站维护。 | 需要验证站点所有权；数据有延迟，提交URL及Sitemap不等于收录承诺。 | <a href="https://search.google.com/search-console/about" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Bing Webmaster Tools** (`FR-008`) | 免费SEO与网站检测 | 浏览器；需要站点权限 | 免费站长工具。 | 用于Bing搜索表现、站点管理和索引相关工作。 | 官方入口为动态页面，本轮未读取完整功能说明；具体报告、配额及验证方式待核验。 | <a href="https://www.bing.com/webmasters/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **PageSpeed Insights** (`FR-009`) | 免费SEO与网站检测 | 浏览器 | 免费检测工具。 | 分析页面性能，并在有数据时展示实验室与真实用户体验指标。 | 实验室分数不等同现场体验；缺少CrUX数据不代表网站故障。 | <a href="https://pagespeed.web.dev/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Rich Results Test** (`FR-010`) | 免费SEO与网站检测 | 浏览器 | 免费检测工具。 | 检查页面或代码是否符合Google支持的富媒体搜索结果类型相关要求。 | 检测通过不保证获得富媒体结果；并非所有Schema类型都属于Google富结果支持范围。 | <a href="https://search.google.com/test/rich-results" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Schema Markup Validator** (`FR-011`) | 免费SEO与网站检测 | 浏览器 | 免费检测工具。 | 检查网页中的Schema.org结构化标记及相关问题。 | 语法正确不代表事实正确，也不代表获得搜索结果展示资格。 | <a href="https://validator.schema.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **W3C Markup Validator** (`FR-012`) | 免费SEO与网站检测 | 浏览器 | 免费检测工具。 | 检查网页标记，提供URL、上传文件或直接输入等方式。 | 标记验证不能替代无障碍、浏览器、SEO和安全测试；现代HTML可另查官方Nu检查器。 | <a href="https://validator.w3.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **GitHub** (`FR-013`) | 免费建站与开发资源 | 网页、Git客户端 | 免费基础功能。 | 代码仓库及版本协作平台，可管理博客源代码与内容更新。 | 免费账号不代表所有CI、存储及企业功能免费；公共仓库会公开内容。 | <a href="https://github.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **GitHub Pages** (`FR-014`) | 免费建站与开发资源 | 静态HTML/CSS/JS | 免费托管条件适用。 | 可从GitHub仓库发布静态网站，适合项目文档及符合政策的站点。 | 免费账户公开仓库条件及使用政策需要遵守；不能默认适合作为商业交易或商业SaaS托管。 | <a href="https://pages.github.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Cloudflare Pages** (`FR-015`) | 免费建站与开发资源 | 静态站点及适用Functions | 免费额度。 | 提供静态站点部署能力，可接入Git仓库或使用支持的上传方式。 | 构建、文件、项目及Functions等资源限制随计划变化；域名注册并非随托管免费。 | <a href="https://pages.cloudflare.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Astro** (`FR-016`) | 免费建站与开发资源 | Node.js开发环境 | 开源软件。 | 面向内容网站的Web框架，适用于Markdown博客、静态内容与按需交互。 | 开源框架不包含域名、服务器、外部API的全部成本；版本和Node要求需核对。 | <a href="https://astro.build/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **VitePress** (`FR-017`) | 免费建站与开发资源 | Node.js开发环境 | 开源软件。 | 基于Vite与Vue的静态站点生成器，适合知识库、技术文档及自定义主题博客。 | 不是开箱即用的所有商业博客功能集合；需按实际配置实现SEO和路由。 | <a href="https://vitepress.dev/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Pagefind** (`FR-018`) | 免费建站与开发资源 | 静态HTML及浏览器 | 开源软件。 | 在构建后索引静态HTML，提供无需常驻搜索服务器的站内全文检索。 | 中文分词、语言支持、索引大小及版本行为需确认；不等于Google/Bing索引。 | <a href="https://pagefind.app/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Unsplash** (`FR-019`) | 免费设计素材与字体 | 网页 | 免费授权素材与付费内容并存。 | 提供摄影素材，适合编辑插图、博客封面及背景研究。 | 区分免费授权和Unsplash+；不得把原图无实质修改转售或复制图库；人物肖像和商标权需另核。 | <a href="https://unsplash.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Pexels** (`FR-020`) | 免费设计素材与字体 | 网页 | 免费授权素材。 | 提供图片及视频素材，适合博客配图、视频及视觉设计。 | 免费许可不自动覆盖商标、肖像或暗示代言；不得不加修改转售素材。 | <a href="https://www.pexels.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Pixabay** (`FR-021`) | 免费设计素材与字体 | 网页 | 免费授权素材。 | 涵盖图像、视频、音乐、音效等内容，适合多媒体资源研究。 | 不同作品可能涉及第三方权利；不得将单独素材当作可自由转售资源包，音乐还需考虑平台权利声明。 | <a href="https://pixabay.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Google Fonts** (`FR-022`) | 免费设计素材与字体 | 网页、字体文件 | 开放字体资源。 | 用于选择网站字体、排版及字体自托管研究。 | 本轮许可证页面未返回可读正文；逐字体核对许可，改名、再分发及商标条件不能概括。 | <a href="https://fonts.google.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Lucide** (`FR-023`) | 免费设计素材与字体 | SVG及前端组件 | 开源图标。 | 提供一致的线性图标体系，可用于导航、工具及数据界面。 | 遵循图标及软件许可证、保留要求的声明；不把第三方品牌图标冒充认证。 | <a href="https://lucide.dev/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **unDraw** (`FR-024`) | 免费设计素材与字体 | SVG及网页 | 免费授权插画。 | 提供可用于项目的插画，适合知识专题、空状态及使用指南。 | 许可禁止复制其服务、素材包再分发及特定机器学习用途；具体以官方条款为准。 | <a href="https://undraw.co/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **PDF24 Tools** (`FR-025`) | 免费在线与办公工具 | 浏览器；另有Windows桌面工具 | 免费在线工具。 | 提供PDF合并、拆分、转换、压缩等工具，适合普通文档处理。 | 在线处理可能上传文件；含身份证、合同、账号或订阅信息的文件优先使用可信离线方案。 | <a href="https://tools.pdf24.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Squoosh** (`FR-026`) | 免费在线与办公工具 | 浏览器 | 免费在线图像工具。 | 用于图像压缩、编码格式及质量对照，适合博客图片性能优化。 | 有损压缩可能损失细节；不能把压缩后的图像当作未修改原始证据。 | <a href="https://squoosh.app/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Photopea** (`FR-027`) | 免费在线与办公工具 | 浏览器 | 免费基础功能。 | 提供浏览器图像编辑能力，适合简单封面、图层和设计文件处理。 | 免费功能和付费权益需核对；第三方PSD模板及素材有独立授权。 | <a href="https://www.photopea.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **diagrams.net / draw.io** (`FR-028`) | 免费在线与办公工具 | 浏览器及官方桌面版本 | 免费基础工具。 | 用于流程图、架构图及技术关系图制作。 | 集成产品可能有独立费用；示意架构不等于真实测试线路。 | <a href="https://app.diagrams.net/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Excalidraw** (`FR-029`) | 免费在线与办公工具 | 浏览器 | 开源组件及在线基础功能。 | 适合手绘风白板、概念图、文章解释图及早期界面草图。 | 本轮应用入口未返回完整正文；同步、团队及商业服务条件需另核；分享前检查内容。 | <a href="https://excalidraw.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **LibreOffice** (`FR-030`) | 免费在线与办公工具 | Windows/macOS/Linux等官方支持系统 | 开源办公软件。 | 提供文档、电子表格及演示文稿等办公编辑能力。 | 复杂Office格式、宏与字体不一定完全兼容；模板与插件需单独核对。 | <a href="https://www.libreoffice.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **7-Zip** (`FR-031`) | 免费开源桌面软件 | Windows及官方提供的其他构建 | 免费开源软件。 | 用于压缩与解压缩多种归档格式。 | 不同格式及平台支持有差异；密码保护压缩包不等于文件安全，来源不明文件不要运行。 | <a href="https://www.7-zip.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **VLC media player** (`FR-032`) | 免费开源桌面软件 | 桌面及官方支持移动平台 | 免费开源软件。 | 本地及支持来源的媒体播放工具，适合媒体格式及字幕知识。 | 不是免费影视版权来源；播放能力不意味着合法获取任意付费内容。 | <a href="https://www.videolan.org/vlc/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **OBS Studio** (`FR-033`) | 免费开源桌面软件 | Windows/macOS/Linux | 免费开源软件。 | 用于录屏、视频采集和直播制作，适合制作真实教程。 | 直播平台服务、插件和素材可能收费；录制应有权限并避免泄露订阅、密码和个人信息。 | <a href="https://obsproject.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **GIMP** (`FR-034`) | 免费开源桌面软件 | Windows/macOS/Linux等 | 免费开源软件。 | 本地图像编辑工具，可用于裁剪、图层、图像调整及网页配图。 | 与其他编辑器的专有格式及插件兼容性需验证；不能将修图结果冒充原始测试截图。 | <a href="https://www.gimp.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Inkscape** (`FR-035`) | 免费开源桌面软件 | Windows/macOS/Linux等 | 免费开源软件。 | 以矢量图形编辑为核心，适合原创Logo、图标及网络概念插图。 | 字体与导入素材各有授权；品牌标识不能伪造官方认证。 | <a href="https://inkscape.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Audacity** (`FR-036`) | 免费开源桌面软件 | Windows/macOS/Linux等 | 免费开源软件。 | 本地音频录制与编辑工具，适合教程旁白及音频基础知识。 | 音乐、配音、插件及可选云服务有独立条款；不得录制或传播无权使用的音频。 | <a href="https://www.audacityteam.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **MDN Web Docs** (`FR-037`) | 免费学习、文档与电子书 | 网页 | 免费公共技术文档。 | Web标准、HTML、CSS、JavaScript及浏览器API学习资料。 | 浏览器支持与标准演进需查阅当前兼容表；引用和代码复用遵守页面许可。 | <a href="https://developer.mozilla.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **freeCodeCamp** (`FR-038`) | 免费学习、文档与电子书 | 网页 | 免费学习资源。 | 提供编程课程和练习，适合从基础向实际项目学习。 | 课程、证书规则及语言覆盖会更新；学习证书不等同学位或工作保证。 | <a href="https://www.freecodecamp.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **MIT OpenCourseWare** (`FR-039`) | 免费学习、文档与电子书 | 网页及课程提供的下载方式 | 开放课程材料。 | 公开MIT课程材料，可用于自主学习及研究。 | 并非正式入学、学位或导师服务；课程资源内第三方内容许可可能不同。 | <a href="https://ocw.mit.edu/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Khan Academy** (`FR-040`) | 免费学习、文档与电子书 | 网页及官方应用 | 免费学习资源。 | 提供基础学科的讲解和练习资源，适合巩固知识。 | 额外产品可能有不同收费规则；语言、地区和课程覆盖需核验。 | <a href="https://www.khanacademy.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **OpenStax** (`FR-041`) | 免费学习、文档与电子书 | 网页及对应教材格式 | 开放教材。 | 提供开放教材资源，适合系统学习及课堂参考。 | 本轮入口需JavaScript；各教材许可证、印刷版费用及补充服务需逐项核对。 | <a href="https://openstax.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Project Gutenberg** (`FR-042`) | 免费学习、文档与电子书 | 网页、电子阅读器 | 公共领域及授权电子书。 | 提供大量合法可访问的电子书，以公版作品为重要组成。 | 美国公版状态不自动适用于所有国家；每本书的版权声明及商标使用条件须核对。 | <a href="https://www.gutenberg.org/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **ChatGPT Free** (`FR-043`) | 免费AI资源 | 官方支持的网页及应用 | 免费基础计划。 | 可用于对话、写作、学习及资料处理，具体功能受免费计划限制。 | 免费计划不是无限模型额度、免费API或所有功能；地区与账号资格按官方政策。 | <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Claude Free** (`FR-044`) | 免费AI资源 | 官方支持的网页及应用 | 免费基础计划。 | 用于对话、文本分析和写作等，官方提供零价基础计划。 | 有使用限制；API、付费功能与地区支持分别核验，不公布未经确认的模型额度。 | <a href="https://claude.ai/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Gemini** (`FR-045`) | 免费AI资源 | 官方支持的网页及应用 | 免费基础入口候选。 | Google的AI助手，可用于问答、学习和创作等任务。 | 本轮入口仅返回登录界面；免费模型、功能、地区及账号要求须核实。 | <a href="https://gemini.google.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Perplexity** (`FR-046`) | 免费AI资源 | 官方支持的网页及应用 | 免费基础入口候选。 | 面向信息检索及问答的AI工具，适合研究来源引用。 | 本轮入口未返回可读完整正文；免费检索额度及高级功能条件待核实；引用仍可能错误。 | <a href="https://www.perplexity.ai/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **Ollama** (`FR-047`) | 免费AI资源 | 官方支持的计算机系统 | 本地工具与可选云服务。 | 用于本地运行支持的AI模型，并提供相关云端产品。 | 本地运行需硬件、磁盘和电力；模型有独立许可证，云端功能不默认免费。 | <a href="https://ollama.com/" target="_blank" rel="noopener noreferrer">官方入口</a> |
| **LM Studio** (`FR-048`) | 免费AI资源 | 官方支持的计算机系统 | 本地工具免费条件待核验。 | 提供本地模型相关的桌面使用体验，适合研究图形化本地AI工作流。 | 现有产品包含其他工作及代码功能；免费条件、商用许可、云端功能与硬件要求需重新核验。 | <a href="https://lmstudio.ai/" target="_blank" rel="noopener noreferrer">官方入口</a> |

## 四、常见问题解答

<FaqList />

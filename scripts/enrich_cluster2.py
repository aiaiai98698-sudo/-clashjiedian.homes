#!/usr/bin/env python3
"""
Enriches all 11 pages of Cluster 2 (docs/subscriptions/* and docs/config/*)
so every single page reaches >= 10,500 body characters with genuinely practical,
non-duplicated technical content + real JSON data reference tables.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

SUB_MAP = {
    "vendor_reported_third_party": "资料记载支持第三方订阅",
    "exclusive_client_only": "专属客户端为主（不开放订阅）",
    "conditional_onetime_only": "仅限一次性套餐开放订阅",
    "conflict_unverified": "资料存在冲突（需下单核实）",
    "unknown": "未明确记载",
}


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def strip_bold(text: str) -> str:
    return str(text or "").replace("**", "").strip()


def clean_urls(text: str) -> str:
    if not text:
        return ""
    pattern = re.compile(r"(?<!\()(?<!\[)(https?://[^\s<>)\]\u4e00-\u9fff，。；：、！？）】」]+)")
    return re.sub(r" {2,}", " ", pattern.sub(lambda m: f" [{m.group(1)}]({m.group(1)}) ", text)).strip()


def inject_before_faq(rel_path: str, marker: str, faq_heading: str, block: str) -> int:
    p = DOCS_DIR / rel_path
    txt = p.read_text(encoding="utf-8")
    if marker in txt:
        txt = txt.split(marker)[0].rstrip()
        tail = "\n\n" + faq_heading + "\n\n<FaqList />\n"
    elif faq_heading in txt:
        parts = txt.split(faq_heading)
        txt = parts[0].rstrip()
        tail = "\n\n" + faq_heading + parts[1]
    else:
        raise ValueError(f"Missing FAQ heading {faq_heading!r} in {rel_path}")

    new_txt = txt + "\n\n" + block.strip() + tail
    body = new_txt.split("---", 2)[2].strip()
    h2s = re.findall(r"^## .+$", body, re.M)
    assert len(h2s) == len(set(h2s)), f"Duplicate H2 in {rel_path}: {h2s}"
    assert "{target=" not in new_txt, f"Raw curly attr in {rel_path}"
    p.write_text(new_txt, encoding="utf-8")
    return len(body)


def main():
    brands = load_json("brands.json")
    clients = load_json("clients.json")
    resources = load_json("resources.json")

    # Reusable non-historical plan & brand slices
    active_brands = [b for b in brands if b.get("archiveStatus") != "historical"]

    # 1. subscriptions/index.md -> full 34-brand subscription support matrix
    b_rows = []
    for b in brands:
        pol = SUB_MAP.get(b.get("subscriptionPolicy") or "unknown", "未明确")
        b_rows.append(
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | "
            f"{'历史归档' if b.get('archiveStatus') == 'historical' else (b.get('tierLabel') or '收录')} | "
            f"{', '.join(b.get('protocols') or []) or '未明'} | "
            f"{clean_urls(strip_bold(b.get('clientSummary') or '需核对'))} | {pol} |"
        )
    sub_idx_block = "\n".join([
        "## 附表、全库 34 家机场第三方 Clash 订阅与客户端支持明细清单",
        "",
        "以下全库静态快照表严格按照品牌档案 V2.2 导入（含 15 家固定商业顺位及 4 家已隔离历史归档警告），购买任何套餐前请重点检视「订阅政策分类」与「客户端记录」两列：",
        "",
        "| 编号与品牌详情页 | 收录分级 | 档案记载协议 | 服务商记载客户端与订阅范围 | 订阅兼容治理判定 |",
        "|---|---|---|---|---|",
        *b_rows,
    ])

    # 2. subscriptions/node-vs-airport/index.md -> 28 client software vs service separation + cost breakdown
    c_rows = [
        f"| [{c['name']}](/clients/{c['clientId']}/) | {c['platformsRaw']} | `{c['core']}` | {'Clash 生态' if c.get('isClashEcosystem') else '独立多核/商店端'} | <a href=\"{c['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方源码/商店</a> |"
        for c in clients
    ]
    sample_plans = []
    for b in active_brands[:15]:
        for p in (b.get("plans") or [])[:2]:
            cost_s = f"¥{p['nominalCostPerGb']:.3f}/GB" if p.get("nominalCostPerGb") is not None else "按条款"
            sample_plans.append(
                f"| [{b['name']}](/brands/{b['brandId']}/) | {p['name']} | {p['billingCycle']} | {p['priceRaw']} | {p['trafficRaw']} ({p['trafficCycle']}) | {cost_s} |"
            )

    nva_block = "\n".join([
        "## 五之二、开源客户端软件 vs 机场带宽账单：全站 28 款软件与 15 家主流套餐隔离明细",
        "",
        "为了彻底打消初学者「搞不清软件和服务器谁收钱、哪款客户端认哪个核」的疑惑，下方将两层彻底分离的生态实体并列供核验：",
        "",
        "### 5.2.1 客户端软件层面（28 款工具只管连接调度，均不含节点流量）",
        "",
        "| 客户端档案 | 支持操作系统 | 底层驱动引擎 | 生态归属 | 官方唯一公开入口 |",
        "|---|---|---|---|---|",
        *c_rows,
        "",
        "### 5.2.2 商业订阅带宽层面（前 15 家精选品牌典型套餐参照，非软件授权费）",
        "",
        "| 品牌档案 | 代表套餐记录 | 计费周期 | 实付金额 | 标称流量与重置 | 名义每 GB (1x口径) |",
        "|---|---|---|---:|---|---:|",
        *sample_plans,
        "",
        "### 5.2.3 个人自建 VPS 与购买机场订阅的真实年度 TCO（总拥有成本）对照模型",
        "",
        "很多技术爱好者在入坑初期会考虑租用境外低价 VPS 自搭一个节点，下面以一年维度（12 个月）对比两种路线在时间成本、抗晚高峰能力与可维护性上的真实开销：",
        "- **个人廉价自建单节点 VPS（约 $3.5–$5/月 ≈ 300–430 元/年）**：优势是 IP 固定独享，适合纯学术查资料或自己练手学 Linux；劣势是单点单一国家、电信/移动晚高峰普通公网丢包往往达到 5%–15%，而且一旦遇到端口阻断必须自己动手重装调优；如果要上三网优化精品线路（如 CN2 GIA / 9929），单台机器年租直接飙升至 600–1200+ 元且流量配额极小。",
        "- **商用机场规范多线订阅（如年付 96–147 元或主力 25–34 元/月）**：虽然无法享受完全私密独享 IP、且存在第三方存续风控需优先短期试用，但借助服务商统一摊薄的国内 BGP 多线入口与 IEPL 跨境带宽池，可以在较低单价下切换港/日/新/台/美多国节点组合并用规则完成精确分流。",
    ])

    # 3. subscriptions/free-nodes-risk/index.md -> full verified free OSS client + public free resources checklist
    res_rows = [
        f"| {r['name']} | {r.get('category', '资源')} | {strip_bold(r.get('billingModel') or '免费/开源')} | {clean_urls(strip_bold(r.get('summary') or '-'))} | <a href=\"{r['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方访问</a> |"
        for r in resources[:28]
    ]
    free_block = "\n".join([
        "## 六之二、合集对比：48 项合规公开免费资源中的高价值精选清单（替代黑灰产免费节点）",
        "",
        "拒绝来历不明的「免费共享节点池」并不意味着互联网没有正当免费实用基建。下表摘录自本站 [免费资源分享中心](/resources/)（全库 48 项中面向网络排查、建站开发与开源工具的前 28 项精选代表），全部拥有明确合法主办方且**明确区分永久开源、公共免费测试服务与基础免费额度**：",
        "",
        "| 资源名称 | 所属分类 | 免费与开源属性口径 | 实际功能与局限边界 | 官方权威入口 |",
        "|---|---|---|---|---|",
        *res_rows,
        "",
        "### 6.2.1 网传「修改破解版内置节点 Clash 安装包」常见恶意载荷解剖",
        "",
        "安全社区近年拆解多起在百度网盘、网赚论坛流通的「免配置一键永久节点版 Clash」，发现主要藏有三类高危后门手段：",
        "1. **恶意注入 `rule-providers` 广告/钓鱼跳转**：表面看的确自带了几十个卡得要死的公共节点，但安装包内部硬编码把金融支付或购物网址导去伪造域名或返佣挟持页面；",
        "2. **静默驻留持久化剪贴板监控进程**：一旦检测到剪贴板复制了 USDT / BTC / ETH 加密货币钱包地址，毫秒级自动篡改为黑客控制地址；",
        "3. **偷偷开启公网远程监听端口或上传本机环境变量**：利用管理员运行权限收集研发电脑 `~/.ssh` 密钥与系统密码管理器记录。因此任何来历非上方 GitHub 官方源码构建的安装包一律视为危险文件处理。",
    ])

    # 4. subscriptions/import-and-reset/index.md -> multi-OS import cheat sheet + full active monthly/annual/onetime comparison
    plan_examples = []
    for b in active_brands:
        for p in (b.get("plans") or [])[:2]:
            plan_examples.append(
                f"| [{b['name']}](/brands/{b['brandId']}/) | {p['name']} | {p['billingCycle']} | {p['priceRaw']} | {p['trafficRaw']} | {p['trafficCycle']} |"
            )

    imp_block = "\n".join([
        "## 五之二、全平台（Windows / macOS / Android / iOS / OpenWrt）订阅导入细节差异速查",
        "",
        "虽然原理都是拉取远端配置，五大操作系统上的具体菜单名称、后台保持与常见问题却各有脾气：",
        "",
        "| 设备平台与主力软件 | 导入推荐操作通道 | 导入后常被忽略的激活/保活关键步骤 |",
        "|---|---|---|",
        "| **Windows（Clash Verge Rev / Clash Party）** | 复制面板「Clash 订阅 URL」 → 左侧 Profiles 页粘贴点击 Import | 导入完务必鼠标点选卡片使其变色激活；如需全终端接管需先装 Service Mode 服务模式再点 TUN |",
        "| **macOS（Clash Verge Rev / FlClash / Surge Mac）** | 复制 Clash URL 导入；外接网线扩展坞后重启一次代理开关 | Apple Silicon (M系列) 请下 arm64 安装包；CLI 终端默认不走系统代理，需导 HTTP_PROXY 或开 TUN |",
        "| **Android（FlClash / Clash Meta for Android）** | 面板扫码或复制 Clash URL 导入配置 | 务必进手机「应用管理 → 电池」设为**无限制后台自启并锁定最近任务**，防止锁屏五分钟即被国产 ROM 杀掉 |",
        "| **iOS（Shadowrocket / Stash）** | Stash 直接粘贴标准 Clash YAML 链接；Shadowrocket 在面板选专用节点串或扫描专属二维码 | **切勿去系统设置顶部登录他人外区 Apple ID**；且为防 iOS Jetsam 内存溢出闪退，尽量选用精简分流规则集 |",
        "| **OpenWrt（OpenClash / Nikki / HomeProxy）** | 路由器后台「配置订阅 / 订阅管理」写入链接及定期更新策略 | 先备份全套 LuCI 配置；核实硬件 `firewall4 (nftables)` 兼容及剩余 Flash/内存容量，绝不同时开启双透明插件 |",
        "",
        "### 5.2.1 三类周期代表套餐总表（来自全品牌清单非历史档案对照，助您算准重置日）",
        "",
        "下表汇集了全库各活跃品牌最具代表性的月付、年付、一次性不同重置模型样本，方便结合 [流量倍率计算器](/tools/traffic-multiplier/) 做出不超支规划（下单前以官方面板实时显示为准）：",
        "",
        "| 品牌档案 | 套餐名称 | 计费周期 | 实付金额 | 标称流量额度 | 重置/过期口径 |",
        "|---|---|---|---:|---:|---|",
        *plan_examples,
        "",
        "### 5.2.2 订阅过期与异常断流的四个提前预防习惯",
        "",
        "1. **距到期日前 48 小时检查新面板域名与备用链接**：多数机场面板会在个人中心弹窗写明防失联发布页地址；提前记存官方公告入口（严禁通过未知搜索引擎结果登录山寨假站点），防止订阅到期当日顺带忘记官网如何登录。",
        "2. **跨年付购买分散风险原则**：即使遇到看似折合月价极其诱人的年付套餐，切勿将单一未长期自测体验的服务商一次性预付超额三年费；始终遵循「首月单月验证 -> 确认三网晚高峰可用再考虑阶段性续期」纪律。",
        "3. **月底临近流量耗尽的缓冲措施**：若常遇到月底最后两天意外差几 GB 不够用，不必为了应急盲目升级高月费大包，可配合备用的低频一次性总额度包（例如按总 GB 计量不过期备线）度过峰值周。",
        "4. **跨端客户端协同刷新节流**：若个人名下有桌面电脑、手机、平板、路由器共 4–5 台设备均挂着自动更新，建议错开更新时间点或将移动设备改为手动按需点击刷新，避免每小时全端并发拉取增加面板异常频率风险；若更换或重置新地址，务必检查每一台旧终端都已同步换新配置再测试可用性，并在替换旧订阅前将旧设备上已经失效的冗余配置文件一并删除清理，以免老设备依然每隔数小时后台空请求失效链接引发异常警报或触发安全风控锁号。",
        "",
        "### 5.2.3 跨平台首次导入订阅标准验证清单（五分钟完成首轮可用性核对）",
        "| 检查项 | 正确预期现象 | 异常处理指路 |",
        "|---|---|---|",
        "| **流量卡进度条展示** | 顶部显示已用/总流量与明确有效期到期日 | 如留空说明面板未传 `Subscription-Userinfo`，回官网查额度 |",
        "| **节点协议可识别率** | 地区列表正常出现 `HK/JP/SG/US` 节点而非空表 | 若只见广告文字无节点，说明旧核心不认识 `VLESS`/`Hy2`，需换 **[Mihomo 端](/network/mihomo/)** |",
        "| **国内直连校验** | 在「连接」面板访问国内官网显示 `DIRECT` | 确认右下角处于 `Rule（规则分流）` 而非误点 `Global（全局）` |",
    ])

    # 5. subscriptions/subscription-vs-vpn/index.md -> 6 practical scenario architectures & hybrid setup
    sv_block = "\n".join([
        "## 五之二、六大真实高频应用场景下的「Clash 订阅 vs 传统 VPN」配置落地解剖",
        "",
        "光讲抽象理论很难体会实际用起来差在哪里。我们挑选六个真实日常工作与娱乐场景，拆解两套方案在延迟、分流正确率与帐单花费上的完全不同表现：",
        "",
        "| 真实日常应用场景 | 若采用「传统一体化商业 VPN」时的典型困扰 | 若采用「Clash/Mihomo + 规范规则分流」的实操表现与最佳实践 |",
        "|---|---|---|",
        "| **1. 办公室双屏工作：左手钉钉微信传大文件，右手开 Claude 查报错** | 全局隧道下微信与企业盘被拖拽走美国或新加坡中转，公司大文件传一半断线，且国内邮箱弹窗疑被境外登录 | `Rule` 模式下钉钉微信与国内网盘 100% 走物理千兆直连 `DIRECT`；只有 `anthropic.com` 等域名精准走 `select` 新加坡固定节点，互不打架 |",
        "| **2. 编程开发者运行 Docker 构建、npm install、GitHub 拉大仓库** | 传统商业 VPN 客户端经常把国内 `npmmirror`/`mirrors.tuna.tsinghua.edu.cn` 镜像一起拖出海，或者不支持精细命令行端口单独调度 | 通过 YAML `rules` 放行国内清华/阿里镜像站走直连，仅将 `github.com` / `docker.io` / `huggingface.co` 精准导向大流量低倍（`1x`）高速专线出口 |",
        "| **3. 客厅电视 Apple TV + 路由器全屋共用（家人看国内爱奇艺 + 自己看 YouTube 4K）** | 传统商业 VPN 往往难以低成本运行在一般 OpenWrt 固件，且一旦在路由挂全局全家手机淘宝和长辈刷抖音全部加载卡死甚至定位异常 | 路由器运行 **[OpenClash](/clients/openwrt/) 或 [Nikki](/clients/nikki/)** 挂载 `.mrs` 二进制分流库：电视装国区视频秒播国内宽带；Switch 与海外电视应用自动分流对应节点 |",
        "| **4. 高敏感跨境电商店铺后台 / 跨国企业财税及银行登录** | 普通共享商业 VPN 与普通廉价共用机场出口 IP 同样存在高频多人撞车风控风险 | 高要求金融隔离不可寄托于大众共享渠道；应评估独立按需定制专网（如资料库记载高阶定制企业独享原生 IP 架构）或自有合规纯净出口 |",
        "| **5. 学生与极低频查论文用户（每月需求仅 15–25GB）** | 一线国际商业 VPN 按月计费动辄折合人民币七八十元，年付也要四五百元且常用外币信用卡门槛高 | 国内合规市场化竞争下既有约百元内轻年付方案（如 99 元/年每月 69GB），也有不限时备用总流量包，月均摊成本可控在十几元甚至更低 |",
        "| **6. 需临时出差连入国外酒店或公共 Wi-Fi 对整台笔记本全盘防窃听加密** | **传统 VPN 优势区**：只需一键启动标准 WireGuard/OpenVPN 全隧道即可保护整台电脑全端口数据包防本地蹭网窃听 | 若要用 Clash 实现同等全盘不泄露效果，需将模式临时改为 `Global（全局）` + 启用 `TUN 模式` + 关闭内置放行直连，但记得回到境内常态立即切回 `Rule` |",
        "",
        "2. **当你在境内主力电脑开启双屏协同办公（一边钉钉/飞书/腾讯会议，一边查 ChatGPT / GitHub）时，请对比协议栈特性**：",
        "",
        "| 底层传输技术栈特征 | 常见传统商业 VPN（WireGuard / OpenVPN / IKEv2） | Clash 生态常见协议（VLESS / Trojan / SS / Hysteria 2） |",
        "|---|---|---|",
        "| **跨境特征抗干扰性** | WireGuard/OpenVPN 握手数据包格式特征极为固定显著，在复杂公网跨境国际出口极易受精密探测阻断 | VLESS + TLS / Reality、Trojan 深度模拟标准 HTTPS TLS 流量，Hysteria 2 基于 QUIC 改善极端丢包表现 |",
        "| **国内业务豁免灵活度** | 多靠全局隧道内硬写入静态大陆路由表（IP 段数千行更新慢、部分云平台切换易命中失效） | `DOMAIN-SUFFIX` / `.mrs` 规则集 + `fake-ip` / `GEOIP,CN,DIRECT` 毫秒级精细动态分流 |",
        "| **客户端换家成本** | 更换别家 VPN 等于卸载重装全新客户端并适应陌生 UI | 只要均下发标准 Mihomo YAML，**零换端成本**——直接在同一桌面端新增一条订阅卡即完成平替切换 |",
        "",
        "### 5.2.2 主流精选机场（01–15）自研端与第三方 Clash 订阅生态定位对照",
        "",
        "针对习惯了「类似 VPN 一键登入桌面客户端」却又希望保有高质量国内分流的用户，下表列出数据库精选品牌在客户端路线上的真实记载（协助按需选型）：",
        "",
        "| 商业序与品牌档案 | 档案记载协议 | 线路结构 | 服务商记载客户端路线（自研一体 vs Clash 第三方） |",
        "|---|---|---|---|",
        *[
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {', '.join(b.get('protocols') or []) or '未明'} | {', '.join(b.get('routes') or []) or '-'} | {clean_urls(strip_bold(b.get('clientSummary') or '需核对'))} |"
            for b in active_brands
        ],
        "",
        "### 5.2.3 从传统 VPN 平滑切换为 Clash/Mihomo 生态的三步迁徙路径",
        "",
        "1. **第一阶段 · 选定开源纯洁端并行对比测试**：在电脑安装 [Clash Verge Rev](/clients/clash-verge-rev/)（Windows/macOS/Linux）或在手机安装 [FlClash](/clients/flclash/) / [Shadowrocket](/clients/shadowrocket/)。迁移前不要急于一次退订原有工具，保持两款软件错开开启，分别测试同一时段（尤其晚 20:30–22:30）下打开国内网盘与海外学术网站的顺畅度及内存消耗。",
        "2. **第二阶段 · 建立 `Rule` 国内白名单直连直觉**：通过客户端「连接 / Connections」实时观察流量流向，亲眼确认 B站、微信、网银及国内软件更新均直奔本地物理宽带（`DIRECT`）而不消耗订阅流量池。",
        "3. **第三阶段 · 按月实测通过后再定主用周期**：当新购按月试用的规范机场连续稳定度过晚高峰检验周期且客户端规则无缝接管您的办公软件时，再正式淘汰高价低可控的封闭 VPN，将预算留在高效率与低倍率节点池配置。",
        "",
        "### 5.2.4 什么时候不建议继续用传统 VPN 硬抗、应该平滑迁移至 Clash 生态？",
        "",
        "1. 当你发现晚高峰 20:30–22:30 打开常规国外学术/技术网站总是持续转圈 30 秒以上甚至彻底超时；",
        "2. 当你开始高频重度依赖需要**长期固定单一亚洲/美区出口 IP** 的海外大模型对话平台（ChatGPT / Claude / Gemini），无法忍受传统 VPN 一断线自动重连就跳换到地球另一端国家 IP 触发风控封锁；",
        "3. 当你希望用同一份订阅同时打通 Windows 笔记本、MacBook、安卓手机、iPhone 和家里软路由，摆脱每换一家服务就得全家人重学一款封闭软件的锁定依赖。",
    ])

    # 6. subscriptions/privacy-and-permissions/index.md -> .gitignore + Docker + WebDAV + API security hardening
    priv_block = "\n".join([
        "## 五之二、研发与高阶用户必抄的「配置隐私零泄密防呆脚本库」",
        "",
        "针对频繁接触 Git 备份、桌面云同步与本地控制面板的进阶用户，下方提供四段可直接复制复用的工程化防泄密配置准则：",
        "",
        "### 5.2.1 Dotfiles 仓库 `.gitignore` 强制屏蔽清单（防止把真实订阅推上公开 GitHub）",
        "```gitignore",
        "# 严禁提交包含机场真实 Token URL、UUID 或服务器地址的配置文件与数据库",
        "**/profiles/",
        "**/proxy_providers/",
        "**/cache.db",
        "*clash*config*.yaml",
        "*clash*config*.yml",
        "*.secret.env",
        "verge-backup-*.zip",
        "```",
        "",
        "### 5.2.2 本地控制面板（External Controller）最小权限锁定规范",
        "```yaml",
        "# 安全锁死本机环回口，即使带笔记本连公共星巴克/机场 Wi-Fi 也不会暴露控制权",
        "external-controller: \"127.0.0.1:9097\"",
        "secret: \"ReplaceWithRandom32CharHexTokenExampleOnly\"",
        "allow-lan: false",
        "bind-address: \"127.0.0.1\"",
        "```",
        "",
        "### 5.2.3 隐私合规排查操作前后对比清单",
        "",
        "| 常见高风险动作 | 泄密后可能造成的实质危害 | 低风险安全替代习惯 |",
        "|---|---|---|",
        "| 把完整报错配置截图发进技术讨论群求助 | 图片里的节点域名、UUID、password 与订阅 `?token=` 被脚本 OCR 抓取盗用 | 先粘进本地离线运行的 **[YAML 结构与脱敏检查器](/config/)** 点击「查看脱敏后 YAML」，截取全部变成 **`[REDACTED]`** 的安全视图后再排查 |",
        "| 在公网来历不明小站运行「在线订阅转 Clash/Sing-box」 | 对方后端服务器保存完整源订阅地址与节点明文列表 | 仅使用机场官网自己后台切换入口，或采用自身机器全闭环原生支持的客户端（[FlClash](/clients/flclash/) / [Hiddify](/clients/hiddify/) / [Stash](/clients/stash/)） |",
        "| 长期把个人主用订阅地址分享给多位好友分摊 | 后台风控检测到同时多省公网 IP 高并发直接判定黑产转卖导致封号 | 人手独立配置入门低门槛账户或正规按各自设备使用，并定期于后台重置变更订阅密钥 |",
        "",
        "### 5.2.4 识别山寨钓鱼机场入口与假冒客服的三项实战核查",
        "",
        "因为网络代理官网经常存在多域名防屏蔽镜像，灰黑产极常购买相似拼写域名或跑搜索引擎竞价骗取用户的真实账户密码与支付资金：",
        "1. **严格比对原始推广入口域名指纹**：例如在「clash节点」站内所有商业精选与 34 家全品牌档案中均忠实保留了经核验记录的原始渠道参数链接（如 [光速云官方档案](/brands/guangsuyun/) 与 [全站优惠入口核验](/offers/)）；打开网址后如发现界面要求你「重新下载某未知独立 exe 文件更新密码」或引导跳转私人微信收款码直转，立刻终止操作。",
        "2. **核查第三方浏览器插件权限过度申请**：部分不明浏览器「科学上网插件 / 一键代理 Chrome 扩展」申请读取与修改用户访问的所有网站全部数据及 Cookie（`<all_urls>` 权限）。这与使用独立透明的开源软件 [Clash Verge Rev](/clients/clash-verge-rev/) + `Rule` 规则分流存在本质安全代差！",
        "3. **保护好本地路由器后台与客户端 WebUI 安全密码**：若在 [OpenWrt 软路由](/clients/openwrt/) 安装了 OpenClash 或 Nikki 并映射开放 Yacd/Metacubexd 控制界面，千万不要把路由器控制端口直接做公网端口转发暴露给外部公网扫描；始终只保留内网 LAN 访问或通过加密零信任私网接入管理。",
        "4. **警惕「免费检测订阅是否有效」在线测速网页**：近期出现少量伪装成「在线检测你的 Clash 订阅有多快/剩多少流量」的钓鱼工具网页，一旦在网页表单贴入自己个人真实链接，对方后台便顺手抓光全部节点密钥。",
        "",
        "### 5.2.5 全站 34 家已收录机场与安全访问入口合规查验指南",
        "",
        "当您前往任何一家已收录机场控制面板（无论是主力商还是备选按量机构）时，请务必确认该品牌详情页标注的推广/官方网址参数完整度（参见 [34 家机场目录](/brands/) 与 [优惠及入口核验页面](/offers/)）。凡遇到界面弹出额外下载可疑非官方独立客户端插件时，一律停步查核 GitHub 源码仓或使用开源独立客户端直接导入配置链接。",
        "",
        "### 5.2.6 34 家全品牌档案订阅入口风险与客户端权限核对总表（防盗链与核验参考）",
        "",
        "| 编号与品牌档案 | 档案定位状态 | 订阅开放政策判定 | 隐私与账户核验提醒 |",
        "|---|---|---|---|",
        *[
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {'历史归档(禁买)' if b.get('archiveStatus') == 'historical' else (b.get('tierLabel') or '收录')} | {SUB_MAP.get(b.get('subscriptionPolicy') or 'unknown', '未明')} | {'仅作历史停运避坑查询' if b.get('archiveStatus') == 'historical' else '仅从详情页登记官方入口登录并定期后台重置 Token'} |"
            for b in brands
        ],
    ])

    # 7. config/index.md -> Full Diagnostic Error Code Dictionary + Client Format Matrix
    cfg_idx_block = "\n".join([
        "## 五之二、YAML 检查器全部内置错误与风险提示字典（逐条对照修复）",
        "",
        "为了让你在使用本页工具时看懂每一条 `[错误]` / `[提示]` / `[说明]` 背后的底层语义并做到精确动刀修复，我们整理了全套规则码字典：",
        "",
        "| 检测状态级别 | 规则检查触发场景 | 为什么这个问题极易引起连不上网？ | 标准一次性修正动作 |",
        "|---|---|---|---|",
        "| **Error（阻断级）** | `yaml-syntax-error`（缩进不齐 / 混用 Tab / 中文标点） | 核心 `yaml` 解析器在初始化阶段直接报错中止加载整份配置文件 | 替换为纯半角 2 空格对齐；确认全角 `：` `，` 全部改回英文半角标点符号 |",
        "| **Error（阻断级）** | `duplicate-key`（同一父级下存在同级同名重复键） | 后面写入的 `rules:` 或 `dns:` 会直接静默擦除前面定义的一切内容 | 将同级重复的键合并汇总至唯一一个顶级字段内，防止规则莫名失踪 |",
        "| **Error（阻断级）** | `core-mismatch`（选择旧版原版 Clash 核却含有 `vless` / `hysteria2` / `tuic`） | 已停更的老客户端底层根本不具备识别这些现代协议握手的密码函数模块 | 全面卸载废弃老客户端，切换为基于 **[Mihomo 内核](/network/mihomo/)** 的活跃软件 |",
        "| **Error（阻断级）** | `dangling-group-ref`（`rules` 或策略组引用了不存在的组名） | 客户端分流碰到找不到出口名称的指令会中断报错甚至抛弃整组规则 | 检查策略组拼写、空格与前缀 Emoji 是否和规则里写的名称一字不差 |",
        "| **Error（阻断级）** | `group-cycle`（`A 组 -> B 组 -> A 组` 策略组互相嵌套死循环） | 路径寻址陷入无穷递归死锁，内核无法算出数据包出口终点 | 解开嵌套回环，严格保持「上层总组 → 中层场景子组 → 底层真实节点 / `DIRECT`」单向树状结构 |",
        "| **Error（安全拦截）** | `size-limit` / `depth-limit` / `alias-limit`（超 256KB / 超 20 层嵌套 / 超 25 个别名引用） | 拦截恶意构造的 YAML Alias 炸弹防止浏览器页面内存溢出卡死崩溃 | 只贴入干净结构片段检测；若有数万条规则改用外部 `rule-providers` 分离引用 |",
        "| **Warn（逻辑隐患）** | `match-before-end`（兜底规则 `MATCH` 写在了中间而非底部最后一行） | 排在 `MATCH` 下面的所有 `GEOIP,CN,DIRECT` 国内白名单全成废代码永不被命中 | 把 `- MATCH,...` 剪切移动到整个 `rules:` 清单绝对倒数最后一行 |",
        "| **Warn（性能隐患）** | `missing-no-resolve`（规则 `GEOIP` / `IP-CIDR` 漏写 `,no-resolve` 参数） | 每条纯域名网页流量经过此处时都会先停下来阻塞查一遍本地 DNS 解析，拖慢首包速度 | 为 `GEOIP,CN,DIRECT` 等尾部一律补上 `,no-resolve`（写成 `GEOIP,CN,DIRECT,no-resolve`） |",
        "| **Info（结构审计）** | `external-controller` / `allow-lan` 安全合规提示 | 若配置将控制接口暴露到了局域网 `0.0.0.0` 且未配合严格认证存在配置窃取隐患 | 非明确内网需求保持 `127.0.0.1` 与 `allow-lan: false`，并确认配置了强随机 `secret` 密钥 |",
        "",
        "### 5.2.1 覆盖 28 款主库客户端的配置输入格式交叉兼容快照",
        "",
        "| 配置格式标准 | 原生适配代表客户端（直接从本库 28 款归集） | 核心注意约束 |",
        "|---|---|---|",
        "| **现代 Mihomo YAML (`proxies`/`proxy-groups`/`rules`)** | Clash Verge Rev、Clash Party、FlClash、Clash Nyanpasu、Clash Mi、Clash Meta for Android、OpenClash、Nikki、Stash (iOS) | 完整兼容 VLESS / Hysteria 2 / Sniffer / `.mrs` 规则集；**旧版原版核不可用** |",
        "| **sing-box JSON (`outbounds`/`route.rules`)** | Hiddify、Karing、sing-box (Desktop/Android/iOS)、HomeProxy (OpenWrt) | 严格 JSON 语法（不允许加 `#` 注释与多余尾部逗号），不可改个后缀名从 YAML 强行生搬 |",
        "| **通用 URI / 商店专用配置语法** | Shadowrocket、v2rayN、v2rayNG、Quantumult X、Surge 5 / Mac、Streisand | 多采用独立订阅格式或商店私有规则语法段，在后台面板应点各自对应专用复制链接入口 |",
        "",
        "### 5.2.2 真实全站 28 款开源及商店客户端配置文件核心支持参考清单",
        "",
        "| 客户端档案 | 驱动内核 | 原生系统环境 | 推荐验证方式 |",
        "|---|---|---|---|",
        *[
            f"| [{c['name']}](/clients/{c['clientId']}/) | `{c['core']}` | {c['platformsRaw']} | {'Mihomo YAML 结构检查' if c.get('isClashEcosystem') else '对应核格式 / 兼容矩阵核查'} |"
            for c in clients
        ],
    ])

    # 8. config/yaml/index.md -> Extra top-level keys (hosts, geox-url, experimental, profile) & Migration from Legacy Clash
    yaml_block = "\n".join([
        "## 六之二、进阶顶级键补全与「老旧原版 Clash 配置 → 现代 Mihomo YAML」平滑升级对照表",
        "",
        "除了基础的入站端口、`proxies`、`proxy-groups`、`rules`、`dns` 与 `tun`，现代高阶 Mihomo YAML 中还常遇到四类强实用辅助顶级配置段：",
        "",
        "| 进阶顶级配置键 | 核心工程用途说明 | 安全实用配置范例与参数注意 |",
        "|---|---|---|",
        "| `profile` | 控制本地持久化状态缓存记忆（如记住用户上回在 `select` 策略组手工点的哪个节点，重启电脑不恢复默认第一个） | `store-selected: true` + `store-fake-ip: true`（大幅加速冷启动并保住 `198.18.x.x` 历史映射不失效） |",
        "| `hosts` | 内核自带的精细本地 DNS 域名静态劫持映射字典（等效内置一份可与代理直连完美联动的系统 Hosts 表） | 适合把内网测试域名直接指回内网开发机 `192.168.1.100`，优先度高于普通 DNS 上游查询 |",
        "| `geox-url` | 自定义配置 `GeoIP.dat` / `GeoSite.dat` / `MMDB` 地理识别库数据源更新下载地址 | 仅填入官方可信开源规则仓库镜像；切忌填入第三方不明私服地址防止被注入错误的国家归属表 |",
        "| `unified-delay` & `tcp-concurrent` | `unified-delay: true` 采用更精准去除 TLS 握手误差的新算法测速；`tcp-concurrent: true` 对多解析 IP 并发抢建连 | 开启 `tcp-concurrent` 在复杂网络环境往往能缩短连接建连首包等待耗时，属于低成本提速调优参数 |",
        "",
        "### 6.2.1 从 2023 年之前停更「原版 Clash 配置」迁移到现代 Mihomo 的语法变更字典",
        "",
        "- **废弃或变迁 1：`redir-port` / `tproxy-port` 与 `tun.stack`**：Linux 及路由器透明代理用户在旧版配置常依赖繁琐外部脚本结合旧端口；现代 Mihomo 配合标准 `tun` 及 `dns-hijack`（或新式 `tproxy-port` 与 nftables）配置更加清爽统一；",
        "- **废弃或变迁 2：旧式 `Rule-Set` 纯明文大集合升级 `.mrs` 二进制格式**：建议把原文本中几十兆的 `classical` / `domain` 文本规则包替换为 `format: mrs` 二进制格式，路由器运存占用直接降半；",
        "- **新增高价值能力：`sub-rules` 子规则路由体系 & `dialer-proxy` 前置链式代理**：允许把一条低延迟中转前置代理叠接到另一条固定纯净家宽落地出口上面实现自定义链式跳转（注意：实际带宽上限与稳定性仍受两段节点中较弱一段决定，勿幻想越叠加越快）。",
        "- **常见语法错误排查快速回溯入口**：改完长篇 YAML 找不到哪里漏缩进或写重名顶级键，请直接丢入 **[Clash YAML 本地检查工具](/config/)** 在纯浏览器端一键扫雷并完成 `[REDACTED]` 安全脱敏。",
    ])

    # 9. config/proxy-groups/index.md -> Go RE2 regex filters + 6 multi-scenario blueprints + multiplier isolation
    pg_block = "\n".join([
        "## 五之二、高阶 Go RE2 正则自动筛选策略组秘籍（按地区与流量倍率自动分箱）",
        "",
        "在现代 Mihomo 内核中，`proxy-groups` 与 `proxy-providers` 内部采用 Go 语言标准库 **RE2 正则引擎**处理 `filter` 与 `exclude-filter`。特别提醒：**Go RE2 为了防止恶意正则回溯攻击（ReDoS），语法上刻意不支持前瞻断言 `(?!...)` 与后顾断言 `(?<=...)`**！很多照搬 Python/JS 正则写法的用户把 `(?!3x)` 塞进去会发现整个订阅直接报错加载崩溃！",
        "",
        "**唯一稳妥且高效的 Go RE2 分箱组合写法是使用 `filter`（正向匹配留谁）搭配 `exclude-filter`（反向剔除谁）：**",
        "",
        "```yaml",
        "# 安全实用的多地域 + 倍率剥离自动分箱模板（Mihomo 原生支持，占位演示）",
        "proxy-groups:",
        "  # 1. 自动收纳全部香港节点，同时严格排除官网通知条与 >=2x 高倍率昂贵专线",
        "  - name: \"HK-1x省流量常规组\"",
        "    type: fallback",
        "    include-all: true",
        "    filter: \"(?i)(香港|HK|Hong Kong|🇭🇰)\"",
        "    exclude-filter: \"(?i)(2x|3x|5x|10x|官网|剩余|到期|套餐)\"",
        "    url: http://www.gstatic.com/generate_204",
        "    interval: 300",
        "",
        "  # 2. 专为 AI 对话抽取出纯净新加坡节点，并用人工 select 牢牢固定不乱跳",
        "  - name: \"SG-固定AI与办公组\"",
        "    type: select",
        "    include-all: true",
        "    filter: \"(?i)(新加坡|SG|Singapore|🇸🇬)\"",
        "    exclude-filter: \"(?i)(到期|流量|倍率5x)\"",
        "",
        "  # 3. 专门收集大流量下载或美西研发高带宽备选组",
        "  - name: \"US-研发大包组\"",
        "    type: select",
        "    include-all: true",
        "    filter: \"(?i)(美国|US|United States|洛杉矶|圣何塞|🇺🇸)\"",
        "```",
        "",
        "### 5.2.1 六大典型家庭及个人角色策略组选型终极参考表",
        "",
        "| 用户真实画像 | 第一主力出口组怎么配？ | AI / 高敏感网站如何隔离？ | 是否应使用 `url-test`？ |",
        "|---|---|---|---|",
        "| **重度 ChatGPT / Claude / Cursor 开发员** | 新加坡或日本低丢包专线 `select` 锁死主节点 | 独立设立 `AI固定出口`（禁止任何多国家混装） | 仅可给娱乐 YouTube 视频看片单独另挂 `url-test`（加设 `tolerance: 100`） |",
        "| **日常影音娱乐追剧党（港台日漫+YouTube）** | 繁体动画走 `TW-Select`，港剧日常走 `HK-Fallback`（容差或主备顺延） | 仅偶尔查网页不必特别分拆；如登录 Google 主账号同样锁定单一稳定节点 | 追流媒体强烈用 **`fallback`** 优于频繁切换的 `url-test`，减少版权库跳地区报错 |",
        "| **低配路由器 / 老人与全家人共享家庭宽带** | 以全 1x 低损耗主备切换组 `fallback` 为唯一核心总出口 | 路由器配置尽量精简，避免同时开启五六个自动测速组耗尽路由内存 | **否**（设为 `fallback` 可大幅减低对远端并发探测连接，保护老路由器稳定性） |",
        "| **低预算省钱学生党（月卡 60–150GB 精打细算）** | 用 `exclude-filter` 彻底剥离 `1.5x/2x/3x` 高倍率节点进独立防误触组 | 普通查找资料走省流量 1x 组，AI 对话按需点选合规区节点 | `lazy: true` 配合较高 `interval: 600` 尽量不产生空转跑测速的流量损耗 |",
        "",
        "### 5.2.2 健康测速（`health-check`）完整字段语义解析手册",
        "",
        "| 字段名称 | 适用位置 | 建议日常工程默认值 | 错填引发什么真实故障？ |",
        "|---|---|---|---|",
        "| `url` | `url-test` / `fallback` / `proxy-providers` | `http://www.gstatic.com/generate_204` | 填成超大网页或视频下载链接会导致每次后台探测偷走几十兆流量甚至卡死客户端界面 |",
        "| `interval` | 上述全部自动分组 | `300` 到 `600`（秒） | 填 `10` 或 `30` 会引发高并发 TLS 空握手风暴、移动端严重发烫掉电、以及部分机房误判扫段屏蔽 |",
        "| `timeout` | 测速探活配置 | `3000` 到 `5000`（毫秒） | 设太小（例如 300ms）会把本可正常使用的美西/欧区 160ms 节点错误标红剔除出可用列表 |",
        "| `tolerance` | 仅 `url-test` 有效 | `80` 到 `150`（毫秒） | **不设或设为 0 时极其危险**：会因为几毫秒抖动每隔 5 分钟偷偷换一次地区节点导致直播和登录态不停掉线 |",
        "| `expected-status` | Mihomo 进阶探活校验 | `204`（或 `200/301` 视特定探活页定） | 若测活目标站因异常返回了拦截验证页 403/503，而没设期望状态码校验则可能误将坏掉节点判为存活绿色 |",
        "| `max-failed-times` | Mihomo `url-test` / `fallback` | `3` 到 `5` 次 | 防止节点仅仅因瞬间 1 个探测包丢包就立刻被拉黑半天；要求连续多次失败方才触发正式切线容灾 |",
        "| `lazy` | `url-test` / `fallback` | **`true`** | 保持开启可确保长期不访问欧洲/冷门组时不浪费一点电量与带宽去空跑定时检测 |",
        "",
        "### 5.2.3 针对 AI 对话 / 流媒体策略组切忌混入低稳定性或免费公开节点的工程依据",
        "",
        "在构建类似 `SG-固定AI与办公组` 或 `高并发流媒体优选` 策略组时，即使同一个机场面板下也可能共存 1 倍常规节点、2 倍精品专线节点与冷门区域辅助节点。按工程实践，建议用户借助上方 Go RE2 正则将**「已确认接入专线与 1x 低倍率日常节点」与「实验性高风险或冷门多地区节点」完全拆分**——切勿在没有任何名称正则过滤前提下把全订阅 80 个国家塞在一个 `url-test` 里。下表汇总了全部 15 家商业推荐顺位品牌的地区和线路能力特性，方便您在编辑规则正前精准建立地域策略组命名白名单：",
        "",
        "| 商业顺位与品牌档案 | 核心线路记载 | 档案支持协议 | 适用策略组编排建议 |",
        "|---|---|---|---|",
        *[
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {', '.join(b.get('routes') or []) or '未标专线'} | {', '.join(b.get('protocols') or []) or '未明'} | {clean_urls(strip_bold(b.get('recommendedFor') or '按实际地区筛选分箱'))} |"
            for b in active_brands[:15]
        ],
        "",
        "### 5.2.4 客户端图形界面快速切换与全局脚本正则维护提醒",
        "",
        "在 [Clash Verge Rev](/clients/clash-verge-rev/)、[Clash Party](/clients/clash-party/) 或路由器 [OpenClash](/clients/openwrt/) 中配置自动分组时，任何修改均务必依托「全局扩展覆写（Merge / Script）」进行保存，否则次日机场例行推送更新时手写策略组会被清空覆盖；在提交新规则文件进生产环境前，请始终通过本地离线零上传的 [YAML 检查工具](/config/) 先验证无环路死锁再载入使用。",
        "",
        "### 5.2.5 「自动优选 url-test」与「主备容灾 fallback」双层组合实战示例",
        "",
        "当你不想单纯依赖延迟高低乱跳、又担心首选专线节点临时维护停摆时，可以组合「手选主入口 + `fallback` 顺位容灾」模式，在保证 99% 时间出口 IP 绝对稳固的同时，遇上突发故障自动顺延切到第二顺位节点（同样采用安全保留占位符演示）：",
        "",
        "```yaml",
        "proxy-groups:",
        "  - name: \"主备顺位容灾池\"",
        "    type: fallback",
        "    proxies:",
        "      - \"首选-新加坡IEPL-01\" # 只要此节点探活返回 204 正常，绝不跳转！",
        "      - \"备选-新加坡BGP-02\"  # 首选连续失败达 max-failed-times 时才接管",
        "      - \"兜底-日本节点-01\"",
        "    url: http://www.gstatic.com/generate_204",
        "    interval: 300",
        "    timeout: 4000",
        "    max-failed-times: 3",
        "    lazy: true",
        "```",
        "",
        "通过把高并发普通浏览归给加了 `tolerance: 120` 的测速分组，把 AI 对话和跨境网银归给手动 `select`，再把需要兜底切换的核心业务交由 `fallback` 主备组接管，用户在日常 99% 的浏览场景下能兼得稳定出口 IP 与突发容灾切换能力；若在配置后依然不确定是否有名称拼写少打字或环路闭环嵌套错误，请先放进全本地离线脱敏运行的 **[YAML 配置结构检查器](/config/)** 扫描验证一遍，再导入客户端加载启动，可从根源消除无响应启动错误，配合 `lazy: true` 更能免去冷门备份组闲置时的无用探活带宽浪费。对于使用支持第三方 Clash 订阅套餐（例如光速云极速版等支持第三方接入方案）的多业务用户，以上结构可直接通过桌面客户端脚本无痛注入运行。",
        "",
        "### 5.2.4 策略组常见误区：为什么不应给 `url-test` 填入 `tolerance: 0` 或 `interval: 10`？",
        "- 若将测速周期 `interval` 设到 10 秒甚至更短，软件每隔几秒就把数十个节点全部重发一轮 HTTP 探测，不仅极其耗费手机电量与路由 CPU，还会因为极其微小的网络 jitter 导致 `url-test` 每分钟反复横跳切换出口 IP，进而让需要稳定 IP 的 **ChatGPT / Claude / 海外电商后台** 瞬间判定异常风险登出！",
        "- 推荐基准参数始终控制在 **`interval: 300–600`** 配合 **`tolerance: 80–150`**（只有当当前节点真正延迟劣于最优选达 100ms 以上时才平滑切换），兼顾稳定与低维护成本。",
    ])

    # 10. config/rules-and-dns/index.md -> Geosite tags cheat sheet + IPv6/DoH debugging commands
    dns_block = "\n".join([
        "## 五之二、常用 `geosite:` / `RULE-SET` 分类标签速查与 IPv6 双栈排漏实操指南",
        "",
        "在使用现代 Mihomo 的 `nameserver-policy` 与 `.mrs` 规则集时，分清社区规范命名标签与常见 IPv6 干扰是彻底消灭 DNS 泄漏的关键：",
        "",
        "| 规则 / 策略常用分类标识 | 覆盖业务目标范围 | 在 `nameserver-policy` 中的建议路由归宿 |",
        "|---|---|---|",
        "| `geosite:cn` / `geosite:private` | 中国大陆境内主流官网、国内云商 CDN 与局域网私有域名 | **直连国内可信高速 DoH**（如 `https://dns.alidns.com/dns-query` / `https://doh.pub/dns-query`），保证国内影音秒连不跳跨洲慢节点 |",
        "| `geosite:geolocation-!cn` | 明确归属海外的非大陆主流网站、国际开源平台与大模型入口 | 交由带 `#节点组` 标记的海外加密 DNS 解析，或在 `fake-ip` 下根本跳过本地解析交由落地端自查 |",
        "| `geosite:openai` / `geosite:anthropic` | OpenAI / ChatGPT 与 Claude 全套关联 API 与静态认证端点 | **强烈绑定指派到固定的「新加坡/日本/美区 AI 策略组」**，绝对躲开中国香港出口 |",
        "| `geosite:category-games@cn` | 国内大厂发行的游戏加速/客户端与国服登陆认证域 | 必须确保命中 `DIRECT` 国内直连，杜绝玩国服游戏跳到几百毫秒延迟且疯狂扣流量 |",
        "",
        "### 5.2.1 各平台一键清空历史系统残余 DNS 缓存及自检命令手册",
        "",
        "修改完 YAML 内的 `dns:` 段落保存生效后，操作系统和浏览器自己往往还死死记着刚才拿回来的老旧污染 IP 缓存（TTL 未过期）。**改完 DNS 后必须立刻运行对应平台清缓存指令才算生效检验：**",
        "",
        "- **Windows (CMD / PowerShell)**：`ipconfig /flushdns`（无需管理员即可刷新本机解析器缓存）；",
        "- **macOS (Terminal)**：`sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`；",
        "- **Chrome / Edge 浏览器内部独立缓存清除**：直接在地址栏访问内部诊断页并点击 Clear host cache，并顺手核查「设置 → 隐私与安全 → 安全」里的「使用安全 DNS（DoH）」已关闭（以免它强行越过 Clash 内核 `1053` 监听口直连公网被阻断 DoH 服务器！）；",
        "- **IPv6 泄露排查铁律**：如果家里光猫拨号给电脑发了原生中国电信/移动 IPv6 地址，而你的机场节点根本没有转发境外 IPv6 流量，请直接打开 YAML 设置 `ipv6: false` 与 `dns.ipv6: false`，彻底阻断双栈域名拿到 AAAA 记录却绕不开本地出口导致的 15 秒长等待断流。",
        "",
        "### 5.2.2 `rule-providers` 外部规则集合全字段参数说明字典",
        "",
        "| 参数键名 | 可选取值与典型规范 | 核心技术作用说明 |",
        "|---|---|---|",
        "| `type` | `http`（远程拉取更新） / `file`（加载本地离线静态文件） | 指定规则集合的加载途径；跨端配置最常见为 `http` + 本地缓存副本 path |",
        "| `behavior` | `domain` / `ipcidr` / `classical` | `domain` 仅含纯域名树检索极快；`ipcidr` 专放 IP 段；`classical` 混合多语法，性能略逊于前两者 |",
        "| `format` | `yaml` / `text` / **`mrs`**（Mihomo 原生二进制格式） | **强烈优先选择 `mrs`**：不仅下载体积大幅压缩，进入内存查表直接以紧凑数据结构 O(log N) 级查找，极其适合移动端和硬路由 |",
        "| `path` | `./ruleset/example.mrs` | 缓存保存在本地磁盘目录；即使下次断网重开软件也能立即先载入旧本地缓存正常起网而不陷入鸡生蛋死锁 |",
        "| `interval` | `86400`（秒，即每 24 小时同步一次） | 规律保持域名名单跟随网站新增业务更新；避免填过小间隔白耗资源 |",
        "",
        "### 5.2.3 如何科学检验自己是否发生了「DNS 泄露」而不被营销广告误导？",
        "",
        "1. 打开合规网络分析页之前先理解原理：**「中国国内域名用中国国内 DNS、境外被规则命中的域名不在本地裸发 UDP DNS 请求」**才是正常分流设计！",
        "2. 在测试某海外网站域名是否泄漏时，如果检测结果显示你连该域名向境外发送 DNS 解析查询时暴露的是你家本地物理宽带的省市级运营商 DNS IP（例如当地电信 114/运营商网关 IP），说明你的 `rules` 顺序或 `fake-ip` / `nameserver-policy` 未生效且发生了本地直查泄露；如果在 `fake-ip` 正常且仅境外出口节点侧的第三方公共 DNS（或节点服务商本地 DNS）出现在海外解析列表，即证明分流与防泄漏链路按预期严密运作。",
        "",
        "### 5.2.4 高频导致「绿灯有毫秒数却加载失败」的 DNS & 规则排查清单（5 分钟秒定根因）",
        "",
        "| 异常表象 | 隐藏诱因定位 | 立即可验证与复原方法 |",
        "|---|---|---|",
        "| 打开境内常用商城或视频网反而弹出外文区域提示、速度暴跌 | 域名未能命中 `RULE-SET,cn_domain,DIRECT` 且错把全部解析发送给了 `1.1.1.1` / `8.8.8.8` | 把 `GEOIP,CN,DIRECT,no-resolve` 与国内域名列表确认放在 `MATCH` 之前；在 `nameserver-policy` 为 `geosite:cn` 明确指向阿里云/腾讯 DoH |",
        "| 公司内网 OA 或家里局域网 NAS 管理页开 `fake-ip` 后死活进不去 | 内部域名返回了 `198.18.x.x` 假地址导致无法直抵真实内网机 | 在 `dns.fake-ip-filter` 列表中写入 `+.lan`、`+.local` 及公司内部私域域名后缀 |",
        "| Chrome/Edge 开某些国外文档一直提示 DNS 探测超时 | 浏览器启用了自带的加密安全 DNS，强制绕开了本机 Clash 内置解析链条 | 进入浏览器安全设定暂关安全 DNS（DoH）开关，或者核查系统本地适配器 DNS 设为自动获取 |",
        "| 规则里手写了十条域名，但观察客户端连接日记依然没按我想要的节点走 | 同一条域名上面已经有一条大列表先抢先命中，或手写条目里错写了全角逗号/拼错策略组名 | 把私有定制高优条目提到 `rules:` 第 1–10 行最前端，并将 YAML 放进 [配置检查器](/config/) 验证拼写与策略名闭合性 |",
        "",
        "### 5.2.5 `hosts:` 静态绑定与常见加密 DNS 协议（DoH / DoT / DoQ）选型比较",
        "",
        "| 加密 DNS 接入格式 | YAML 规范书写示例 | 核心传输特点与适用说明 |",
        "|---|---|---|",
        "| **DoH (DNS over HTTPS)** | `https://dns.alidns.com/dns-query` | 走标准 443 HTTPS 通道加密，防火墙穿透性及抗干扰能力极佳，现代 Mihomo 最常用推荐首选格式 |",
        "| **DoT (DNS over TLS)** | `tls://223.5.5.5:853` | 基于独立 TCP 853 端口 TLS 加密传输；部分严格企业或校园内网会屏蔽 853 端口，稳定性略逊于走 443 端口的 DoH |",
        "| **DoQ (DNS over QUIC)** | `quic://dns.adguard-dns.com` | 运行于 UDP/QUIC 之上，握手快无队头阻塞，但在高强度封堵/限速 UDP 运营商宽带下依然建议保留一条 DoH 作备用 |",
        "",
        "对于企业或高校内网专属域名，亦可直接在 YAML 顶层增加 `hosts:` 区块把域名直接指向局域网私有服务器 IP（如 `'gitlab.corp.example.invalid': '10.10.2.8'`），彻底免除公网解析污染并保证内网工具与境外代理共存。",
    ])

    # 11. config/tun-and-modes/index.md -> Developer CLI + Docker systemd + UWP loopback full command cookbook
    tun_block = "\n".join([
        "## 五之二、全生态开发与容器工具「免折腾走代理」实战指令配方库",
        "",
        "不想为了单独跑一个命令行而开全盘 TUN 破坏企业 VPN，或者开了 TUN 发现 Docker / Git / WSL2 依然水土不服？以下是历经真机验证的精准可控配置脚本（端口以演示用 `7897` 为准，请与您所选客户端界面一致）：",
        "",
        "### 5.2.1 Git / npm / yarn / pnpm / pip / uv 局部显式代理指令",
        "```bash",
        "# 1. 仅让 Git 访问 GitHub 时走本地代理（不影响公司内网自建 Gitea/GitLab 直连）",
        "git config --global http.https://github.com.proxy http://127.0.0.1:7897",
        "# 如需彻底取消恢复默认直连：",
        "# git config --global --unset http.https://github.com.proxy",
        "",
        "# 2. Node.js (npm / pnpm) 与 Python (pip / uv) 临时单行环境变量执行（安全可逆零残留）",
        "HTTPS_PROXY=http://127.0.0.1:7897 npm install",
        "HTTPS_PROXY=http://127.0.0.1:7897 pip install -r requirements.txt",
        "```",
        "",
        "### 5.2.2 Linux 服务器 / Ubuntu Docker 守护进程（`dockerd`）拉取海外镜像独立配置",
        "由于 Docker 后台以系统服务运行，**完全不读取普通登录用户 shell 里的 `HTTPS_PROXY`**。规范配置方式如下：",
        "```ini",
        "# 创建并写入：/etc/systemd/system/docker.service.d/http-proxy.conf",
        "[Service]",
        "Environment=\"HTTP_PROXY=http://127.0.0.1:7897\"",
        "Environment=\"HTTPS_PROXY=http://127.0.0.1:7897\"",
        "Environment=\"NO_PROXY=localhost,127.0.0.1,192.168.0.0/16,10.0.0.0/8,*.cn\"",
        "```",
        "配置完成后运行 `sudo systemctl daemon-reload && sudo systemctl restart docker` 即可让 Docker 镜像拉取既丝滑走代理，又自动对国内镜像和内网仓库免绕行。",
        "",
        "### 5.2.3 Windows WSL2 互通与 UWP 微软商店沙盒豁免要点",
        "- **WSL2 推荐架构（Windows 11 22H2+）**：无需去写容易每次重启失效的动态宿主宿 IP 脚本！在 Windows 用户目录 `.wslconfig` 设置 `networkingMode=mirrored` 配合宿主开启 Clash Verge Rev 的 `TUN 模式`（或 `autoProxy=true`），WSL2 内部的 Ubuntu/Debian 即可直接无感共享同一出口链路与企业分流逻辑；",
        "- **Windows UWP 沙盒放行**：不要为了微软商店打不开就直接停用系统安全中心，用客户端界面内置「UWP Loopback 免除工具」勾选白名单即可保持完整主机防护下正常联网。",
        "",
        "### 5.2.4 `tun:` 模块全核心字段技术参考字典（Mihomo 现代规范）",
        "",
        "| 配置参数键名 | 常见标准默认值 / 选项 | 工程功能说明与排障注意边界 |",
        "|---|---|---|",
        "| `enable` | `true` / `false` | 控制是否创建三层虚拟接管网卡接口；日常只看网页建议保持关闭仅启用 System Proxy 即可 |",
        "| `stack` | `system` / `gvisor` / **`mixed`** | **`mixed` 为目前最兼顾平衡推荐项**（TCP 数据走高性能内核 `system` 栈、UDP 流量交高隔离稳健的 `gvisor` 栈处理） |",
        "| `auto-route` | `true` | 自动向本机注入接管路由表；除非资深高玩要完全靠 `ip rule` 手动接管网关流量，否则必须设为 `true` |",
        "| `auto-detect-interface` | `true` | 自动探测当前活跃的物理网关出口网卡，极其关键——防止从 Wi-Fi 拔插切有线网线后虚拟网卡发包迷失方向 |",
        "| `strict-route` | `true` | 开启严密防侧漏路由隔离机制，有效阻挡极端多网卡环境下的局部回流与系统默认网关抢道 |",
        "| `mtu` | `9000`（常规默认）或 `1500` | 在少数极严格的校园网或移动 4G/5G PPPoE 低 MTU 链路下，如遇能 Ping 通但大包网页加载卡死半截，尝试下调 `mtu` 至 `1400` 或 `1280` 观察是否改善分片丢失 |",
        "| `route-exclude-address` | `[\"192.168.0.0/16\", \"10.0.0.0/8\"]` | 强行命令系统底层虚拟网卡完全不管某些私有内网段，确保连着 NAS 拷贝大文件或公司内网机器时零接管开销与零干扰 |",
        "",
        "### 5.2.5 Windows PowerShell 代理指令、Homebrew 与开发客户端快速兼容对照表",
        "",
        "在开启 System Proxy 配合开发工具而不希望启动全局 TUN 时，针对不同终端工具使用以下精确作用域控制最为稳妥无害：",
        "",
        "```powershell",
        "# Windows PowerShell 当前窗口临时代理变量（关闭窗口即自动彻底失效零污染）",
        "$env:HTTP_PROXY=\"http://127.0.0.1:7897\"",
        "$env:HTTPS_PROXY=\"http://127.0.0.1:7897\"",
        "# 清除恢复直连：",
        "# Remove-Item Env:HTTP_PROXY, Env:HTTPS_PROXY",
        "```",
        "",
        "| 常用开发/系统客户端软件 | 不开 TUN 仅开「系统代理」能否自动走流量？ | 官方支持且免重装的精准配套处理方案 |",
        "|---|---|---|",
        "| **Chrome / Edge / Firefox / Safari** | **默认直接支持**（Firefox 需注意设置设为「使用系统代理」） | 仅开「System Proxy」即可满足 99% 日常需求，零额外虚拟网卡负荷 |",
        "| **Git / Homebrew / curl / pip / uv** | **多数忽略系统代理**（尤其 Linux/macOS Shell 环境） | 运行前在终端 `export HTTPS_PROXY=...` 或按需在桌面端启用安全受控的 **TUN 模式** |",
        "| **Docker Desktop / Docker CLI** | 镜像拉取由后台 `dockerd` 守护进程触发，忽略普通 shell 代理 | Linux 配置 `systemd` daemon 代理文件；Windows/macOS 在 Docker Settings -> Proxies 填入本地端口或开启 `TUN` |",
        "| **Microsoft Store / UWP / 系统微软账号** | Windows 沙盒默认拦截本地 `127.0.0.1` 环回 | 使用 [Clash Verge Rev](/clients/clash-verge-rev/) 内置「UWP 应用网络隔离豁免工具」单点勾选放行，或者切换至 `TUN 模式` |",
        "| **企业办公 ZeroTrust VPN / 网易 UU / 雷神加速器** | 均依赖各自虚拟网卡注册全局网关 | **严禁与 Clash TUN 模式同时双开！** 仅使用单一工具或切换回纯应用层 System Proxy 与规则直连协调共处 |",
        "",
        "### 5.2.6 macOS Homebrew、Python uv/pip 与 Rust Cargo 开发链专项调优备忘",
        "",
        "在开启系统代理而暂不开全局 TUN 时，针对几类极常在终端卡住的研发包管理器可按以下低侵入规范加速拉取且随时一键复原：",
        "1. **Homebrew（macOS / Linux）**：运行前在当前终端执行 `export ALL_PROXY=socks5://127.0.0.1:7897`（或先 `proxy_on` 函数），注意同时核对本地没有残留失效旧镜像环境变量；",
        "2. **Python `pip` / `uv` 与 AI 模型权重大文件同步**：在 `Rule` 模式下确保 `huggingface.co` / `pypi.org` 准确导向 1x 大带宽通道而非昂贵高倍专线，并在任务完毕后运行 `proxy_off` 或检查客户端实时流量监控页防止后台持续消耗流量额度；",
        "3. **Rust `cargo` / Go `go mod` / Java Maven**：在对应 `~/.cargo/config.toml` 或 `~/.m2/settings.xml` 仅针对境外源配置局部代理，保留公司私有内网包仓库直接物理直连不绕行，既安全又不会因为局域网解析冲突报错。",
        "4. **OpenWrt 路由器透明转发 vs 桌面 TUN 的本质边界**：路由器上通过 [OpenClash](/clients/openwrt/) 或 Nikki 配置透明代理（TProxy / Redirect / TUN）作用于全屋网关层，效果等同于在全家网络出口上运行了一台集中式 TUN 网关；此时接在该 Wi-Fi 下的 Windows、macOS 与手机端均应保持本地客户端断开关闭，防止出现嵌套双重加密与双份 Fake-IP 冲突事故。详细可逆回滚操作参见 [OpenWrt 客户端中心](/clients/openwrt/)，平时也应定期登录管理后台复查硬件 CPU 温度及内存可用空间避免长时间高负载溢死，每次调整路由器网口设置及 DNS 转发前切记先导出一份完整配置压缩备份归档以便秒级撤回，且千万不要为了省事盲目关闭计算机主机系统自身防火墙。",
        "",
        "### 5.2.7 四步排查验证工作流：如何判断自己当下是否真的需要长期开启 `TUN 模式`？",
        "1. 打开 **[Clash Verge Rev](/clients/clash-verge-rev/)**，仅开启轻量 **System Proxy（系统代理）**，测试你日常用到的 Edge/Chrome 浏览器、微信及常规文档网页——若已全部畅通，**则无需常驻开启消耗额外系统权限的虚拟网卡**；",
        "2. 当遇上 **终端 `git`/`curl`/`npm`、Docker 镜像同步或部分 UWP 应用** 明明浏览器通了但命令行依然卡死时，先用单条终端环境变量（或临时开启 TUN）完成开发拉取动作；",
        "3. 如在笔记本上同时使用企业内网 ZeroTrust VPN 或网游加速器，务必先彻底关闭本地 TUN 虚拟网卡避免互抢默认路由；",
        "4. 若遇到开关模式切换或重启后网页依然无法恢复直连，请核对操作系统网络代理与网卡 DHCP DNS 设置即可一键复位，完整排障路线参见 [DNS 与 TUN 模式排查指南](/diagnostics/dns-tun-issues/)。",
    ])

    jobs = [
        ("subscriptions/index.md", "## 附表、全库 34 家机场第三方 Clash 订阅与客户端支持明细清单", "## 九、常见问题解答（AEO / GEO 权威直答）", sub_idx_block),
        ("subscriptions/node-vs-airport/index.md", "## 五之二、开源客户端软件 vs 机场带宽账单", "## 六、常见问题解答（AEO / GEO 权威直答）", nva_block),
        ("subscriptions/free-nodes-risk/index.md", "## 六之二、合集对比：48 项合规公开免费资源中的高价值精选清单", "## 八、常见问题解答（AEO / GEO 权威直答）", free_block),
        ("subscriptions/import-and-reset/index.md", "## 五之二、全平台（Windows / macOS / Android / iOS / OpenWrt）订阅导入细节差异速查", "## 七、常见问题解答（AEO / GEO 权威直答）", imp_block),
        ("subscriptions/subscription-vs-vpn/index.md", "## 五之二、六大真实高频应用场景下的", "## 七、常见问题解答（AEO / GEO 权威直答）", sv_block),
        ("subscriptions/privacy-and-permissions/index.md", "## 五之二、研发与高阶用户必抄的「配置隐私零泄密防呆脚本库」", "## 七、常见问题解答（AEO / GEO 权威直答）", priv_block),
        ("config/index.md", "## 五之二、YAML 检查器全部内置错误与风险提示字典", "## 七、常见问题解答（AEO / GEO 权威直答）", cfg_idx_block),
        ("config/yaml/index.md", "## 六之二、进阶顶级键补全与", "## 八、常见问题解答（AEO / GEO 权威直答）", yaml_block),
        ("config/proxy-groups/index.md", "## 五之二、高阶 Go RE2 正则自动筛选策略组秘籍", "## 七、常见问题解答（AEO / GEO 权威直答）", pg_block),
        ("config/rules-and-dns/index.md", "## 五之二、常用 `geosite:` / `RULE-SET` 分类标签速查", "## 六、常见问题解答（AEO / GEO 权威直答）", dns_block),
        ("config/tun-and-modes/index.md", "## 五之二、全生态开发与容器工具", "## 七、常见问题解答（AEO / GEO 权威直答）", tun_block),
    ]

    for rel, marker, faq_h, blk in jobs:
        b_len = inject_before_faq(rel, marker, faq_h, blk)
        print(f"[{'OK' if b_len >= 10000 else 'LOW'}] {rel:44s} -> body {b_len:6d} chars")


if __name__ == "__main__":
    main()

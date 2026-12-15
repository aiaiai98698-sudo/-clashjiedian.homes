#!/usr/bin/env python3
"""
Deterministic generator for data-driven Markdown pages in docs/:
- 33 brand deep-review pages (#02-#34, keeping handcrafted flagship guangsuyun untouched) + /brands/
- 28 client detail pages + 6 platform hub pages + /clients/ + /compatibility/
- 9 node region detail pages + /nodes/
Strictly follows site-launch-defaults & V37.0 editorial rules:
- Valid JSON-quoted YAML frontmatter strings
- Zero bare URLs touching CJK punctuation
- Zero duplicate <h2> headings
- Exact verbatim FAQ sync via <FaqList />
- Zero invented prices, ratings, or unverified test numbers
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

PUBLISHED_DATE = "2026-12-15"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def yq(val: str) -> str:
    """Escape string cleanly for YAML frontmatter using JSON double-quoted scalar."""
    cleaned = re.sub(r"\s+", " ", str(val or "")).strip()
    return json.dumps(cleaned, ensure_ascii=False)


def clean_text_urls(text: str) -> str:
    """Wrap any bare https://... URL adjacent to CJK or punctuation as Markdown link so linkify never swallows CJK chars."""
    if not text:
        return ""
    pattern = re.compile(r"(?<!\()(?<!\[)(https?://[^\s<>)\]\u4e00-\u9fff，。；：、！？）】」]+)")

    def repl(match: re.Match) -> str:
        url = match.group(1)
        return f" [{url}]({url}) "

    out = pattern.sub(repl, text)
    out = re.sub(r" {2,}", " ", out)
    return out.strip()


def strip_raw_bold(text: str) -> str:
    return str(text or "").replace("**", "").strip()


def write_md(rel_path: str, content: str) -> None:
    target = DOCS_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.rstrip() + "\n", encoding="utf-8")


def build_faq_yaml(qas: list, fallback_items: list) -> list:
    items = []
    seen_q = set()
    for qa in (qas or []) + (fallback_items or []):
        q = strip_raw_bold(str(qa.get("question") or qa.get("q") or "")).strip()
        a = clean_text_urls(strip_raw_bold(str(qa.get("answer") or qa.get("a") or ""))).strip()
        if not q or not a or q in seen_q:
            continue
        seen_q.add(q)
        items.append({"q": q, "a": a})
        if len(items) >= 6:
            break
    return items


def format_frontmatter(title: str, h1: str, description: str, schema_type: str, faq_items: list) -> str:
    lines = [
        "---",
        f"title: {yq(title + '｜clash节点')}",
        f"h1: {yq(h1)}",
        f"description: {yq(description)}",
        f"schemaType: {yq(schema_type)}",
        f"datePublished: {PUBLISHED_DATE}",
        f"dateModified: {PUBLISHED_DATE}",
    ]
    if faq_items:
        lines.append("faq:")
        for item in faq_items:
            lines.append(f"  - q: {yq(item['q'])}")
            lines.append(f"    a: {yq(item['a'])}")
    lines.append("---")
    return "\n".join(lines)


def build_brand_pages(brands: list, evidence_list: list, clients: list) -> int:
    ev_by_brand = {}
    for ev in evidence_list:
        ev_by_brand.setdefault(ev["brandId"], []).append(ev)

    name_to_slug = {b["name"]: b["brandId"] for b in brands}
    count = 0

    for b in brands:
        slug = b["brandId"]
        if slug == "guangsuyun":
            # Handcrafted flagship S-tier review preserved
            continue

        is_hist = b.get("archiveStatus") == "historical"
        is_featured = b.get("tier") == "featured"
        plans = b.get("plans") or []
        hist_speed = b.get("historicalSpeedtest20261019") or []
        has_ev = slug in ev_by_brand

        fallback_faqs = [
            {
                "q": f"{b['name']}支持 Clash 或 Mihomo 第三方订阅吗？",
                "a": f"资料记载客户端口径为：{b.get('clientSummary') or '当前原始档案未明确列出全部客户端支持'}。购买前需核对对应套餐是否开放第三方订阅地址以及所选客户端内核对协议的支持情况。",
            },
            {
                "q": f"{b['name']}有哪些已知套餐与计费周期？",
                "a": f"当前原始资料共记录 {len(plans)} 条套餐价格条目。" + (
                    f"记录显示从 {plans[0]['priceRaw']}/{plans[0]['billingCycle']} 起，不同周期对应的流量额度与重置方式需以官方下单页为准。"
                    if plans else "原始清单中暂无标准价格条目，按待核验历史或空缺状态处理。"
                ),
            },
            {
                "q": f"如何客观查看 {b['name']} 的节点测速与线路表现？",
                "a": "站内将品牌标称线路、历史快照截图与用户文字记录分层标注，单次截图或非晚高峰记录不能代表全天候稳定性；建议结合购买前检查清单与自身运营商环境核对。",
            },
        ]
        faq_items = build_faq_yaml(b.get("qas"), fallback_faqs)
        fm = format_frontmatter(
            title=b.get("seoTitle") or f"{b['name']}评测与套餐研究",
            h1=b.get("h1") or f"{b['name']}机场品牌评测与订阅指南",
            description=clean_text_urls(b.get("metaDescription") or b.get("answerFirst") or f"{b['name']}品牌档案、套餐结构与客户端兼容条件研究。"),
            schema_type="TechArticle",
            faq_items=faq_items,
        )

        # Build internal comparison links where target brand exists
        compare_links = []
        raw_comp = b.get("compareTargets") or ""
        for other_name, other_slug in name_to_slug.items():
            if other_slug != slug and other_name in raw_comp:
                compare_links.append(f"[{other_name}](/brands/{other_slug}/)")

        sections = [
            fm,
            "",
            f"# {b.get('h1') or b['name'] + '机场品牌评测与订阅指南'}",
            "",
            f'<BrandProfileHeader brandId="{slug}" />',
            "",
            "## 一、核心结论与适用边界（Answer-First）",
            "",
            clean_text_urls(strip_raw_bold(b.get("answerFirst") or "")),
            "",
        ]

        if is_hist:
            sections += [
                "> [!WARNING]",
                f"> **历史归档提示**：{b['name']}在原始资料中标记为「{b.get('archiveStatusLabel', '历史归档')}」，不列入当前在售榜单与商业推荐体系，下文保留的价格与技术条目仅作历史研究与检索避坑参考。",
                "",
            ]

        sections += [
            f"- **独立研究焦点**：{clean_text_urls(strip_raw_bold(b.get('uniqueAngle') or b.get('thesis') or '基础套餐与客户端条件核对'))}",
            f"- **建议重点核对人群**：{clean_text_urls(strip_raw_bold(b.get('recommendedFor') or '需自行核对具体流量与客户端条件的用户'))}",
            f"- **需谨慎核验条件**：{clean_text_urls(strip_raw_bold(b.get('notRecommendedIf') or '缺乏公开现行实测或长期稳定性记录前不宜重仓年付'))}",
            "",
            "## 二、品牌运营背景与研究主轴",
            "",
            f"{b['name']}在「clash节点」全品牌数据库中位列第 {b['rankOrder']} 位（归类：**{b.get('tierLabel', '普通收录')}**）。"
            + (f"原始资料记载其运营起始年份参考为 **{b['foundedYear']} 年**。" if b.get("foundedYear") else "原始档案未明确记载具体创立年份，运营时长状态按未知保留。")
            + " 本站坚持「资料来源、核验状态、在售状态与测试结果分离治理」原则，不因商业分组或同类品牌特性自动补写未公开的技术参数。",
            "",
            f"在研究主轴上，针对 {b['name']} 重点围绕「{clean_text_urls(strip_raw_bold(b.get('thesis') or b.get('uniqueAngle') or '套餐周期与客户端适配'))}」展开。"
            + (f" 原始概况摘录：{clean_text_urls(strip_raw_bold(b.get('offerSummary') or ''))}" if b.get("offerSummary") else ""),
            "",
            "## 三、原始套餐价格与流量周期解析",
            "",
        ]

        if plans:
            sections.append(f"以下表格完整导入自品牌清单中关于 {b['name']} 的 {len(plans)} 条原始套餐记录。名义每 GB 成本仅作 1 倍倍率理想耗尽口径参考，实际消耗受节点倍率、地区负载与月度重置规则影响：")
            sections.append("")
            sections.append("| 套餐名称 | 计费周期 | 实际付款 | 标称流量 | 重置周期 | 名义每 GB 成本 | 数据状态 |")
            sections.append("|---|---|---:|---:|---|---:|---|")
            for p in plans:
                cost_str = f"¥{p['nominalCostPerGb']:.3f}/GB" if p.get("nominalCostPerGb") is not None else "按条款核对"
                status_str = "历史归档记录" if p.get("isHistorical") else "待实购核验在售"
                sections.append(
                    f"| {p['name']} | {p['billingCycle']} | {p['priceRaw']} | {p['trafficRaw']} | {p['trafficCycle']} | {cost_str} | {status_str} |"
                )
            sections.append("")
            sections.append(f"如需按特定节点倍率计算实际每月消耗额度，可前往 [节点流量倍率计算器](/tools/traffic-multiplier/) 或 [套餐成本比较工具](/pricing/) 自主测算。")
        else:
            sections.append(f"当前原始品牌清单中未载入 {b['name']} 的标准数值化价格明细表。依照事实治理规范，本站不为缺失价格字段填充估算金额。")

        if b.get("couponCode") or (b.get("affiliateUrl") and not is_hist):
            sections.append("")
            sections.append("### 优惠说明与访问边界")
            sections.append("")
            if b.get("couponCode"):
                sections.append(f"- **资料记载优惠码**：`{b['couponCode']}`（实际折扣比例与适用套餐范围需在下单页面实时确认）。")
            if b.get("affiliateUrl") and not is_hist:
                sections.append(
                    f"- **原始推广入口**：<a href=\"{b['affiliateUrl']}\" target=\"_blank\" rel=\"nofollow sponsored noopener\">访问 {b['name']} 官方入口</a>（含推广链接，通过链接注册可能为本站带来佣金）。"
                )
                sections.append("- **订阅独立性提醒**：任何推广链接均不代表第三方测试担保或售后承诺，购买前务必先以短周期核验实际线路与退款规则。")

        sections += [
            "",
            "## 四、客户端兼容条件与协议支持拆解",
            "",
            f"- **客户端记载**：{clean_text_urls(strip_raw_bold(b.get('clientSummary') or '原始资料未列出具体第三方客户端兼容清单'))}",
            f"- **协议记录**：{', '.join(b.get('protocols') or []) or '原始资料未明确标注具体代理协议名称'}",
            f"- **线路资料**：{', '.join(b.get('routes') or []) or '原始资料未明确标注专线/BGP类型'}",
            "",
            "在 Clash 生态兼容性判断上，必须区分**客户端内核能力**与**机场实际下发的订阅格式**：即使品牌采用了 VLESS 或 Trojan 等协议，也仍需在后台确认是否下发适用于 Mihomo（Clash.Meta）内核的 YAML 配置文件。若品牌以自研定制客户端为主且未明确开放 Clash 订阅地址，则无法直接导入 [Clash Verge Rev](/clients/clash-verge-rev/) 或 [Clash Party](/clients/clash-party/)。",
            "",
            "若已获取 Clash 订阅但在导入或节点连接阶段遇到字段解析异常，可使用 [Clash YAML 配置结构检查工具](/config/) 在浏览器本地完成脱敏检查，或对照 [订阅失效排查指南](/diagnostics/subscription-error/) 定位原因。",
            "",
            "## 五、节点地区资料与网络环境影响",
            "",
            f"关于节点覆盖与网络条件，原始档案归纳为：{clean_text_urls(strip_raw_bold(b.get('networkSummary') or '节点覆盖范围需以品牌实际订阅列表为准'))}。",
            "",
            "需要严格区分的是：",
            "1. **节点显示名称 ≠ 物理机房位置**：例如标称台湾或美国家宽名称，仍可能通过中转入口与广播出口完成传输。",
            "2. **品牌标注地区数量 ≠ 实时可用节点数**：节点列表可能随运营商波动与维护计划动态增减。",
            "3. **跨网路由敏感性**：电信、联通、移动在不同入口城市（如广州、深圳、上海、北京）对 BGP 或专线的抖动表现差异明显。",
            "",
            "更多跨品牌节点覆盖概况，可结合 [C-Atlas 全球节点地区图鉴](/nodes/) 查看各地区档案。",
            "",
            "## 六、历史测速快照、AI 条件与客观证据记录",
            "",
        ]

        if hist_speed:
            sections.append(f"针对 {b['name']} 的 2026-10-19 非晚高峰文字历史记录与图表对照如下（来源属性为历史文字记录，无原图时不可当作全天稳定性证明）：")
            sections.append("")
            sections.append(f'<HistoricalPerformance brandId="{slug}" />')
            sections.append("")
        else:
            sections.append(f"当前主数据库中未收录 {b['name']} 的 2026-10-19 数值化历史曲线记录。")
            sections.append("")

        if has_ev:
            sections.append(f"下方归档了来自原始证据资料包中与 {b['name']} 对应的实测/解锁截图，所有图片均按实际测试时间点、测试协议与来源局限性独立标示（需人工进一步复核测试环境均已明确标明）：")
            sections.append("")
            sections.append(f'<EvidenceGallery brandId="{slug}" />')
            sections.append("")
        else:
            sections.append(f"本次导入的 2026-08-11 与 2026-08-19 图片资料包中暂未包含 {b['name']} 的实测截图。本站不以空白估算或同类品牌数据替补缺失图片。")
            sections.append("")

        vendor_ai = b.get("vendorAiSupport") or []
        vendor_cond = b.get("vendorAiConditional") or []
        if vendor_ai or vendor_cond:
            sections.append("### 资料记载 AI 与流媒体适用记录")
            sections.append("")
            if vendor_ai:
                sections.append(f"- **品牌资料宣称支持场景**：{', '.join(vendor_ai)}（仍受账号资格、地区政策与出口 IP 动态风控影响）。")
            if vendor_cond:
                sections.append(f"- **条件限制/需指定节点场景**：{', '.join(vendor_cond)}。")
            sections.append("")

        sections += [
            "## 七、同类品牌横向参考与购买前核查清单",
            "",
            f"在选购比较口径下，{b['name']} 的横向参考方向为：{clean_text_urls(strip_raw_bold(raw_comp or '可结合同计费周期与流量需求使用全站品牌比较页进行核对'))}。"
            + (f" 本站内部相关品牌档案包括：{'、'.join(compare_links)}。" if compare_links else "")
            + " 也可使用 [品牌交互对比工具](/compare/) 同屏比对价格与协议记录。",
            "",
            "### 购买前五项必查清单",
            "",
            f"1. **周期与重置口径**：核对 {b['name']} 目标套餐是按自然月/固定账单日重置，还是一次性不限时总额度。",
            "2. **第三方订阅开放状态**：确认自己常用的客户端（如 Clash Verge Rev、FlClash、Shadowrocket）是否在支持范围内。",
            "3. **真实流量倍率**：下单前确认高峰期节点、流媒体专线节点是否按 1.5 倍、2 倍或更高倍率扣减流量。",
            "4. **支付与售后条件**：核对实际支付通道、手续费以及退款/试用窗口的明确条款，优先选择月付或低门槛方案试错。",
            "5. **资料时间边界**：若页面展示历史截图或文字测速，请以测试当日时区与自身宽带运营商条件为参考基准，避免盲信单次极限跑分。",
            "",
            "## 八、常见问题解答",
            "",
            "<FaqList />",
            "",
            f"<footer><p>信息来源说明：本页面结构化档案依据品牌资料库 V2.2 核验整理，并结合测速证据资产按时间线独立归档；如需纠错请查看 <a href=\"/corrections/\">内容纠错与事实更新机制</a>。</p></footer>",
        ]

        write_md(f"brands/{slug}/index.md", "\n".join(sections))
        count += 1

    # Generate /brands/ directory index page
    featured_cnt = sum(1 for x in brands if x.get("tier") in ("primary", "featured"))
    general_cnt = len(brands) - featured_cnt
    brands_index = "\n".join([
        format_frontmatter(
            title="全品牌机场目录与深度评测档案：34家机场价格、线路与Clash订阅核对",
            h1="全品牌机场档案目录：34家收录品牌价格、线路、Clash兼容与评测汇总",
            description=f"汇集 {len(brands)} 家机场品牌独立档案（含 {featured_cnt} 家商业推荐顺序品牌与 {general_cnt} 家普通/历史收录品牌），统一口径对比套餐价格、Clash订阅、线路资料与真实测速证据。",
            schema_type="CollectionPage",
            faq_items=[
                {"q": "收录的 34 家品牌是否都是同一推荐等级？", "a": "不是。其中 15 家为固定商业推荐顺序品牌（光速云位居首位），其余 19 家为普通收录与历史归档品牌，客观参数与商业排序分别标注、互不替代。"},
                {"q": "历史归档品牌为什么仍保留页面？", "a": "对于历史档期或疑似停运/转型的记录，保留仅作过往价格对照与风险预警查询，已剔除现行商业排序且不展示购买按钮。"},
            ],
        ),
        "",
        "# 全品牌机场档案目录：34家收录品牌价格、线路、Clash兼容与评测汇总",
        "",
        f"本目录完整索引数据库中的 **{len(brands)} 家网络服务品牌**（含 **15 家指定商业推荐顺序品牌** 与 **19 家普通及历史收录品牌**），累计对接 231 条原始套餐价格记录。每家品牌均设有独立规范 URL、事实边界面板、原始价格表及对应历史证据档案。",
        "",
        "## 一、全品牌交互检索目录",
        "",
        '<BrandDirectory mode="all-34" />',
        "",
        "## 二、延伸研究工具",
        "",
        "- [机场套餐价格汇总数据库](/pricing/)：按月付、年付、一次性流量统一口径检索名义每 GB 成本。",
        "- [多品牌横向对比工具](/compare/)：自行选择任意 2 至 3 家品牌并排比对协议、线路与客户端支持条件。",
        "- [实测截图与证据中心](/evidence/)：按时间批次浏览 2026-07-18、2026-08-11 与 2026-08-19 实测及解锁原图。",
        "",
        "## 三、常见问题",
        "",
        "<FaqList />",
    ])
    write_md("brands/index.md", brands_index)
    return count


def build_client_pages(clients: list) -> int:
    count = 0
    platform_defs = [
        ("windows", "Windows", "Windows Clash 与代理客户端中心", "对比 Windows 平台主流 Clash（Clash Verge Rev、Clash Party、FlClash）与多核客户端（v2rayN、Hiddify、Karing）的系统代理与 TUN 模式条件。"),
        ("macos", "macOS", "macOS Clash 与代理客户端中心", "汇总 macOS Apple Silicon / Intel 架构下的 Clash Verge Rev、FlClash、Surge Mac 与 sing-box 客户端资料及网络权限机制。"),
        ("android", "Android", "Android Clash 与代理客户端中心", "整理 Android 端 Clash Meta for Android、FlClash、v2rayNG、NekoBox（含已归档提示）与 Hiddify 的内核与 VPN 权限特点。"),
        ("ios", "iOS", "iOS / iPadOS 代理客户端中心", "解析 iOS App Store 生态中 Shadowrocket、Stash、Quantumult X、Surge 5、Streisand 与 sing-box for iOS 的订阅支持与购买独立性。"),
        ("linux", "Linux", "Linux 桌面与命令行客户端中心", "整理 Linux 环境下 Clash Verge Rev、FlClash、v2rayA、sing-box 与无头服务配置检查要点。"),
        ("openwrt", "OpenWrt", "OpenWrt 路由器插件与透明代理中心", "对比 OpenClash、Nikki、PassWall2 与 HomeProxy 在路由器固件、内存占用、DNS 分流与内核依赖上的工程差异。"),
    ]

    for c in clients:
        cid = c["clientId"]
        fallback_faqs = [
            {
                "q": f"{c['name']} 支持哪些操作系统平台？",
                "a": f"当前资料记录适用平台为：{c['platformsRaw']}。不同硬件架构（x64、arm64）与具体系统版本要求请以官方发布页面为准。",
            },
            {
                "q": f"使用 {c['name']} 需要付费购买吗？是否自带免费节点？",
                "a": f"{c['name']} 属于本地代理客户端软件{'（当前条目在官方商店或官网可能为付费软件授权）' if 'App Store' in c['facts'] or '付费' in c['facts'] else '（开源/免费客户端软件，具体以官方许可为准）'}，客户端本身不包含任何机场流量或免费节点。",
            },
            {
                "q": f"{c['name']} 能否直接导入所有机场订阅链接？",
                "a": "不能一概而论。需核对机场是否下发该客户端内核（" + c["core"] + "）及格式可解析的订阅，协议支持不能替代订阅兼容性测试。",
            },
        ]
        faq_items = build_faq_yaml(c.get("qas"), fallback_faqs)
        fm = format_frontmatter(
            title=c.get("seoTitle") or f"{c['name']} 客户端档案与使用指南",
            h1=c.get("h1") or f"{c['name']} 客户端技术详解与兼容性研究",
            description=clean_text_urls(c.get("metaDescription") or c.get("answerFirst") or f"{c['name']} 官方入口、核心内核 {c['core']} 及配置条件研究。"),
            schema_type="TechArticle",
            faq_items=faq_items,
        )

        archived_notice = ""
        if c.get("isArchived"):
            archived_notice = "\n> [!WARNING]\n> **维护状态提示**：根据原始资料档案记录，该客户端项目（或特定分支）存在停止更新或已归档标注，请优先评估安全维护状态并考虑活跃替代客户端。\n"

        eco_label = "属于 Clash / Mihomo 生态" if c.get("isClashEcosystem") else "独立多核 / 非直接 Clash 原生分支（可通过转换或对应格式接入）"

        content = [
            fm,
            "",
            f"# {c.get('h1') or c['name'] + ' 客户端技术详解与兼容性研究'}",
            "",
            "## 一、核心定义与软件身份（Answer-First）",
            "",
            clean_text_urls(strip_raw_bold(c.get("answerFirst") or "")),
            archived_notice,
            "| 属性项 | 档案核对记录 |",
            "|---|---|",
            f"| 客户端名称 | {c['name']} |",
            f"| 适用系统平台 | {c['platformsRaw']} |",
            f"| 内核体系 | `{c['core']}` |",
            f"| 生态定位 | {eco_label} |",
            f"| 重点研究方向 | {clean_text_urls(c.get('researchFocus') or '')} |",
            f"| 官方资料核对入口 | <a href=\"{c['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">访问项目主页 / 官方入口</a> |",
            f"| 档案最近核对日期 | {c.get('checkedAt') or PUBLISHED_DATE} |",
            "",
            "## 二、原始技术档案与系统条件",
            "",
            clean_text_urls(strip_raw_bold(c.get("facts") or "")),
            "",
            "在部署客户端前，建议先厘清以下两层技术关系：",
            "1. **客户端 GUI 与代理内核分离**：图形界面主要负责订阅更新、规则列表管理与系统开关调度；实际加密握手与路由分发由底层内核（当前对应记录为 `" + c["core"] + "`）执行。",
            "2. **系统权限与网络接管**：在桌面系统开启 TUN 虚拟网卡或路由接管模式通常需要管理员 / Root 权限；在移动系统（Android / iOS）则需授予本地 VPN 配置文件权限，这与订阅本身是否为商业 VPN 服务无关。",
            "",
            "## 三、订阅导入与配置兼容性判断",
            "",
            "- **格式匹配优先于协议名称**：即便订阅服务支持某项协议（如 VLESS 或 Hysteria 2），也不代表服务端会自动输出符合该客户端版本的 YAML 或 JSON 模板。购买前可在 [客户端兼容矩阵](/compatibility/) 交叉核对。",
            "- **本地 YAML 结构预览**：若使用的是基于 Mihomo / Clash Meta 内核的 YAML 配置，导入异常时可先将配置模板粘贴至 [Clash YAML 本地检查工具](/config/) 验证 `proxies`、`proxy-groups` 与 `rules` 引用关系。",
            "- **软件授权边界**：本站只提供公开官方入口索引，不分发破解安装包、修改版客户端或来路不明的聚合镜像。",
            "",
            "## 四、安装前检查与常见故障引导",
            "",
            "1. **验证发布签名与官方仓库**：避免通过非官方搜索广告下载附带恶意修改的第三方安装包。",
            "2. **确认系统版本与 CPU 架构**：部分新版桌面客户端已不再支持老旧操作系统版本，ARM64 与 x86_64 安装包不可混装。",
            "3. **排查冲突插件**：若安装运行后节点全部超时或网页无响应，可对照 [节点全部超时排查指南](/diagnostics/node-timeout/) 检查系统时间偏差、残留系统代理端口或与安全软件 TUN 虚拟网卡的冲突。",
            "",
            "## 五、常见问题解答",
            "",
            "<FaqList />",
        ]
        write_md(f"clients/{cid}/index.md", "\n".join(content))
        count += 1

    # Build 6 platform hubs
    for plat_slug, plat_match, plat_title, plat_desc in platform_defs:
        matched = [c for c in clients if plat_match in (c.get("platforms") or []) or (plat_slug == "openwrt" and "OpenWrt" in c.get("platformsRaw", ""))]
        faq_items = [
            {"q": f"{plat_match} 平台有多少款收录客户端？", "a": f"当前 28 份客户端档案中，共收录 {len(matched)} 款适用或覆盖 {plat_match} 平台的代理与路由软件。"},
            {"q": "同一机场订阅能在不同平台客户端上通用吗？", "a": "取决于机场后台下发的订阅格式（如 Mihomo YAML、Shadowrocket Base64、sing-box JSON 等）以及对应客户端的协议兼容范围。"},
        ]
        fm = format_frontmatter(plat_title, plat_title, plat_desc, "CollectionPage", faq_items)
        rows = []
        for c in matched:
            rows.append(f"| [{c['name']}](/clients/{c['clientId']}/) | `{c['core']}` | {'Clash 生态' if c['isClashEcosystem'] else '多核/独立生态'} | {c.get('researchFocus') or '-'} |")
        body = [
            fm,
            "",
            f"# {plat_title}",
            "",
            plat_desc,
            "",
            f"当前在 28 份客户端档案中，共检索到 **{len(matched)} 款支持 {plat_match} 的客户端或路由组件**（含具体系统与版本约束，详见各自独立档案）：",
            "",
            "| 客户端名称 | 核心内核 | 生态分类 | 研究重点 |",
            "|---|---|---|---|",
            *rows,
            "",
            "## 平台选择与兼容核对工具",
            "",
            "选择客户端前建议综合考察内核协议支持（尤其是对 VLESS、Trojan、Hysteria 2 的版本要求）、是否原生支持 Mihomo YAML 规则以及系统权限占用。若需进一步确认系统架构与配置格式对照关系，可继续查阅 [全平台客户端兼容矩阵](/compatibility/)。",
            "",
            "## 常见问题",
            "",
            "<FaqList />",
        ]
        write_md(f"clients/{plat_slug}/index.md", "\n".join(body))
        count += 1

    # /clients/index.md
    clients_idx = "\n".join([
        format_frontmatter(
            "代理客户端中心：28款Clash/Mihomo、sing-box与多平台客户端大全",
            "代理客户端中心：Clash Verge Rev、Clash Party、FlClash 与 28 款多平台客户端全档案",
            "覆盖 Windows、macOS、Android、iOS、Linux 与 OpenWrt 六大平台共 28 款代理客户端官方入口、底层内核、协议差异与 Clash 订阅支持指南。",
            "CollectionPage",
            [
                {"q": "原版 Clash、Clash Meta 与 Mihomo 是什么关系？", "a": "原版 Clash 内核已于历史节点停止维护；Clash.Meta 是其社区重要开源增强分支，随后更名为 Mihomo。当前主流现代 Clash 桌面与移动客户端（如 Clash Verge Rev、Clash Party、FlClash 等）底层普遍采用 Mihomo 内核。"},
                {"q": "下载 Clash 客户端后就能直接连接网络吗？", "a": "不能。所有正规开源或商业客户端均只是空壳连接与路由工具，必须自行导入合法且在有效期内的机场订阅或自有节点配置后才能代理流量。"},
            ],
        ),
        "",
        "# 代理客户端中心：Clash Verge Rev、Clash Party、FlClash 与 28 款多平台客户端全档案",
        "",
        "客户端中心完整导入 **28 份网络代理客户端原始档案**，横跨 **Windows、macOS、Android、iOS、Linux 与 OpenWrt** 六大平台。本站将「桌面/移动端 GUI 壳软件」与「底层代理内核（Mihomo / sing-box / Xray）」严格解耦讲解，杜绝将开源工具与付费订阅混为一谈。",
        "",
        "## 一、按操作系统平台快速进入",
        "",
        "- [Windows 客户端专题](/clients/windows/)：Clash Verge Rev、Clash Party、FlClash、v2rayN、Hiddify 等。",
        "- [macOS 客户端专题](/clients/macos/)：Clash Verge Rev、FlClash、Surge Mac、sing-box for macOS 等。",
        "- [Android 客户端专题](/clients/android/)：Clash Meta for Android、FlClash、v2rayNG、NekoBox（含归档提示）等。",
        "- [iOS / iPadOS 客户端专题](/clients/ios/)：Shadowrocket、Stash、Quantumult X、Surge 5、Streisand 等。",
        "- [Linux 客户端专题](/clients/linux/)：v2rayA、sing-box、Clash Verge Rev Linux 构建等。",
        "- [OpenWrt 路由器插件专题](/clients/openwrt/)：OpenClash、Nikki、PassWall2、HomeProxy。",
        "",
        "## 二、全部 28 款客户端交互检索表",
        "",
        '<CatalogExplorer kind="clients" />',
        "",
        "## 三、常见问题",
        "",
        "<FaqList />",
    ])
    write_md("clients/index.md", clients_idx)

    # /compatibility/index.md
    compat_idx = "\n".join([
        format_frontmatter(
            "Clash 客户端兼容性查询矩阵：操作系统、内核、协议与配置格式对照",
            "客户端兼容性研究与多维度对照矩阵",
            "交互查询 28 款主流客户端在操作系统、代理内核、YAML/JSON 配置格式与主流协议之间的兼容边界，明确资料支持、有条件支持与未知状态。",
            "TechArticle",
            [
                {"q": "支持 VLESS 协议的客户端就一定能用所有支持 VLESS 的机场吗？", "a": "不一定。协议只是传输层规范之一，订阅下发模板是否符合该客户端的配置文件规范（如 Clash Meta YAML 结构或 sing-box JSON 结构），决定了能否直接一键导入使用。"},
                {"q": "兼容矩阵中的「未知 / 未测试」代表不支持吗？", "a": "不代表一定不支持。按照事实核验规范，对于原始档案未明确记载的特定组合（例如旧版客户端升级或自定义参数字段），统一标为待核验或未知，防止虚假推导。"},
            ],
        ),
        "",
        "# 客户端兼容性研究与多维度对照矩阵",
        "",
        "在跨端部署代理环境时，绝大多数「能导入但无法连接」问题源于**客户端软件、底层内核与订阅下发格式三者错配**。通过下方交互查询矩阵，可按平台或内核体系快速检索兼容性：",
        "",
        "## 一、实时兼容性查询矩阵",
        "",
        "<CompatibilityMatrix />",
        "",
        "## 二、排查配置兼容异常的工具链",
        "",
        "- 核实 [Mihomo 与原版 Clash 内核差异](/network/mihomo/)，避免将 VLESS / Hysteria 2 配置导入停止更新的旧客户端。",
        "- 使用 [Clash YAML 结构检查器](/config/) 在浏览器本地预检配置文件字段与代理组关联逻辑。",
        "",
        "## 三、常见问题",
        "",
        "<FaqList />",
    ])
    write_md("compatibility/index.md", compat_idx)
    return count


def build_node_pages(regions: list) -> int:
    count = 0
    for r in regions:
        rid = r["regionId"]
        rname = r["regionName"]
        country = r["countryOrTerritory"]
        covered = r["coveredBrandCount"]
        brands_list = r.get("brands") or []

        faq_items = [
            {
                "q": f"资料显示共有多少家机场记录了{rname}覆盖？",
                "a": f"当前品牌档案中明确提及或列出{rname}（{country}）覆盖的品牌共有 {covered} 家；未在原始资料列出地区明细的品牌按未知保留，不代表完全无该地区节点。",
            },
            {
                "q": f"{rname}列表里显示的节点数量等于当前实时在线数量吗？",
                "a": "不等于。页面中的节点数量均来自品牌公开/提供资料中的节点地区记载，不代表此时此刻实际在线数，更不能直接认定为物理服务器的真实地理坐标。",
            },
            {
                "q": f"选择{rname}时更应该看重低延迟还是高下载带宽？",
                "a": "应结合具体任务判断。网页响应与交互请求（如 ChatGPT 对话或即时终端）对延迟与抖动较敏感；而 4K 流媒体和大文件拉取更看重晚高峰并发吞吐速率，低延迟不必然等于高下载速度。",
            },
        ]
        fm = format_frontmatter(
            title=f"Clash {rname}档案与覆盖品牌：线路资料、性能指标与选购条件",
            h1=f"C-Atlas {rname}（{country}）技术图鉴与机场品牌覆盖分析",
            description=f"基于真实品牌档案统计{rname}覆盖（共记录 {covered} 家品牌），解析线路类型、协议、晚高峰波动边界及可比套餐条件。",
            schema_type="TechArticle",
            faq_items=faq_items,
        )

        sections = [
            fm,
            "",
            f"# C-Atlas {rname}（{country}）技术图鉴与机场品牌覆盖分析",
            "",
            "## 一、地区节点定位与核心结论（Answer-First）",
            "",
            f"在 C-Atlas 节点地区图鉴中，**{rname}（{country}，常用缩写 `{', '.join(r.get('aliases') or [])}`）共检索到 {covered} 家机场品牌的原始地区覆盖记载**。本档案严格依据各品牌已记录文档及可查证据整理，将「品牌标称节点数」「历史快照测速」与「实时物理出口」彻底区分：",
            "",
            "- **关于节点计数**：档案中仅对有明确数字记载的品牌（如光速云相关地区数量记录）展示数字；未提供数字的品牌标注为「有覆盖记录（数量未公布）」，防止估算凑数。",
            "- **关于位置认定**：部分机场可能采用跨境专线隧道接入后在目标地区落地，也可能使用广播 IP，因此节点名称中带有地区标识**不必然等同于物理服务器全部位于当地机房**。",
            "",
            "## 二、品牌覆盖与线路协议对比表",
            "",
            f"以下组件直接联动统一数据底座，呈现目前已记录{rname}覆盖的品牌清单、已知线路及历史测速证据标记：",
            "",
            f'<NodeCoverageMatrix regionId="{rid}" />',
            "",
            "## 三、影响该地区实际连接体验的关键因素",
            "",
            "1. **入口与跨境传输架构**：对于相邻或热门地区，高负载时段普通公网直连与普通 BGP 容易发生跨网拥塞；标注了 [IEPL 专线](/routes/iepl/) 或 [IPLC 专线](/routes/iplc/) 的架构虽具备更稳定的跨境通道预期，但实际表现仍受限品牌单节点带宽池总容量与超售比例。",
            "2. **跨运营商与地域差异**：国内电信、联通、移动三大基础运营商在华南、华东、华北出境路由差异显著，同品牌同一节点在不同宽带环境下可能出现数倍吞吐差距。",
            "3. **出口 IP 与流媒体/AI 兼容性**：部分平台（如流媒体地域库、ChatGPT、Claude 等）不仅校验 IP 所属国家或地区，还会综合检测 ASN 属于原生家宽、商业住宅还是高风险数据中心机房。地区覆盖本身不直接承诺具体业务的永久解锁。",
            "",
            "## 四、延伸核对工具与地区横向联动",
            "",
            "- 前往 [C-Atlas 全球地区图鉴首页](/nodes/) 查看香港、日本、新加坡、台湾、美国、马来西亚等全部地区对比矩阵。",
            "- 前往 [性能证据库](/evidence/) 查看 2026-08-11 与 2026-08-19 实测截图中具体对应地区的单次跑分快照。",
            "- 前往 [套餐价格库](/pricing/) 按月付/年付实际成本与流量配额核对对应品牌套餐。",
            "",
            "## 五、常见问题解答",
            "",
            "<FaqList />",
        ]
        write_md(f"nodes/{rid}/index.md", "\n".join(sections))
        count += 1

    # Build /nodes/index.md
    reg_rows = []
    for r in regions:
        reg_rows.append(
            f"| [{r['regionName']}](/nodes/{r['regionId']}/) | {r['countryOrTerritory']} | `{', '.join(r.get('aliases') or [])}` | {r['coveredBrandCount']} 家 | 品牌文档核对 + 历史证据关联 |"
        )
    nodes_idx = "\n".join([
        format_frontmatter(
            "Clash 节点地区图鉴（C-Atlas）：香港、日本、新加坡、台湾、美国及全球覆盖统计",
            "C-Atlas 全球节点地区图鉴：各地区机场品牌覆盖矩阵、线路类型与位置边界",
            "C-Atlas 为 clash节点 第一核心工程，汇集香港、日本、新加坡、台湾、美国、马来西亚、韩国、英国及欧洲等 9 大节点地区档案与多品牌交叉覆盖矩阵。",
            "CollectionPage",
            [
                {"q": "如何理解机场列表里的香港、日本、新加坡和美国节点区别？", "a": "在常规亚洲访问场景下，香港、台湾、日本、新加坡等东亚及东南亚节点往往具有相对更低的物理传输往返距离，而美国节点承担大量北美AI服务及跨洋资源接入需求；具体延迟与带宽取决于入口路由与品牌带宽配置。"},
                {"q": "为什么某些品牌的地区覆盖数量显示未知？", "a": "本图鉴坚持如实录入原则：只有品牌原始资料中明确提到该地区覆盖时才纳入统计；未明确写出的地区一律维持未知状态，不代表用户无法在官方面板找到该地区，也不进行无依据猜测。"},
            ],
        ),
        "",
        "# C-Atlas 全球节点地区图鉴：各地区机场品牌覆盖矩阵、线路类型与位置边界",
        "",
        "**C-Atlas 是「clash节点」站点的第一核心原创工程**。系统拒绝无来源编造「在线节点总数」或把节点名称等同于物理机房坐标，而是通过底层统一数据库将 **34 家机场品牌、线路特征与已归档测试证据** 按地理区域交叉映射。",
        "",
        "## 一、核心节点地区档案总表",
        "",
        "| 节点地区专题 | 所属国家或地区 | 常见节点标签缩写 | 已记录覆盖品牌数 | 核验属性说明 |",
        "|---|---|---|---:|---|",
        *reg_rows,
        "",
        "## 二、交互式全地区覆盖矩阵",
        "",
        "支持按地区切换及只看商业精选品牌、含专线记录或附带历史快照记录的品牌：",
        "",
        "<NodeCoverageMatrix />",
        "",
        "## 三、阅读地区档案前的三项技术边界",
        "",
        "1. **覆盖率不等于速度排名**：记录品牌数多仅说明该地区通用供给较广，不直接推导单一品牌的吞吐速率或稳定性。",
        "2. **节点命名惯例局限**：行业内节点名常含业务标识或城市标签，其底层可能由国内三网入口配合跨境中转专线完成接入，实际出口归属地须通过合规检测核实。",
        "3. **未知不等于不支持**：未在清单提及的冷门地区可能存在于高阶版本订阅中，购买前请在品牌官方介绍页确认明细。",
        "",
        "## 四、常见问题",
        "",
        "<FaqList />",
    ])
    write_md("nodes/index.md", nodes_idx)
    return count


def main() -> None:
    brands = load_json("brands.json")
    clients = load_json("clients.json")
    regions = load_json("regions.json")
    evidence = load_json("evidence.json")

    b_count = build_brand_pages(brands, evidence, clients)
    c_count = build_client_pages(clients)
    n_count = build_node_pages(regions)

    print(
        json.dumps(
            {
                "generatedBrandPages": b_count,
                "preservedHandcraftedBrandPages": 1,
                "generatedClientAndPlatformPages": c_count,
                "generatedRegionPages": n_count,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

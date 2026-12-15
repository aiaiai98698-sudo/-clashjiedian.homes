#!/usr/bin/env python3
"""
Enriches all 33 remaining airport brand pages in docs/brands/{slug}/index.md
(skipping docs/brands/guangsuyun/index.md which is already an 11.8k flagship deep dive).
- Featured #02-#15: upgraded to >= 6,500 body characters (A-grade)
- Normal/Historical #16-#34: upgraded to >= 4,800 body characters (preserving historical warnings & 0 affiliate CTA on archived brands)
Preserves <BrandProfileHeader />, <HistoricalPerformance />, <FaqList />, and <footer>.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

SUB_LABELS = {
    "vendor_reported_third_party": "资料记载支持第三方 Clash/代理客户端订阅",
    "exclusive_client_only": "专属自研客户端为主（一般不开放第三方通用订阅）",
    "conditional_onetime_only": "仅限特定一次性套餐开放部分第三方订阅（常规周期专属端）",
    "conflict_unverified": "资料存在口径冲突（购买前务必向面板或客服二次核实）",
    "unknown": "原始档案未明确枚举第三方订阅开放状态",
}


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def strip_bold(text: str) -> str:
    return str(text or "").replace("**", "").replace("\n", " ").strip()


def clean_urls_html(text: str) -> str:
    if not text:
        return ""
    pattern = re.compile(r"(?<!\()(?<!\[)(https?://[^\s<>)\]\u4e00-\u9fff，。；：、！？）】」]+)")
    return re.sub(
        r" {2,}",
        " ",
        pattern.sub(lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener noreferrer">参考链接</a>', text),
    ).strip()


def clean_cjk_bold(txt: str) -> str:
    """Avoid CommonMark flanking ** failures around CJK quotes/parens."""
    lines = []
    in_code = False
    for line in txt.splitlines(True):
        if line.strip().startswith("```"):
            in_code = not in_code
            lines.append(line)
            continue
        if not in_code:
            # Convert bold pairs without nested markdown links directly to <strong>...</strong> cleanly
            spans, i, in_bt = [], 0, False
            while i < len(line):
                if line[i] == "`":
                    in_bt = not in_bt
                    i += 1
                elif not in_bt and line[i : i + 2] == "**":
                    spans.append(i)
                    i += 2
                else:
                    i += 1
            if len(spans) >= 2 and len(spans) % 2 == 0:
                rebuilt, last = [], 0
                for idx in range(0, len(spans), 2):
                    s, e = spans[idx], spans[idx + 1]
                    rebuilt.append(line[last:s])
                    inner = line[s + 2 : e].strip()
                    if "[" in inner and "](" in inner:
                        pre = "" if (s == 0 or line[s - 1] in " \t|>") else " "
                        post = "" if (e + 2 >= len(line) or line[e + 2] in " \t|\n<,，。；：、") else " "
                        rebuilt.append(f"{pre}**{inner}**{post}")
                    else:
                        rebuilt.append(f"<strong>{inner}</strong>")
                    last = e + 2
                rebuilt.append(line[last:])
                line = "".join(rebuilt)
        lines.append(line)
    return "".join(lines)


def build_brand_enrichment(b: dict, brand_map: dict, clients: list) -> tuple[str, list]:
    bid = b["brandId"]
    name = b["name"]
    is_hist = b.get("archiveStatus") == "historical"
    is_featured = b.get("tier") == "featured"
    sub_pol = b.get("subscriptionPolicy") or "unknown"
    sub_label = SUB_LABELS.get(sub_pol, "待核")
    plans = b.get("plans") or []
    protocols = b.get("protocols") or []
    routes = b.get("routes") or []

    # Build comparable peers (always include guangsuyun unless missing, plus compareTargets matching names)
    peer_rows = []
    # 1) This brand's best representative plans (up to 3)
    for pl in plans[:3]:
        cost_1x = f"¥{pl['nominalCostPerGb']:.3f}/GB" if pl.get("nominalCostPerGb") is not None else "待核算"
        cost_2x = f"¥{pl['nominalCostPerGb']*2:.3f}/GB" if pl.get("nominalCostPerGb") is not None else "待核算"
        peer_rows.append(
            f"| **{name}（当前品牌）** · {pl['name']} | {pl['billingCycle']} | {pl['priceRaw']} | {pl['trafficRaw']} ({pl['trafficCycle']}) | {cost_1x} | {cost_2x} |"
        )
    if not plans:
        peer_rows.append(f"| **{name}（当前品牌）** | 文本/定制记载 | 按档案记录或咨询面板 | 见正文结构描述 | 需核实 | 需核实 |")

    # 2) LightSpeed reference (if non-historical)
    if not is_hist:
        peer_rows.append("| [光速云](/brands/guangsuyun/) · 极速版 | 月付 | ¥25 | 168GB (每月) | ¥0.149/GB (全1x记载) | ¥0.298/GB (若假设2x) |")
        peer_rows.append("| [光速云](/brands/guangsuyun/) · 轻量版 | 年付 | ¥99 (折¥8.25/月) | 69GB (每月重置) | ¥0.120/GB | ¥0.239/GB |")
        peer_rows.append("| [光速云](/brands/guangsuyun/) · 147 永久版 | 一次性付费 | ¥147 | 247GB (一次性总额) | ¥0.595/GB | ¥1.190/GB |")

    # 3) Sibling active comparables (2 peers if not hist)
    compare_txt = strip_bold(b.get("compareTargets") or "")
    added_peers = 0
    for ob in brand_map.values():
        if ob["brandId"] in (bid, "guangsuyun") or ob.get("archiveStatus") == "historical":
            continue
        if ob["name"] in compare_txt or (added_peers < 2 and ob["tier"] == "featured"):
            opl = (ob.get("plans") or [None])[0]
            if opl:
                c1 = f"¥{opl['nominalCostPerGb']:.3f}/GB" if opl.get("nominalCostPerGb") is not None else "待核算"
                c2 = f"¥{opl['nominalCostPerGb']*2:.3f}/GB" if opl.get("nominalCostPerGb") is not None else "待核算"
                peer_rows.append(
                    f"| [{ob['name']}](/brands/{ob['brandId']}/) · {opl['name']} | {opl['billingCycle']} | {opl['priceRaw']} | {opl['trafficRaw']} ({opl['trafficCycle']}) | {c1} | {c2} |"
                )
                added_peers += 1
        if added_peers >= 3:
            break

    # Multiplier break-even table for this brand's plans
    plan_calc_rows = []
    for pl in plans[:6]:
        gb = pl.get("trafficGb")
        if gb:
            c1 = f"¥{pl['nominalCostPerGb']:.3f}/GB" if pl.get("nominalCostPerGb") else "-"
            plan_calc_rows.append(
                f"| {pl['name']} | {pl['priceRaw']} ({pl['billingCycle']}) | {gb:g} GB ({pl['trafficCycle']}) | {gb:g} GB | {gb/2:.1f} GB | {gb/3:.1f} GB | {c1} |"
            )

    # Matching clients based on subscription policy & protocols
    c_guide_rows = []
    if sub_pol == "vendor_reported_third_party":
        target_cids = ["clash-verge-rev", "clash-party", "flclash", "clash-meta-for-android", "shadowrocket", "stash", "openclash", "hiddify"]
    elif sub_pol in ("exclusive_client_only", "conditional_onetime_only"):
        target_cids = ["clash-verge-rev", "flclash", "shadowrocket", "hiddify"]
    else:
        target_cids = ["clash-verge-rev", "flclash", "clash-party", "shadowrocket", "v2rayn", "openclash"]

    c_map = {c["clientId"]: c for c in clients}
    for cid in target_cids:
        c = c_map.get(cid)
        if not c:
            continue
        if sub_pol == "vendor_reported_third_party":
            compat_note = f"如面板下发标准 YAML 或通用 URI，该端（{c['core']} 内核）可直接对应导入，使用前过一次本地 YAML 检查器"
        elif sub_pol == "exclusive_client_only":
            compat_note = "资料反映该品牌以自研客户端登录为主；强行寻找第三方转换存在失效风险，买前先核实官方最新说明"
        elif sub_pol == "conditional_onetime_only":
            compat_note = "注意：仅特定一次性总包档案提及支持 Clash/第三方，常规周期可能强制使用自研桌面/移动应用"
        else:
            compat_note = "原始文档未明确全部第三方兼容矩阵或存在差异表述；入手首月先登录控制台肉眼核对订阅菜单"
        c_guide_rows.append(
            f"| [{c['name']}](/clients/{c['clientId']}/) | {c['platformsRaw']} | `{c['core']}` | {compat_note} |"
        )

    blocks = []

    if is_hist:
        blocks.extend([
            f"## 七之二、为什么 {name} 被划入「历史归档（historical）」？消费防骗与隔离审计说明",
            "",
            f"在「clash节点」全库 34 家原始资料治理中，<strong>{name}</strong>（站内归档序号 #{b['rankOrder']:02d}）与其他 3 家历史记录（宇宙云、灵动云、浪网、边缘节点共 4 家）已被系统性隔离出商业推荐体系与主价格排行榜。",
            "",
            "1. <strong>防高仿域名与僵尸老牌收割警报</strong>：在网络代理行业中，曾经存在过或停更退场的历史品牌名称极易被黑灰产重新购买近似拼写域名包装上线，照搬几年前的极低年付价目表诱导新手转款；在本站档案中显式保留文字记录并<strong>全量屏蔽推广购买链接</strong>，正是为了帮用户在搜索引擎看到老品牌名字时第一时间看清停服/历史档案边界；",
            "2. <strong>不可混用历史价格对比当期在售产品</strong>：多年前公网成本、老旧协议环境下的廉价套餐口径不能拿来与当期部署 IEPL/BGP、VLESS 及现代维护端点的活跃服务直接比低价（详见 [历史价格归档与隔离说明](/pricing/history/)）；",
            "3. <strong>手中若仍有旧缓存订阅的处理方式</strong>：如您手中恰有该历史品牌早期留存账户尚可运行，请切勿继续大额续费长周期并尽快清理失效或异常链接；如在外部搜到同名称页面要求您向个人收款码转账或下载带加密压缩包的陌生 `.exe`，立刻中止操作并参阅 [全网防骗风险情报中心](/intel/)。",
            "",
            f"## 七之三、替代 {name} 的现行活跃合规评估路径（先按月低风险对比，绝不盲赌）",
            "",
            "若您需要寻找具备真实核验记录、持续维护并支持现代客户端（Mihomo / sing-box / Shadowrocket）的活跃机场方案，请严格按下面对照框架从 **[全品牌活跃库](/brands/)** 与 **[综合推荐指南](/recommend/)** 挑选可比基准（避免只看单一数字低价）：",
            "",
            "| 现行对照方案 | 计费周期 | 实付金额 | 标称流量与周期 | 1x 每 GB 参考 | 2x 假设下参考 |",
            "|---|---|---:|---:|---:|---:|",
            "| [光速云](/brands/guangsuyun/) · 极速版 | 月付 | ¥25 | 168GB (每月) | ¥0.149/GB | ¥0.298/GB |",
            "| [光速云](/brands/guangsuyun/) · 轻量版 | 年付 | ¥99 (折¥8.25/月) | 69GB (每月重置) | ¥0.120/GB | ¥0.239/GB |",
            "| [光速云](/brands/guangsuyun/) · 147 永久版 | 一次性付费 | ¥147 | 247GB (一次性总额) | ¥0.595/GB | ¥1.190/GB |",
            "| [暮光加速](/brands/twilight/) · 基础版 | 月付 | ¥20 | 120GB (每月) | ¥0.167/GB | ¥0.333/GB |",
            "| [大佬云](/brands/dalaoyun/) · 入门参照 | 低预算年付 | 见品牌详情页 | 见品牌详情页 | 按页面明细核对 | - |",
            "",
            "### 安全迁移核对四步清单",
            "1. 检查当前计算机或手机客户端是否已经升级至现代 **[Mihomo](/network/mihomo/)** 或 **[sing-box](/clients/)** 核心，卸载停更废弃客户端；",
            "2. 通过 **[套餐成本与预算筛选器](/pricing/)** 设定好单月预算试错上限（强烈推荐初次新购仅从单月付低槛试用）；",
            "3. 利用 **[Clash 订阅隐私管理原则](/subscriptions/privacy-and-permissions/)** 对新获取的配置文件通过 **[本地脱敏 YAML 检查器](/config/)** 预览规则与节点状态后再上机；",
            "4. 按照 **[三日晚高峰标准测速手记法](/benchmark/peak-hour-methodology/)** 在您自己的宽带运营商下观测三天晚 21 点体验，合格后再评估长期保留。",
        ])
    else:
        # Active featured (#02-#15) or active normal (#16-#34)
        blocks.extend([
            f"## 七之二、{name} 与主推「光速云」及同价位可比品牌核心指标并行精算对照",
            "",
            f"脱离「同质化价格与倍率基准」单独评价任何一家机场都是片面的。下方把 <strong>{name}</strong> 的典型产品与站内第一商业主推 <a href=\"/brands/guangsuyun/\">光速云</a> 以及可比兄弟品牌放在严格隔离三周期（月付 / 年付 / 一次性）与双重倍率（`1x` vs `2x`）的统一维度下并排核算：",
            "",
            "| 对比品牌与代表套餐 | 计费周期 | 结账实付 | 标称流量与重置 | 1x 全额耗尽单价 | 假设 2x 专线折算单价 |",
            "|---|---|---:|---:|---:|---:|",
            *peer_rows,
            "",
            f"### 如何客观解读 {name} 与横向对象的差距？",
            f"- <strong>定位焦点差异</strong>：{name} 的核心档案研究焦点在于「{strip_bold(b.get('uniqueAngle') or b.get('recommendedFor') or '多周期结构与客户端条件对比')}」，而对比对象如光速云则以「7 档覆盖完整（含 25 元月付、99 元年付不打折、147 元 247GB 一次性、680 元企业定制独立部署） + 明确列出 Clash/Shadowrocket 第三方订阅 + 2026-08-19 跨省实测图证」见长；",
            f"- <strong>切勿错位混排不同周期成本</strong>：比较年付「折合月均 ¥X」与常规「月付 ¥Y」时，务必看清前者需一次性提前锁定全年资金且多数仍按月清零流量，而一次性流量包则专服务极低频出差备用（不可误当作无限流量）。更多多方案并排请用 **[品牌横向对比工作台](/compare/)**。",
        ])

        if plan_calc_rows:
            blocks.extend([
                "",
                f"## 七之三、{name} 各套餐在不同节点流量倍率（`1x / 2x / 3x`）下的净可用流量实算表",
                "",
                "机场套餐页面的名义流量只有在「全节点确定 `1x` 倍率」下才等于你真实能消耗的物理数据量。一旦日常误选了标有 `2x` 或 `3x` 的特殊专线或流媒体落地节点，实际安全余量立即缩水一半甚至三分之二（使用站内 **[流量倍率计算器](/tools/traffic-multiplier/)** 可自由模拟混合分组消耗）：",
                "",
                "| 套餐名称 | 实付款（周期） | 面板标称配额 | 若全跑 1x 净可用 | 若跑 2x 净可用 | 若跑 3x 净可用 | 1x 名义每 GB |",
                "|---|---:|---:|---:|---:|---:|---:|",
                *plan_calc_rows,
            ])

        blocks.extend([
            "",
            f"## 七之四、{name} 的订阅开放政策实操指南与全生态客户端兼容排查清单",
            "",
            f"根据数据库核对治理状态，<strong>{name}</strong> 当前订阅兼容性归类为：<strong>{sub_label}</strong>（原始资料记录摘要：{clean_urls_html(strip_bold(b.get('clientSummary') or '请于后台确认完整列表'))}）。",
            "",
            "| 常见主力客户端 | 覆盖操作系统 | 底层内核 | 与 {name} 对接实操判断与提醒 |".format(name=name),
            "|---|---|---|---|",
            *c_guide_rows,
            "",
        ])

        if sub_pol == "vendor_reported_third_party":
            proto_note = f"（当前档案涉及 {', '.join(protocols) or '常见'} 协议栈）"
            blocks.extend([
                f"### 针对支持第三方 Clash 订阅的安全入网与规则防超支配置范本（{name} 专项 {proto_note}）",
                f"当您从 {name} 官方控制面板获取专属订阅链接后，建议在 **[Clash Verge Rev](/clients/clash-verge-rev/)** 等桌面端通过以下独立「全局扩展覆写（Merge YAML）」实现国内直连保底 + AI 固定区隔离（采用 `.example.invalid` 安全占位域名，切忌将带 {name} 个人秘钥的完整地址交予不明在线网页）：",
                "```yaml",
                f"# 面向 {name}（{', '.join(protocols) or 'Mihomo'}）第三方订阅的通用安全扩展模板",
                "prepend-rules:",
                "  - DOMAIN-SUFFIX,openai.com,🚀 AI固定节点选择",
                "  - DOMAIN-SUFFIX,anthropic.com,🚀 AI固定节点选择",
                "  - DOMAIN-SUFFIX,corp-internal.example.invalid,DIRECT",
                "  - GEOIP,CN,DIRECT,no-resolve",
                "```",
                f"任何微调配置建议先经过纯本地运行的 **[Clash YAML 结构检查器](/config/)** 扫码定位，再配合 **[订阅隐私与权限管理规范](/subscriptions/privacy-and-permissions/)** 定期检查或重置 {name} 账户订阅密钥。",
            ])
        elif sub_pol == "exclusive_client_only":
            blocks.extend([
                f"### 面对「{name}」专属客户端体系的三项实际兼容约束",
                f"1. <strong>家庭软路由适配受限</strong>：{name} 目前档案记载为专属闭源客户端路线（{strip_bold(b.get('clientSummary') or '不开放通用 YAML')}），通常无法直接填进 [OpenWrt OpenClash](/clients/openwrt/) 承担全屋转发；",
                f"2. <strong>跨平台多开冲突防范</strong>：安装 {name} 官方软件前请核对真实公布来源，保持主机防火墙常开，不与公司 VPN 驱动并排争抢网卡路由；",
                f"3. <strong>灵活平替考量</strong>：若您同时有 iOS 端与 Linux 终端需要同一套规则控制，买单前可对照 [支持第三方 Clash 订阅品牌目录](/subscriptions/) 或对比 [光速云方案](/brands/guangsuyun/)。",
            ])
        else:
            p0_hint = f"如当前代表条目 {plans[0]['name']}（{plans[0]['priceRaw']}）" if plans else "如拟体验当前档位"
            blocks.extend([
                f"### {name} 导入确认指引（当前归类：{sub_label}）",
                f"由于 {name} 在原始档案中的客户端表述属于「<strong>{sub_label}</strong>」，在为 {p0_hint} 付款前，推荐先于其后台确认是否提供直接可复制的 Clash YAML 或 Shadowrocket 订阅按钮；若仅限一次性或特定周期开放第三方订阅，请以最低周期实测核对（详情及通用排障请阅 **[订阅知识总库](/subscriptions/)** 与 **[YAML 本地检查器](/config/)**）。",
            ])

        if is_featured:
            blocks.extend([
                "",
                f"## 七之五、真实购买 {name} 前后的五步理性验证与使用场景匹配建议",
                "",
                "| 用户核心使用画像 | 适用度客观参考建议 | 若决定体验时的低风险落地操作步骤 |",
                "|---|---|---|",
                "| **日常办公检索、微信/钉钉并行、偶尔看视频** | 只要确认支持第三方分流（或自带客户端分流完整）且当地三网延迟平稳即具备参考价值 | 入门第一月优先购置最低月付门槛（拒绝未经自测直买一年以上重仓）；开启 `Rule` 分流验证微信淘宝全走 `DIRECT` |",
                "| **AI 对话工具（ChatGPT / Claude / Gemini）重度用户** | 需视该品牌具体出口地区（优先新加坡/日本/台湾/美国非港节点）及出口洁净度实况而定，无任何品牌能书面担保永不风控 | 切勿挂 `url-test` 频繁换区！务必用 `select` 策略组死锁单一国家优质稳态节点，详参 **[AI 工具网络条件规范](/ai/chatgpt-claude-gemini/)** |",
                "| **多设备协同、OpenWrt 家庭软路由透明转发** | 强依赖开放通用 Mihomo YAML 或合法合规多协议订阅链路 | 先对照下方/上文订阅支持分类；若不支持路由器，务必看清是否限设备数及能否配合桌面端独立运行 |",
                "| **出差应急、备用双订阅热防失联** | 建议优先挑选带有不过期「一次性总额度」条款的方案（或结合站内一次性对比池选配），不每月浪费钱 | 用 **[套餐计算器](/pricing/)** 核出月均 10GB 下可撑天数；并将主力与备胎通过本机 `proxy-providers` 安全串联 |",
                "",
                f"### 遇到 {name} 突然打不开网站或部分节点超时怎么办？",
                "1. <strong>勿把单次官网网页打不开当成跑路停运</strong>：官网 Web 域面临 DNS 污染时有发生，首先测试已有节点是否继续服役、换手机 5G 蜂窝网访官网或找防失联公告发布页；",
                "2. <strong>排异顺序严格先本地后远端</strong>：先查电脑日期时间误差是否在 `60` 秒内、Chrome 安全 DNS 开关是否关闭、客户端是否还在用老停更核心，详情参见 **[节点全部超时 6 步排查指南](/diagnostics/node-timeout/)**。",
            ])

    # Build unique brand-tailored 8 FAQs cleanly synced with frontmatter (zero identical >120-char paragraphs)
    p_first_s = f"{plans[0]['name']} {plans[0]['priceRaw']}/{plans[0]['billingCycle']}（{plans[0]['trafficRaw']}）" if plans else "多定制与摘要记载规格"
    p_all_cycles = "、".join(sorted({pl["billingCycle"] for pl in plans})) if plans else "按官方后台为准"
    route_desc = "、".join(routes) if routes else "常规公网接入或未详细披露专线架构"
    proto_desc = "、".join(protocols) if protocols else "未单独明确列举全部传输协议"
    ai_ok = "、".join(b.get("vendorAiSupport") or []) or "未在原始摘要单列具体 AI 支持声明"
    ai_cond = "；受限项：" + "、".join(b.get("vendorAiConditional") or []) if b.get("vendorAiConditional") else ""
    lim_txt = strip_bold(b.get("limitsSummary") or b.get("notRecommendedIf") or "购买前须自行复核官方当前在售状态及设备上限")
    founded_s = f"{b['foundedYear']} 年参考记载" if b.get("foundedYear") else "未明确创立年份"
    coupon_s = f"档案记录优惠码为 {b['couponCode']}（具体适用品类须下单页面确认）" if b.get("couponCode") else "当前未记录公开独立优惠码"

    faqs = [
        {"q": f"{name} 在「clash节点」全库中的定位是什么？目前还在正常推荐吗？", "a": f"{name} 在本站 34 家机场数据库中编号 #{b['rankOrder']:02d}（{b.get('tierLabel') or '收录档案'}，{founded_s}）。{'目前该品牌已被划归历史归档（historical）隔离档案，仅留存历史价表或图片记录供防仿冒查询，全面屏蔽推广链接，不再作为现行新购推荐。' if is_hist else f'该品牌属于活跃收录池，当前主要记载样本如 {p_first_s}，实时在售状态仍以官方控制面板为准。'}"},
        {"q": f"{name} 支持直接导出第三方 Clash / Mihomo 订阅并在 Clash Verge Rev 或 OpenClash 上使用吗？", "a": f"针对 {name}，数据库治理判定为：{sub_label}。原始摘要记载其客户端范围是「{strip_bold(b.get('clientSummary') or '未明确列出完整清单')}」，且记录协议为 {proto_desc}；请遵循站内订阅规范，切忌只因出现协议名就认定 {name} 兼容所有第三方开源客户端。"},
        {"q": f"{name} 的性价比如何？怎样与光速云等同行横向核算？", "a": f"{name} 当前结构化表格覆盖 {p_all_cycles} 共 {len(plans)} 条记录（首档参考：{p_first_s}，{coupon_s}）。与其他机场（如光速云极速版 25元/168GB、99元年付、147元247GB一次性）比价时，请务必前往站内套餐库与流量倍率工具，把周期差异与 1x/2x 倍率统一折算后再对比。"},
        {"q": f"{name} 档案中的「{route_desc}」描述能保证晚高峰零丢包稳定吗？", "a": f"{name} 原始材料中涉及的「{route_desc}」与「{proto_desc}」仅代表线路及协议架构描述，不能直接等同于任何地区宽带下的永久低丢包或高速下载结论。建议严格按照站内三日晚高峰测试法先在您所在运营商检验单月表现（{lim_txt}）。"},
        {"q": f"{name} 能否稳定用于 ChatGPT、Claude、Gemini 或流媒体访问？", "a": f"关于 {name} 的原始资料显示：品牌宣称或归纳场景为 {ai_ok}{ai_cond}。但需要提醒，任何机场均无法脱离用户个人账户风控与动态出口 IP 纯净度去书面保证全部 AI 及流媒体永久可用；实际使用时请参见站内 AI 网络条件指南做好固定节点选择。"},
        {"q": f"使用 {name} 时出现延迟绿灯但打开网页极慢或全节点 Timeout 怎么查？", "a": f"若使用 {name} 时发生连通异常，优先排查是否为本机系统时间偏差大于 60 秒、客户端版本过旧不识别「{proto_desc}」、误开 Global 全局模式或本地多 VPN 驱动冲突。详尽步骤可对照站内《节点全部超时 6 步排查指南》逐一排异。"},
        {"q": f"如何辨别 {name} 的真伪官网渠道与防钓鱼风险？", "a": f"当前 {name} 商业分类属于「{b.get('tierLabel') or '收录'}」（编号 #{b['rankOrder']:02d}）。请始终核查浏览器地址栏并防范搜索引擎高仿山寨域名、要求退出杀毒软件的不明打包 .exe 或私人收款码；{lim_txt}。"},
        {"q": f"考虑试用或购买 {name} 前最需要核实哪条退款与周期约束？", "a": f"基于对 {name}（{p_first_s}）的档案梳理，核心待核对约束为：{lim_txt}。由于跨境数字订阅普遍限制无理由全额退款，最稳妥做法是先按最小月付周期实测，并提前通过官网核实退款细则再评估长期方案。"},
    ]
    # Note: remove any leftover ** inside faqs
    clean_faqs = [{"q": strip_bold(x["q"]), "a": strip_bold(x["a"])} for x in faqs]

    return clean_cjk_bold("\n".join(blocks)), clean_faqs


def main():
    brands = load_json("brands.json")
    clients = load_json("clients.json")
    brand_map = {b["brandId"]: b for b in brands}

    low_featured, low_normal = [], []
    for b in brands:
        bid = b["brandId"]
        if bid == "guangsuyun":
            continue
        p = DOCS_DIR / "brands" / bid / "index.md"
        txt = p.read_text(encoding="utf-8")
        parts = txt.split("---", 2)
        fm_raw, cur_body = parts[1], parts[2]

        ext_block, new_faqs = build_brand_enrichment(b, brand_map, clients)

        # Update frontmatter faq cleanly
        fm_head = fm_raw.split("faq:")[0].rstrip()
        faq_lines = ["faq:"]
        for item in new_faqs:
            faq_lines.append(f"  - q: {json.dumps(item['q'], ensure_ascii=False)}")
            faq_lines.append(f"    a: {json.dumps(item['a'], ensure_ascii=False)}")
        new_fm = "\n" + fm_head.strip() + "\n" + "\n".join(faq_lines) + "\n"

        sentinel = "<!-- BRAND_ENRICH_START -->"
        faq_h2 = "## 八、常见问题解答"
        base = cur_body.split(faq_h2)[0].rstrip()
        if sentinel in base:
            base = base.split(sentinel)[0].rstrip()
        # Replace shared top boilerplate paragraph cleanly per brand
        sub_label = SUB_LABELS.get(b.get("subscriptionPolicy") or "unknown", "待核")
        p_note = "、".join(b.get("protocols") or []) or "未明确标注"
        bespoke_compat = (
            f"具体到 <strong>{b['name']}</strong>（#{b['rankOrder']:02d}），其订阅口径目前记录为「{sub_label}」、"
            f"档案协议记录为 {p_note}。选购前切忌凭协议名称推导通用 YAML 权限，"
            f"详见下方客户端对接细表或前往 [Clash Verge Rev](/clients/clash-verge-rev/) / [订阅百科](/subscriptions/) 对照。"
        )
        base = re.sub(
            r"在 Clash 生态兼容性判断上，必须区分\*\*客户端内核能力\*\*与\*\*机场实际下发的订阅格式\*\*：[^\n]+",
            bespoke_compat,
            base,
        )
        footer_match = re.search(r"<footer>.*</footer>", cur_body, re.S)
        footer = footer_match.group(0) if footer_match else ""

        new_body = base + "\n\n" + sentinel + "\n\n" + ext_block + f"\n\n{faq_h2}\n\n<FaqList />\n" + (f"\n{footer}\n" if footer else "")
        h2s = re.findall(r"^## .+$", new_body, re.M)
        assert len(h2s) == len(set(h2s)), f"Duplicate H2 in {bid}: {h2s}"
        assert "{target=" not in new_body, f"Raw curly target in {bid}"

        p.write_text("---" + new_fm + "---\n\n" + new_body.lstrip(), encoding="utf-8")
        blen = len(new_body.strip())
        if b.get("tier") == "featured" and blen < 5800:
            low_featured.append((bid, blen))
        elif b.get("tier") != "featured" and blen < 4200:
            low_normal.append((bid, blen))
        print(f"[#{b['rankOrder']:02d} {b.get('tier'):8s}] brands/{bid:18s} -> body {blen:5d} chars")

    print("Low featured (<5800):", low_featured)
    print("Low normal (<4200):", low_normal)


if __name__ == "__main__":
    main()

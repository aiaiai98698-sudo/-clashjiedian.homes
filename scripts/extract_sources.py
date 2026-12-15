#!/usr/bin/env python3
"""
Deterministic extractor for clash节点 unified JSON data layer.
Reads the 9 reference TXT files and 2 visual evidence directories passed via CLI/env
and writes normalized JSON datasets into ./data/ plus copied read-only evidence assets
into ./docs/public/evidence/.
"""
import argparse
import json
import os
import re
import shutil
from pathlib import Path


def clean_md_code(s: str) -> str:
    return s.strip().strip("`").strip()


def parse_markdown_table(lines: list[str]) -> list[dict[str, str]]:
    rows = []
    headers = []
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not headers:
            headers = cells
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        while len(cells) < len(headers):
            cells.append("")
        rows.append(dict(zip(headers, cells[: len(headers)])))
    return rows


def extract_brands(brand_txt_path: Path, guangsuyun_txt_path: Path) -> tuple[list[dict], list[dict], list[dict]]:
    text = brand_txt_path.read_text(encoding="utf-8")
    # Split by brand headings: ## 01｜光速云 · 第一主推 ... up to ## 附录 A
    appendix_idx = text.find("## 附录 A｜")
    body = text[:appendix_idx] if appendix_idx != -1 else text

    pattern = re.compile(r"^## (\d{2})｜(.+?) · (第一主推|重点商业推荐|其他收录)\s*$", re.M)
    matches = list(pattern.finditer(body))

    brands = []
    plans = []
    conflicts = []

    raw_price_row_count = 0

    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[start:end]

        rank_order = int(m.group(1))
        name = m.group(2).strip()
        tier_label = m.group(3).strip()

        slug_m = re.search(r"\*\*实体 ID：\*\*\s*`([^`]+)`", chunk)
        slug = slug_m.group(1).strip() if slug_m else f"brand-{rank_order}"

        status_m = re.search(r"\*\*档案状态：\*\*\s*([^｜\n]+)", chunk)
        archive_status = status_m.group(1).strip() if status_m else "待核实"

        # Section A
        title_m = re.search(r"- \*\*Title 候选：\*\*\s*(.+)", chunk)
        h1_m = re.search(r"- \*\*H1 候选：\*\*\s*(.+)", chunk)
        desc_m = re.search(r"- \*\*Meta Description 候选：\*\*\s*(.+)", chunk)
        angle_m = re.search(r"- \*\*信息增量：\*\*\s*(.+)", chunk)

        # Section B
        sec_b_m = re.search(r"### B\. Answer-First 品牌介绍[^\n]*\n+(.*?)(?=\n### C\.)", chunk, re.S)
        answer_first = sec_b_m.group(1).strip() if sec_b_m else ""

        # Section C facts table
        sec_c_m = re.search(r"### C\. GEO 实体事实表与语义关系\s*\n+(.*?)(?=\n\*\*引用方式)", chunk, re.S)
        facts = parse_markdown_table(sec_c_m.group(1).splitlines()) if sec_c_m else []

        facts_map = {}
        for f in facts:
            fid = clean_md_code(f.get("事实 ID", ""))
            suffix = fid.split("-")[-1] if "-" in fid else fid
            facts_map[suffix] = {
                "factId": fid,
                "relation": f.get("实体关系 / 属性", ""),
                "value": f.get("资料支持的值与适用范围", ""),
                "status": f.get("状态", ""),
            }

        # Section D keywords
        sec_d_m = re.search(r"### D\. 关键词矩阵与搜索意图[^\n]*\n+(.*?)(?=\n> 关键词是选题储备)", chunk, re.S)
        kw_rows = parse_markdown_table(sec_d_m.group(1).splitlines()) if sec_d_m else []
        keywords = []
        for kr in kw_rows:
            kws = [k.strip() for k in re.split(r"[、，,]", kr.get("关键词", "")) if k.strip()]
            for k in kws:
                keywords.append({
                    "keyword": k,
                    "intent": kr.get("搜索意图", ""),
                    "targetAnchor": clean_md_code(kr.get("建议归属", "")),
                })

        # Section F Q&As
        sec_f_m = re.search(r"### F\. AEO 自然语言问题与直接答案\s*\n+(.*?)(?=\n### G\.)", chunk, re.S)
        qas = []
        if sec_f_m:
            qa_matches = re.finditer(r"\*\*Q\d+\.\s*(.+?)\*\*\s*\n+(.+?)(?=\n\*\*Q\d+\.|\Z)", sec_f_m.group(1), re.S)
            for qm in qa_matches:
                qas.append({
                    "question": qm.group(1).strip(),
                    "answer": re.sub(r"\s+", " ", qm.group(2).strip()),
                })

        # Section G thesis & readers
        thesis_m = re.search(r"- \*\*文章独立论点：\*\*\s*(.+)", chunk)
        reader_m = re.search(r"- \*\*推荐读者：\*\*\s*(.+)", chunk)
        avoid_m = re.search(r"- \*\*不宜直接推荐的情况：\*\*\s*(.+)", chunk)
        compare_m = re.search(r"- \*\*横向研究：\*\*\s*(.+)", chunk)

        # Section H raw archive
        sec_h_idx = chunk.find("### H. 原始资料归档")
        sec_h = chunk[sec_h_idx:] if sec_h_idx != -1 else ""

        # Extract registration URL(s)
        reg_urls = []
        for rm in re.finditer(r"\*\*(?:注册链接|推广入口[A-Z]?|历史注册链接|推广链接候选[A-Z]?)[：:]?\*\*[：:]?\s*`?([^`\s\n]+)`?", sec_h):
            u = rm.group(1).strip()
            if u.startswith("http"):
                reg_urls.append(u)
        # Also from facts_map entry
        entry_val = facts_map.get("entry", {}).get("value", "")
        entry_urls = re.findall(r"https?://[^\s`，；;]+", entry_val)
        for u in entry_urls:
            if u not in reg_urls:
                reg_urls.append(u)

        # Normalize primary affiliate URL (fixing kuaili double https://https:// while keeping raw)
        primary_url = reg_urls[0] if reg_urls else ""
        if primary_url.startswith("https://https://"):
            primary_url = primary_url.replace("https://https://", "https://", 1)
        # For kuaili, prefer clean URL if available in reg_urls
        for u in reg_urls:
            if not u.startswith("https://https://"):
                primary_url = u
                break

        # Extract all price tables in Section H (including 套餐价格, 03. 套餐价格, and 历史补充套餐)
        brand_plans = []
        price_table_matches = list(re.finditer(r"#### (?:03\.\s*)?(套餐价格[^\n]*|历史补充套餐[^\n]*)\s*\n+(.*?)(?=\n#### [^\n]+|\n---|\Z)", sec_h, re.S))
        for pm in price_table_matches:
            table_heading = pm.group(1).strip()
            is_historical_table = "历史" in table_heading or "historical" in archive_status or "历史档案" in archive_status
            # Split into sub-tables if ##### headings exist (e.g., Roxi VIP / SVIP)
            sub_chunks = re.split(r"\n##### [^\n]+\n+", pm.group(2))
            for sub_c in sub_chunks:
                table_rows = parse_markdown_table(sub_c.splitlines())
                for r_idx, row in enumerate(table_rows):
                    price_raw = row.get("价格（CNY）", "").strip()
                    if not price_raw and "¥" not in str(row):
                        continue
                    raw_price_row_count += 1
                    price_num = None
                    pm_num = re.search(r"(\d+(?:\.\d+)?)", price_raw)
                    if pm_num:
                        price_num = float(pm_num.group(1))

                    traffic_raw = row.get("流量", "").strip()
                    traffic_cycle = row.get("流量周期", "").strip()
                    # Fix shifted missing-traffic cell (e.g. 灵动云·至尊 / 浪网 入门)
                    if traffic_raw in ("每月", "一次性") and not traffic_cycle:
                        traffic_cycle = traffic_raw
                        traffic_raw = ""

                    traffic_gb = None
                    tm_num = re.search(r"(\d+(?:\.\d+)?)\s*(TB|T|GB|G)", traffic_raw, re.I)
                    if tm_num:
                        val = float(tm_num.group(1))
                        unit = tm_num.group(2).upper()
                        traffic_gb = round(val * 1024, 2) if unit.startswith("T") else val

                    cycle = row.get("计费方式", "").strip()
                    plan_name = row.get("套餐名称", "").strip()

                    # Compute nominal monthly & per-GB only when valid
                    monthly_equiv = round(price_num / 12, 2) if (price_num is not None and cycle == "年付") else None
                    nominal_per_gb = None
                    if price_num is not None and traffic_gb and traffic_gb > 0:
                        if cycle == "月付" and "每月" in traffic_cycle:
                            nominal_per_gb = round(price_num / traffic_gb, 3)
                        elif cycle == "年付" and "每月" in traffic_cycle:
                            nominal_per_gb = round(price_num / (traffic_gb * 12), 3)
                        elif cycle == "季付" and "每月" in traffic_cycle:
                            nominal_per_gb = round(price_num / (traffic_gb * 3), 3)
                        elif cycle == "半年付" and "每月" in traffic_cycle:
                            nominal_per_gb = round(price_num / (traffic_gb * 6), 3)
                        elif cycle == "一次性付费" or "一次性" in traffic_cycle:
                            nominal_per_gb = round(price_num / traffic_gb, 3)

                    plan_id = f"{slug}-plan-{len(brand_plans)+1}"
                    plan_obj = {
                        "planId": plan_id,
                        "brandId": slug,
                        "brandName": name,
                        "name": plan_name,
                        "billingCycle": cycle,
                        "priceCny": price_num,
                        "priceRaw": price_raw,
                        "trafficRaw": traffic_raw if traffic_raw else None,
                        "trafficGb": traffic_gb,
                        "trafficCycle": traffic_cycle if traffic_cycle else None,
                        "monthlyEquivalentCny": monthly_equiv,
                        "nominalCostPerGb": nominal_per_gb,
                        "isHistorical": is_historical_table,
                        "saleStatus": "historical" if is_historical_table else "unverified_vendor_record",
                        "sourceTable": table_heading,
                    }
                    brand_plans.append(plan_obj)
                    plans.append(plan_obj)

        # Extract historical speedtest table in Section H if present
        perf_rows = []
        perf_m = re.search(r"#### 历史测速资料[^\n]*\n+(?:[^\n]*\n)*?(\| 地区 \|.*?\n(?:\|[^\n]+\n)+)", sec_h)
        if perf_m:
            raw_perf = parse_markdown_table(perf_m.group(1).splitlines())
            for pr in raw_perf:
                region_name = pr.get("地区", "").strip()
                lat = pr.get("延迟", "").strip()
                dl = pr.get("下载", "").strip()
                if region_name and region_name != "暂无测速数据" and lat not in ("—", "", "-"):
                    perf_rows.append({
                        "region": region_name,
                        "latencyMs": int(re.search(r"\d+", lat).group()) if re.search(r"\d+", lat) else None,
                        "downloadMbps": int(re.search(r"\d+", dl).group()) if re.search(r"\d+", dl) else None,
                    })

        # Extract AI & streaming vendor-reported support
        ai_support = []
        ai_conditional = []
        ai_sec_m = re.search(r"#### AI 与流媒体资料[^\n]*\n+(.*?)(?=\n####|\n---|\Z)", sec_h, re.S)
        if ai_sec_m:
            ai_text = ai_sec_m.group(1)
            sup_m = re.search(r"资料记载支持：([^\n]+)", ai_text)
            cond_m = re.search(r"资料记载视节点而定：([^\n]+)", ai_text)
            if sup_m:
                ai_support = [x.strip() for x in sup_m.group(1).split("、") if x.strip() and "未提供" not in x]
            if cond_m:
                ai_conditional = [x.strip() for x in cond_m.group(1).split("、") if x.strip() and "未提供" not in x]

        # Extract coupon code
        coupon_code = None
        offer_text = facts_map.get("offer", {}).get("value", "")
        cm = re.search(r"优惠码\s*`?([A-Za-z0-9_-]+)`?", offer_text)
        if cm:
            coupon_code = cm.group(1)
        elif "邀请码 leon" in offer_text:
            coupon_code = "leon (邀请码)"

        # Extract founding year
        year_m = re.search(r"(20\d{2})\s*年(?:开始)?运营", offer_text + " " + sec_h)
        founded_year = int(year_m.group(1)) if year_m else None

        # Extract features bullets
        feat_m = re.search(r"#### (?:品牌特征|核心特色)[^\n]*\n+(.*?)(?=\n####|\n---|\Z)", sec_h, re.S)
        features = []
        if feat_m:
            features = [re.sub(r"^-\s*", "", l).strip() for l in feat_m.group(1).splitlines() if l.strip().startswith("-")]

        # Extract protocols & route types from facts_map.network
        net_val = facts_map.get("network", {}).get("value", "")
        protocols = []
        for p_name in ["VLESS-Reality", "VLESS", "Trojan", "Shadowsocks", "Hysteria 2", "VMess"]:
            if p_name in net_val or p_name in sec_h:
                if p_name == "VLESS" and "VLESS-Reality" in protocols:
                    continue
                protocols.append(p_name)

        routes = []
        for r_name in ["IEPL", "IPLC", "BGP", "内网穿透专线", "企业级内网专线", "原生IP", "住宅IP", "中转"]:
            if r_name in net_val or r_name in sec_h:
                routes.append(r_name)

        # Client subscription policy
        client_val = facts_map.get("client", {}).get("value", "")
        if "不提供订阅链接" in client_val or "不提供第三方订阅" in client_val or "不提供订阅" in client_val:
            sub_policy = "exclusive_client_only"
        elif "仅限一次性订阅" in client_val:
            sub_policy = "conditional_onetime_only"
        elif "Clash" in client_val or "第三方订阅" in client_val or "通用订阅" in client_val:
            if "冲突" in client_val or "说法不同" in client_val:
                sub_policy = "conflict_unverified"
            else:
                sub_policy = "vendor_reported_third_party"
        else:
            sub_policy = "unknown"

        is_historical_brand = "历史档案" in archive_status
        brands.append({
            "brandId": slug,
            "rankOrder": rank_order,
            "name": name,
            "tier": "primary" if tier_label == "第一主推" else ("featured" if tier_label == "重点商业推荐" else "general"),
            "tierLabel": tier_label,
            "canonicalUrl": f"/brands/{slug}/",
            "foundedYear": founded_year,
            "archiveStatus": "historical" if is_historical_brand else "user_supplied",
            "archiveStatusLabel": "历史档案（现行在售未核验）" if is_historical_brand else "资料收录（在售与实测独立管理）",
            "seoTitle": (title_m.group(1).replace("｜{{SITE_NAME}}", "").strip() if title_m else f"{name}机场评测与套餐价格"),
            "h1": h1_m.group(1).strip() if h1_m else f"{name}机场评测",
            "metaDescription": desc_m.group(1).strip() if desc_m else "",
            "uniqueAngle": angle_m.group(1).strip() if angle_m else "",
            "thesis": thesis_m.group(1).strip() if thesis_m else "",
            "recommendedFor": reader_m.group(1).strip() if reader_m else "",
            "notRecommendedIf": avoid_m.group(1).strip() if avoid_m else "",
            "compareTargets": compare_m.group(1).strip() if compare_m else "",
            "answerFirst": answer_first,
            "affiliateUrl": primary_url,
            "rawAffiliateUrls": reg_urls,
            "couponCode": coupon_code,
            "offerSummary": offer_text,
            "subscriptionPolicy": sub_policy,
            "clientSummary": client_val,
            "protocols": protocols,
            "routes": routes,
            "networkSummary": net_val,
            "limitsSummary": facts_map.get("limits", {}).get("value", ""),
            "features": features,
            "planCount": len(brand_plans),
            "plans": brand_plans,
            "historicalSpeedtest20261019": perf_rows,
            "vendorAiSupport": ai_support,
            "vendorAiConditional": ai_conditional,
            "facts": facts,
            "keywords": keywords,
            "qas": qas,
        })

    # Add Guangsuyun specific detail from 主推光速云品牌信息.txt
    gsy_text = guangsuyun_txt_path.read_text(encoding="utf-8")
    conflicts.append({
        "conflictId": "guangsuyun-tier-count",
        "brandId": "guangsuyun",
        "description": "主推光速云品牌信息.txt 仅载 4 档套餐（147永久/99轻量/25极速/680定制），而 V2.2 清单载有完整 7 档（另含流光 34/量子 68/无界 138）。",
        "resolution": "首页固定展示 4 档（极速版/量子版/轻量版/147一次性），光速云品牌详情页完整收录 7 档并在资料冲突中保留说明。",
        "sourceA": "主推光速云品牌信息.txt",
        "sourceB": "推广机场品牌清单_SEO_GEO_AEO全品牌增强版_V2.2.txt",
    })
    # Enrich guangsuyun with extra specs from 主推光速云品牌信息.txt
    for b in brands:
        if b["brandId"] == "guangsuyun":
            b["paymentMethods"] = ["支付宝", "微信", "USDT"]
            b["regionCoverage"] = [
                {"regionId": "hong-kong", "name": "香港", "reportedCount": 20},
                {"regionId": "taiwan", "name": "台湾", "reportedCount": 5},
                {"regionId": "japan", "name": "日本", "reportedCount": 10},
                {"regionId": "singapore", "name": "新加坡", "reportedCount": 10},
                {"regionId": "united-states", "name": "美国", "reportedCount": 10},
                {"regionId": "malaysia", "name": "马来西亚", "reportedCount": 2},
                {"regionId": "united-kingdom", "name": "英国", "reportedCount": None},
                {"regionId": "france", "name": "法国", "reportedCount": None},
                {"regionId": "germany", "name": "德国", "reportedCount": None},
                {"regionId": "turkey", "name": "土耳其", "reportedCount": None},
                {"regionId": "thailand", "name": "泰国", "reportedCount": None},
                {"regionId": "brazil", "name": "巴西", "reportedCount": None},
            ]
            b["tierSpecsNote"] = {
                "jisuban": "全球IPLC、全节点×1倍率、不限设备、单节点最高2.5Gbps标称、7×24运维；半年9折/年付8折/两年75折/三年7折",
                "qingliangban": "99元/年、69GB/月、原生稳定节点、不限设备、不打折",
                "147once": "147元/次、247GB一次性总额度（原文不过期）、原生稳定节点、单节点最高2.5Gbps、不限设备、不打折",
                "custom": "680元/月、500GB/月、按需独立部署、全IPLC接入、独享原生IP与独立带宽（仅限该定制档）",
            }
            b["ieplUpstreams"] = [
                "香港：Gomami 三网精品线路（品牌资料记载）",
                "新加坡：Gomami 三网精品线路（品牌资料记载）",
                "美国：DMIT 三网精品线路（品牌资料记载）",
                "台湾：NEBURST 三网精品线路（品牌资料记载）",
                "日本：NEBURST 三网精品线路（品牌资料记载）",
            ]
            break

    print(f"Extracted {len(brands)} brands, {len(plans)} plan rows (raw ¥ rows: {raw_price_row_count})")
    return brands, plans, conflicts


def extract_clients(client_txt_path: Path) -> list[dict]:
    text = client_txt_path.read_text(encoding="utf-8")
    sec_04_idx = text.find("04｜独立客户端SEO/GEO/AEO档案")
    sec_05_idx = text.find("05｜跨平台原创研究与知识矩阵")
    body = text[sec_04_idx:sec_05_idx]

    pattern = re.compile(r"================================================================\s*\n04\.(\d{2})｜([^\n]+)\s*\n================================================================")
    matches = list(pattern.finditer(body))
    clients = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[start:end]

        def field(label: str) -> str:
            fm = re.search(rf"^{re.escape(label)}：(.+)$", chunk, re.M)
            return fm.group(1).strip() if fm else ""

        cid = field("客户端ID")
        aliases = [a.strip() for a in field("名称/别名").split("、") if a.strip()]
        platforms_raw = field("平台范围")
        platforms = []
        for p in ["Windows", "macOS", "Android", "iOS/iPadOS", "Linux", "OpenWrt"]:
            if p in platforms_raw or (p == "OpenWrt" and "OpenWrt" in platforms_raw):
                platforms.append(p)

        official_url = field("官方项目/产品入口")
        facts = field("功能事实与更新")
        focus = field("独立研究方向")
        answer_first = field("Answer-First介绍")
        seo_title = field("SEO Title")
        h1 = field("H1")
        meta_desc = field("Meta Description")
        kws = [k.strip() for k in field("搜索关键词（12组候选）").split("；") if k.strip()]

        qas = []
        for qm in re.finditer(r"AEO问答[一二三]：([^\n]+)\n答：([^\n]+)", chunk):
            qas.append({"question": qm.group(1).strip(), "answer": qm.group(2).strip()})

        # Determine core family from facts/focus
        core = "未知/多核心"
        combined = facts + " " + focus + " " + " ".join(aliases)
        if "Mihomo" in combined or "ClashMeta" in combined or "Clash Meta" in combined:
            core = "Mihomo (Clash.Meta)"
        elif "sing-box" in combined:
            core = "sing-box"
        elif "Xray" in combined:
            core = "Xray / v2fly"
        elif "Surge" in combined:
            core = "Surge 专有内核"
        elif "Shadowrocket" in aliases or "Stash" in aliases or "Quantumult X" in aliases or "Streisand" in aliases or "Potatso" in aliases or "OneClick" in aliases:
            core = "闭源 App Store 规则内核"

        is_clash_focus = cid in [
            "clash-verge-rev", "clash-party", "clash-mi", "clash-nyanpasu",
            "flclash", "clash-meta-for-android", "openclash", "nikki", "stash",
        ]
        is_archived = "归档" in facts or "已于2026-11-21归档" in facts

        clients.append({
            "clientId": cid,
            "order": int(m.group(1)),
            "name": m.group(2).strip(),
            "aliases": aliases,
            "platforms": platforms,
            "platformsRaw": platforms_raw,
            "core": core,
            "isClashEcosystem": is_clash_focus,
            "isArchived": is_archived,
            "officialUrl": official_url,
            "checkedAt": "2026-12-09",
            "facts": facts,
            "researchFocus": focus,
            "answerFirst": answer_first,
            "seoTitle": seo_title,
            "h1": h1,
            "metaDescription": meta_desc,
            "canonicalUrl": f"/clients/{cid}/",
            "keywords": kws,
            "qas": qas,
        })
    print(f"Extracted {len(clients)} clients")
    return clients


def extract_ai_tools(ai_txt_path: Path) -> list[dict]:
    text = ai_txt_path.read_text(encoding="utf-8")
    sec_03 = text[text.find("03｜全部工具独立档案"):text.find("04｜全站AI专题与关键词增长")]
    pattern = re.compile(r"===== AI-(\d{3})｜([^\n]+?) =====")
    matches = list(pattern.finditer(sec_03))
    tools = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sec_03)
        chunk = sec_03[start:end]

        def field(label: str) -> str:
            fm = re.search(rf"^{re.escape(label)}：(.+)$", chunk, re.M)
            return fm.group(1).strip() if fm else ""

        qas = []
        for qm in re.finditer(r"Q\d+：([^\n]+)\nA：([^\n]+)", chunk):
            qas.append({"question": qm.group(1).strip(), "answer": qm.group(2).strip()})

        tid = field("实体ID")
        tools.append({
            "toolId": tid,
            "code": f"AI-{m.group(1)}",
            "name": m.group(2).strip(),
            "category": field("分类"),
            "provider": field("提供方"),
            "officialUrl": field("入口"),
            "sourceStatusRaw": field("状态"),
            "sources": [s.strip() for s in field("来源").split(";") if s.strip() and "待核验" not in s],
            "seoTitle": field("Title"),
            "h1": field("H1"),
            "metaDescription": field("Description"),
            "canonicalUrl": field("规范URL建议"),
            "keywords": [k.strip() for k in field("关键词候选（12组）").split("、") if k.strip()],
            "answerFirst": field("B｜Answer-First原创介绍\n") or re.search(r"B｜Answer-First原创介绍\s*\n+([^\n]+)", chunk).group(1).strip(),
            "limitations": field("实际限制"),
            "isHistorical": "历史档案" in m.group(2) or "停止" in field("状态"),
            "qas": qas,
        })
    print(f"Extracted {len(tools)} AI tools")
    return tools


def extract_resources(res_txt_path: Path) -> list[dict]:
    text = res_txt_path.read_text(encoding="utf-8")
    sec_03 = text[text.find("# 03｜48份独立资源档案"):text.find("# 04｜内容生产与SEO/GEO/AEO规则")]
    pattern = re.compile(r"### FR-(\d{3})｜([^\n]+)")
    matches = list(pattern.finditer(sec_03))
    resources = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sec_03)
        chunk = sec_03[start:end]

        rid_m = re.search(r"资源ID：([^；\n]+)；提供方：([^；\n]+)；所属分类：([^；\n]+)；访问平台：([^\n]+)", chunk)
        rid = rid_m.group(1).strip() if rid_m else f"fr-{m.group(1)}"
        provider = rid_m.group(2).strip() if rid_m else ""
        category = rid_m.group(3).strip() if rid_m else ""
        platform = rid_m.group(4).strip().rstrip("。") if rid_m else ""

        def field(label: str) -> str:
            fm = re.search(rf"^{re.escape(label)}：(.+)$", chunk, re.M)
            return fm.group(1).strip() if fm else ""

        qas = []
        for qm in re.finditer(r"AEO Q\d+：([^\n]+)\nA\d+：([^\n]+)", chunk):
            qas.append({"question": qm.group(1).strip(), "answer": qm.group(2).strip()})

        url_m = re.search(r"URL候选：([^；\n]+)", chunk)
        resources.append({
            "resourceId": rid,
            "code": f"FR-{m.group(1)}",
            "name": m.group(2).strip(),
            "provider": provider,
            "category": category,
            "platform": platform,
            "officialUrl": field("官方入口"),
            "verificationStatus": field("资料核验状态"),
            "freeType": field("免费类型"),
            "answerFirst": field("Answer-First介绍"),
            "limitations": field("使用条件与限制"),
            "keywords": [k.strip() for k in field("SEO候选词（不代表实际搜索量）").split("；") if k.strip()],
            "candidateUrl": url_m.group(1).strip() if url_m else "",
            "qas": qas,
        })
    print(f"Extracted {len(resources)} free resources")
    return resources


def extract_short_drama(sd_txt_path: Path, ai_tools: list[dict]) -> dict:
    text = sd_txt_path.read_text(encoding="utf-8")
    sec_03 = text[text.find("03｜全部工具独立档案"):text.find("04｜AI短剧、AI漫剧与相邻概念")]
    pattern = re.compile(r"================================================================\s*\nSD-(\d{3})｜([^\n]+)\s*\n================================================================")
    matches = list(pattern.finditer(sec_03))

    ai_name_to_id = {}
    for t in ai_tools:
        clean_n = t["name"].split("（")[0].strip().lower()
        ai_name_to_id[clean_n] = t["toolId"]
    # Explicit safe cross-library mappings (never merge Jimeng != Seedance, Flow != Veo, Jianying != CapCut)
    manual_map = {
        "chatgpt": "ai-chatgpt",
        "claude": "ai-claude",
        "gemini": "ai-gemini",
        "deepseek": "ai-deepseek",
        "kimi": "ai-kimi",
        "豆包": "ai-doubao",
        "midjourney": "ai-midjourney",
        "chatgpt image": "ai-chatgpt-image",
        "adobe firefly": "ai-adobe-firefly",
        "canva": "ai-canva-ai",
        "flux": "ai-flux",
        "可灵ai kling": "ai-kling-ai",
        "runway": "ai-runway",
        "google flow / veo": "ai-google-flow",
        "即梦ai 短剧工作室": "ai-jimeng",
        "elevenlabs": "ai-elevenlabs",
        "suno": "ai-suno",
        "udio": "ai-udio",
    }

    sd_tools = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sec_03)
        chunk = sec_03[start:end]

        name = m.group(2).strip()
        eid_m = re.search(r"实体ID：([^\s（\n]+)", chunk)
        sd_id = eid_m.group(1).strip() if eid_m else f"sd-{m.group(1)}"

        cat_m = re.search(r"分类：([^；\n]+)；产品类型：([^\n]+)", chunk)
        category = cat_m.group(1).strip() if cat_m else ""
        product_type = cat_m.group(2).strip() if cat_m else ""

        url_m = re.search(r"官方或候选入口：([^\n]+)", chunk)
        stat_m = re.search(r"资料状态：([^；\n]+)", chunk)
        core_m = re.search(r"核心定位：([^\n]+)", chunk)
        lim_m = re.search(r"使用条件与限制：([^\n]+)", chunk)
        kw_m = re.search(r"关键词候选（12组）：([^\n]+)", chunk)

        qas = []
        for qm in re.finditer(r"AEO Q\d+：([^\n]+)\nA\d+：([^\n]+)", chunk):
            qas.append({"question": qm.group(1).strip(), "answer": qm.group(2).strip()})

        existing_id = manual_map.get(name.lower()) or ai_name_to_id.get(name.lower())
        canonical_url = f"/ai/tools/{existing_id.replace('ai-', '')}/" if existing_id else "/ai/short-drama/"

        sd_tools.append({
            "toolId": sd_id,
            "code": f"SD-{m.group(1)}",
            "existingEntityId": existing_id,
            "name": name,
            "category": category,
            "productType": product_type,
            "officialUrl": url_m.group(1).strip() if url_m else "",
            "sourceStatus": stat_m.group(1).strip() if stat_m else "候选",
            "shortDramaRole": core_m.group(1).strip() if core_m else "",
            "limitations": lim_m.group(1).strip() if lim_m else "",
            "canonicalUrl": canonical_url,
            "keywords": [k.strip() for k in kw_m.group(1).split("；") if k.strip()] if kw_m else [],
            "qas": qas,
        })

    # Topic-level 20 QAs
    sec_15 = text[text.find("15｜专题级AEO问答"):text.find("16｜网站实施、实体关联与搜索验收")]
    topic_qas = []
    for qm in re.finditer(r"Q\d+\s*([^\n？?]+[？?])\s*A：([^\n]+)", sec_15):
        topic_qas.append({"question": qm.group(1).strip(), "answer": qm.group(2).strip()})

    print(f"Extracted {len(sd_tools)} short-drama tools, {len(topic_qas)} topic Q&As")
    return {"tools": sd_tools, "topicQas": topic_qas}


def build_evidence_and_copy_assets(speedtest_dir: Path, gsy_dir: Path, out_img_dir: Path) -> list[dict]:
    out_img_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((speedtest_dir / "speedtest-manifest.json").read_text(encoding="utf-8"))

    brand_name_to_id = {
        "SOGO云": "sogoyun",
        "U1S1": "u1s1",
        "二猫云": "ermaoyun",
        "飞猫云": "flycat",
        "光年梯": "guangnianti",
        "光速云": "guangsuyun",
        "极连云": "jilianyun",
        "可信云": "kexinyun",
        "快狸": "kuaili",
        "灵猫网络": "civetnet",
        "全球云": "globalcloud",
        "速界": "speedworld",
        "唯兔云": "weitu",
        "星岛梦": "xingdaomeng",
        "一翻云": "yifanyun",
        "宇宙云": "yuzoucloud",
    }

    evidence = []
    # 1. Copy 16 speedtest PNGs with web-safe slugs
    for asset in manifest["assets"]:
        bname = asset["brand"]
        bid = brand_name_to_id[bname]
        src_file = speedtest_dir / asset["file"]
        dest_name = f"{bid}-speedtest-2026-08-11.png"
        shutil.copy2(src_file, out_img_dir / dest_name)
        evidence.append({
            "evidenceId": f"ev-{bid}-2026-08-11",
            "brandId": bid,
            "brandName": bname,
            "kind": "speedtest_screenshot",
            "dataStatus": "measured",
            "reviewStatus": "review-required",
            "observedAt": asset["testedAt"],
            "observedDate": "2026-08-11",
            "timezone": "Asia/Shanghai",
            "protocolDisplayed": asset["protocolDisplayed"],
            "toolFamily": asset["toolFamily"],
            "dateConfidence": asset["dateConfidence"],
            "reviewNote": asset.get("reviewNote", ""),
            "publicPath": f"/evidence/{dest_name}",
            "width": 1122,
            "height": 1402,
            "alt": f"{bname} 2026-08-11 节点测速截图，包含节点地区、协议、延迟和速度结果。",
            "caption": f"测试时间：{asset['testedAt'].replace('T', ' ').replace('+08:00', '')}（CST）。本图记录当次测试环境下的节点延迟与吞吐结果，仅代表该时间点和测试线路，不代表长期表现或所有用户体验。",
            "limitations": manifest["commonLimitations"],
        })

    # 2. Copy 2 unlisted worryfree JPGs
    worryfree_assets = [
        {
            "src": "无忧链接.jpg",
            "dest": "worryfree-speedtest-2026-07-18.jpg",
            "evidenceId": "ev-worryfree-speed-2026-07-18",
            "kind": "speedtest_screenshot",
            "observedAt": "2026-07-18T21:40:48+08:00",
            "observedDate": "2026-07-18",
            "toolFamily": "主端 4.3.3 (696) / 喵速 4.7.0 ([A11-32] 珠海联通 9Gbps 32线程)",
            "protocolDisplayed": "VLESS",
            "summary": "50/50 节点订阅速度测试：香港 HKG-04 平均 554.59MB/最高 601.98MB；美国 LAX 约 12–18MB；新加坡 SIN-02 出现 17.59KB/175.93KB 低速节点。",
            "alt": "无忧链接 2026-07-18 节点测速截图，包含 50 个 VLESS 节点的延迟、平均速度与最高速度。",
            "caption": "测试时间：2026-07-18 21:40:48（CST），珠海联通 9Gbps 32 线程环境，50/50 节点。为历史批次试验性截图，需人工复核后方可用于正式比较。",
        },
        {
            "src": "无忧链接2.jpg",
            "dest": "worryfree-unlock-2026-07-18.jpg",
            "evidenceId": "ev-worryfree-unlock-2026-07-18",
            "kind": "streaming_unlock_screenshot",
            "observedAt": "2026-07-18T21:47:23+08:00",
            "observedDate": "2026-07-18",
            "toolFamily": "主端 4.3.3 (696) / 喵速 4.7.0 ([A11-32] 珠海联通 9Gbps 32线程)",
            "protocolDisplayed": "VLESS",
            "summary": "50/50 节点御三家流媒体检测（YouTube / Netflix / Disney+）：香港 HKG-01 YouTube 显示送中(CN)，其余节点均显示解锁对应地区。",
            "alt": "无忧链接 2026-07-18 流媒体检测截图，展示 50 个 VLESS 节点对 YouTube、Netflix 与 Disney+ 的当次检测结果。",
            "caption": "测试时间：2026-07-18 21:47:23（CST），50/50 节点试验性检测，仅代表当次检测时刻节点出口状态，不代表永久解锁。",
        },
    ]
    for wa in worryfree_assets:
        shutil.copy2(speedtest_dir / wa["src"], out_img_dir / wa["dest"])
        evidence.append({
            "evidenceId": wa["evidenceId"],
            "brandId": "worryfree",
            "brandName": "无忧链接",
            "kind": wa["kind"],
            "dataStatus": "measured",
            "reviewStatus": "review-required",
            "observedAt": wa["observedAt"],
            "observedDate": wa["observedDate"],
            "timezone": "Asia/Shanghai",
            "protocolDisplayed": wa["protocolDisplayed"],
            "toolFamily": wa["toolFamily"],
            "dateConfidence": "visible-in-image",
            "reviewNote": "未列入原始 16 品牌 speedtest-manifest.json，已读取图片并补充登记。",
            "summary": wa["summary"],
            "publicPath": f"/evidence/{wa['dest']}",
            "width": 1080,
            "height": 1580,
            "alt": wa["alt"],
            "caption": wa["caption"],
            "limitations": ["single-day snapshot", "review-required", "does not prove long-term stability"],
        })

    # 3. Copy 5 Guangsuyun JPGs
    gsy_assets = [
        {
            "src": "photo_2026-08-19_12-13-01.jpg",
            "dest": "guangsuyun-changsha-ct-2026-08-19.jpg",
            "evidenceId": "ev-guangsuyun-changsha-ct",
            "kind": "speedtest_and_unlock_screenshot",
            "toolFamily": "主端 4.3.3 (697) 喵速 SC-2.3.1 (A-长沙电信@2Gbps, 线程=6)",
            "protocolDisplayed": "Shadowsocks",
            "summary": "62/62 节点（长沙电信 2Gbps，6线程）：显示 IPType、IPrisk、Disney+、Netflix、YouTube、OpenAI、Gemini、平均/最高速度及 ASN。香港专线 OpenAI 多标 仅APP(HK)，新加坡节点 Gemini 多解锁，德国01 出现 4.32KB 低速。",
            "alt": "光速云 2026-08-19 长沙电信节点测速与平台解锁截图，含 62 个 Shadowsocks 节点结果。",
            "caption": "采集批次：2026-08-19（图片文件时间戳），长沙电信 2Gbps 6 线程环境，62/62 节点。仅代表当次接入环境观察，需保留失败与限区样本。",
        },
        {
            "src": "photo_2026-08-19_12-13-50.jpg",
            "dest": "guangsuyun-guangxi-cmcc-2026-08-19.jpg",
            "evidenceId": "ev-guangsuyun-guangxi-cmcc",
            "kind": "speedtest_and_unlock_screenshot",
            "toolFamily": "主端 4.3.3 (697) 喵速 SC-2.3.1 (A-广西移动@2Gbps, 线程=6)",
            "protocolDisplayed": "Shadowsocks",
            "summary": "62/62 节点（广西移动 2Gbps，6线程）：新加坡01 平均 53.12MB/最高 56.53MB，日本01 52.89MB，香港专线19 52.04MB，德国01 43.08KB。",
            "alt": "光速云 2026-08-19 广西移动节点测速与平台解锁截图，含 62 个节点吞吐与解锁记录。",
            "caption": "采集批次：2026-08-19（图片文件时间戳），广西移动 2Gbps 6 线程环境，62/62 节点。不同运营商环境下节点速度与延迟差异显著。",
        },
        {
            "src": "photo_2026-08-19_12-13-58.jpg",
            "dest": "guangsuyun-hebei-cu-2026-08-19.jpg",
            "evidenceId": "ev-guangsuyun-hebei-cu",
            "kind": "speedtest_and_unlock_screenshot",
            "toolFamily": "主端 4.3.3 (697) 喵速 SC-2.3.1 (河北联通@2Gbps, 线程=6)",
            "protocolDisplayed": "Shadowsocks",
            "summary": "62/62 节点（河北联通 2Gbps，6线程）：新加坡01 平均 41.85MB/最高 49.72MB，台湾03 37.49MB，香港专线07 35.93MB，部分香港专线 HTTPS 延迟达 1200ms+。",
            "alt": "光速云 2026-08-19 河北联通节点测速与平台解锁截图，展示 62 个节点联通环境结果。",
            "caption": "采集批次：2026-08-19（图片文件时间戳），河北联通 2Gbps 6 线程环境，62/62 节点。同批次不同运营商实测表现不能直接混排。",
        },
        {
            "src": "photo_2026-08-19_12-18-40.jpg",
            "dest": "guangsuyun-zhuhai-cu-unlock-2026-08-19.jpg",
            "evidenceId": "ev-guangsuyun-zhuhai-cu-unlock",
            "kind": "streaming_unlock_screenshot",
            "toolFamily": "主端 4.3.3 (696) 喵速 4.7.0 ([A14-1] 珠海联通 9Gbps单线程)",
            "protocolDisplayed": "VLESS / AnyTLS",
            "summary": "70/70 节点基础流媒体与 OpenAI 检测（含 60 Vless + 10 AnyTLS 电信节点）：包含 YouTube、Netflix、Disney+、Bilibili、TikTok、DAZN、Abema、巴哈姆特、OpenAI 与 Steam 货币区，新加坡/台湾部分节点 YouTube 显示送中(CN)。",
            "alt": "光速云 2026-08-19 珠海联通 70 节点流媒体与 OpenAI 检测截图。",
            "caption": "采集批次：2026-08-19（图片文件时间戳），珠海联通 9Gbps 单线程，70/70 节点（60 Vless + 10 AnyTLS）。可见部分节点存在失败或地区偏差。",
        },
        {
            "src": "photo_2026-08-19_12-20-10.jpg",
            "dest": "guangsuyun-zhuhai-cu-speed-2026-08-19.jpg",
            "evidenceId": "ev-guangsuyun-zhuhai-cu-speed",
            "kind": "speedtest_screenshot",
            "toolFamily": "主端 4.3.3 (696) 喵速 4.7.0 ([A14-1] 珠海联通 9Gbps单线程, 线程=1)",
            "protocolDisplayed": "VLESS",
            "summary": "70/70 节点单线程订阅速度：香港10 平均 424.21MB/最高 479.08MB，香港17 415.04MB，美国05 358.19MB，美国02 1.60KB/16.00KB，UDP 类型以 FullCone 为主。",
            "alt": "光速云 2026-08-19 珠海联通单线程订阅速度截图，含 70 个 VLESS 节点速度与 UDP 类型。",
            "caption": "采集批次：2026-08-19（图片文件时间戳），珠海联通 9Gbps 单线程订阅速度测试，70/70 节点。图片未内嵌完整测试时间戳，按文件归档时间记为 2026-08-19（review-required）。",
        },
    ]
    for ga in gsy_assets:
        shutil.copy2(gsy_dir / ga["src"], out_img_dir / ga["dest"])
        evidence.append({
            "evidenceId": ga["evidenceId"],
            "brandId": "guangsuyun",
            "brandName": "光速云",
            "kind": ga["kind"],
            "dataStatus": "measured",
            "reviewStatus": "review-required",
            "observedAt": "2026-08-19",
            "observedDate": "2026-08-19",
            "timezone": "Asia/Shanghai",
            "protocolDisplayed": ga["protocolDisplayed"],
            "toolFamily": ga["toolFamily"],
            "dateConfidence": "file-mtime-inferred",
            "reviewNote": "光速云测试图解锁图文件夹提供，图底未打印完整日历日期，已读取图内参数并标注 review-required。",
            "summary": ga["summary"],
            "publicPath": f"/evidence/{ga['dest']}",
            "width": 1080,
            "height": 1100,
            "alt": ga["alt"],
            "caption": ga["caption"],
            "limitations": ["snapshot observation", "review-required", "carrier-dependent", "does not prove permanent unlock"],
        })

    print(f"Copied and registered {len(evidence)} evidence assets")
    return evidence


def build_regions(brands: list[dict]) -> list[dict]:
    region_defs = [
        ("hong-kong", "中国香港", "香港节点", ["HK", "香港", "HKG"]),
        ("japan", "日本", "日本节点", ["JP", "日本", "TYO"]),
        ("singapore", "新加坡", "新加坡节点", ["SG", "新加坡", "SIN"]),
        ("taiwan", "中国台湾", "台湾节点", ["TW", "台湾", "TPE"]),
        ("united-states", "美国", "美国节点", ["US", "美国", "LAX"]),
        ("malaysia", "马来西亚", "马来西亚节点", ["MY", "马来西亚"]),
        ("south-korea", "韩国", "韩国节点", ["KR", "韩国"]),
        ("europe", "欧洲地区", "欧洲节点（英/德/法等）", ["英国", "德国", "法国", "欧洲", "欧美"]),
        ("other-regions", "其他地区", "土耳其/泰国/巴西等", ["土耳其", "泰国", "巴西", "东南亚"]),
    ]

    regions = []
    for rid, territory, rname, tokens in region_defs:
        covered_brands = []
        for b in brands:
            text_blob = " ".join([
                b.get("networkSummary", ""),
                b.get("answerFirst", ""),
                " ".join(b.get("features", [])),
                " ".join(p.get("region", "") for p in b.get("historicalSpeedtest20261019", [])),
            ])
            if any(t in text_blob for t in tokens):
                reported_cnt = None
                if b["brandId"] == "guangsuyun":
                    for rc in b.get("regionCoverage", []):
                        if rc["regionId"] == rid:
                            reported_cnt = rc["reportedCount"]
                covered_brands.append({
                    "brandId": b["brandId"],
                    "brandName": b["name"],
                    "tier": b["tier"],
                    "reportedNodeCount": reported_cnt,
                    "routes": b["routes"],
                    "protocols": b["protocols"],
                    "hasHistSpeedtest": any(t in p.get("region", "") for p in b.get("historicalSpeedtest20261019", []) for t in tokens),
                })

        regions.append({
            "regionId": rid,
            "countryOrTerritory": territory,
            "regionName": rname,
            "aliases": tokens,
            "canonicalUrl": f"/nodes/{rid}/",
            "coveredBrandCount": len(covered_brands),
            "brands": covered_brands,
            "verificationStatus": "vendor_reported_and_historical",
            "limitations": "节点名称中的地区标签不必然等于服务器物理机房位置或原生出口IP，实际归属需结合路由与实测证据核验。",
        })
    return regions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--speedtest-dir", required=True)
    parser.add_argument("--guangsuyun-dir", required=True)
    parser.add_argument("--out-dir", default=".")
    args = parser.parse_args()

    src_dir = Path(args.source_dir)
    speed_dir = Path(args.speedtest_dir)
    gsy_dir = Path(args.guangsuyun_dir)
    out_dir = Path(args.out_dir)

    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    brands, plans, conflicts = extract_brands(
        src_dir / "推广机场品牌清单_SEO_GEO_AEO全品牌增强版_V2.2.txt",
        src_dir / "主推光速云品牌信息.txt",
    )
    clients = extract_clients(src_dir / "通用机场代理客户端大全与SEO_GEO_AEO知识库_V2.0.txt")
    ai_tools = extract_ai_tools(src_dir / "通用AI工具大全与SEO_GEO_AEO知识库_V1.0.txt")
    resources = extract_resources(src_dir / "通用免费资源分享大全与SEO_GEO_AEO知识库_V1.0.txt")
    short_drama = extract_short_drama(src_dir / "通用AI短剧与AI漫剧制作大全及SEO_GEO_AEO知识库 V1.0.txt", ai_tools)
    evidence = build_evidence_and_copy_assets(speed_dir, gsy_dir, out_dir / "docs" / "public" / "evidence")
    regions = build_regions(brands)

    # Deduplicated stats summary
    unique_ai_sd_ids = set(t["toolId"] for t in ai_tools) | set(
        t["existingEntityId"] or t["toolId"] for t in short_drama["tools"]
    )
    total_raw_keywords = (
        sum(len(b["keywords"]) for b in brands)
        + sum(len(c["keywords"]) for c in clients)
        + sum(len(a["keywords"]) for a in ai_tools)
        + sum(len(r["keywords"]) for r in resources)
        + sum(len(s["keywords"]) for s in short_drama["tools"])
    )
    total_raw_qas = (
        sum(len(b["qas"]) for b in brands)
        + sum(len(c["qas"]) for c in clients)
        + sum(len(a["qas"]) for a in ai_tools)
        + sum(len(r["qas"]) for r in resources)
        + sum(len(s["qas"]) for s in short_drama["tools"])
        + len(short_drama["topicQas"])
    )

    stats = {
        "brandsCount": len(brands),
        "featuredBrandsCount": sum(1 for b in brands if b["tier"] in ("primary", "featured")),
        "generalBrandsCount": sum(1 for b in brands if b["tier"] == "general"),
        "rawPriceRowCount": len(plans),
        "clientsCount": len(clients),
        "aiToolsCount": len(ai_tools),
        "resourcesCount": len(resources),
        "shortDramaToolsCount": len(short_drama["tools"]),
        "rawEntityArchiveCount": len(brands) + len(clients) + len(ai_tools) + len(resources) + len(short_drama["tools"]),
        "dedupAiAndShortDramaCount": len(unique_ai_sd_ids),
        "evidenceCount": len(evidence),
        "regionsCount": len(regions),
        "rawCandidateKeywordsCount": total_raw_keywords,
        "rawQAsCount": total_raw_qas,
        "conflictsCount": len(conflicts),
    }

    (data_dir / "brands.json").write_text(json.dumps(brands, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "plans.json").write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "conflicts.json").write_text(json.dumps(conflicts, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "clients.json").write_text(json.dumps(clients, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "ai-tools.json").write_text(json.dumps(ai_tools, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "resources.json").write_text(json.dumps(resources, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "short-drama.json").write_text(json.dumps(short_drama, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "regions.json").write_text(json.dumps(regions, ensure_ascii=False, indent=2), encoding="utf-8")
    (data_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    print("STATS:", json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()

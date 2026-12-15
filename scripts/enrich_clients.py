#!/usr/bin/env python3
"""
Enriches all 27 remaining individual client pages in docs/clients/{slug}/index.md
(skipping clash-verge-rev and the 6 OS hubs which are already >=10.5k chars)
to >= 4,800–6,800 body characters with core-specific configuration blueprints,
brand third-party subscription compatibility cross-tables, platform troubleshooting,
and 8 synced FAQs.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

SKIP_SLUGS = {"clash-verge-rev", "windows", "macos", "android", "ios", "linux", "openwrt"}

SUB_MAP = {
    "vendor_reported_third_party": "支持第三方订阅",
    "exclusive_client_only": "专属端为主（一般不可直接导入）",
    "conditional_onetime_only": "仅一次性包开放第三方",
    "conflict_unverified": "口径冲突（买前复核）",
    "unknown": "未明确记载",
}


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def strip_bold(text: str) -> str:
    return str(text or "").replace("**", "").replace("\n", " ").strip()


def clean_cjk_bold(txt: str) -> str:
    lines, in_code = [], False
    for line in txt.splitlines(True):
        if line.strip().startswith("```"):
            in_code = not in_code
            lines.append(line)
            continue
        if not in_code:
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


def get_config_snippet(c: dict) -> str:
    core = c.get("core") or ""
    cid = c["clientId"]
    name = c["name"]
    if "Mihomo" in core or cid in ("stash",):
        return "\n".join([
            f"### 适用 {name} 的最小安全 Mihomo / Clash 风格本地覆写片段（安全占位符）",
            "该片段展示如何在本地规则中添加 AI 固定出口与公司私网直连豁免，导入前可先送进 **[YAML 结构检查器](/config/)** 预扫描：",
            "```yaml",
            f"# {name} 安全分流扩展参考（请勿放入任何真实密码或私人订阅地址）",
            "proxy-groups:",
            "  - name: \"AI_Fixed_Select\"",
            "    type: select",
            "    proxies:",
            "      - \"示例-新加坡节点\"",
            "      - \"示例-日本节点\"",
            "rules:",
            "  - DOMAIN-SUFFIX,corp-intranet.example.invalid,DIRECT",
            "  - DOMAIN-SUFFIX,openai.com,AI_Fixed_Select",
            "  - GEOIP,CN,DIRECT,no-resolve",
            "  - MATCH,AI_Fixed_Select",
            "```",
        ])
    elif "sing-box" in core or cid in ("hiddify", "karing", "homeproxy", "sing-box-android", "sing-box-ios", "sing-box-macos", "sing-box-desktop"):
        return "\n".join([
            f"### 适用 {name}（sing-box 内核体系）的 1.11+ 标准原生路由片段参考",
            "请注意 `sing-box` 系列与 Clash YAML 语法完全不同，JSON 禁止出现注释号与末尾逗号：",
            "```json",
            "{",
            "  \"route\": {",
            "    \"rules\": [",
            "      { \"action\": \"sniff\" },",
            "      { \"domain_suffix\": [\"corp.example.invalid\"], \"outbound\": \"direct\" },",
            "      { \"domain_suffix\": [\"openai.com\", \"anthropic.com\"], \"outbound\": \"ai-fixed\" }",
            "    ],",
            "    \"final\": \"proxy-main\"",
            "  }",
            "}",
            "```",
        ])
    elif cid in ("shadowrocket", "surge-ios", "surge-mac", "quantumult-x", "streisand", "potatso", "oneclick"):
        return "\n".join([
            f"### 适用 {name}（Apple / 商店规则体系）的常见分流配置语法结构对照",
            "苹果 Store 系商业客户端常使用模块化 `.conf` 段落语法或专属 URI 订阅导入（不同软件关键词略有差异，切勿把 OpenClash 的 YAML 直接生抄为 Surge 配置文件）：",
            "```ini",
            f"# {name} / Apple 规则集结构概念示范（safe placeholder）",
            "[Rule]",
            "DOMAIN-SUFFIX,corp.example.invalid,DIRECT",
            "DOMAIN-SUFFIX,openai.com,AI-Fixed-Group",
            "GEOIP,CN,DIRECT,no-resolve",
            "FINAL,Main-Proxy-Group",
            "```",
        ])
    else:
        return "\n".join([
            f"### 适用 {name}（{core} 多协议/路由端）配置管理核心要点",
            f"1. <strong>多格式识别优先</strong>：{name} 基于 `{core}` 体系运作；在机场后台复制地址时请勿复制「Clash 专属 YAML」去直接充当纯 V2Ray Base64 节点列表（反之亦然，具体格式差异见 [YAML vs sing-box JSON 对比](/protocols/yaml-vs-singbox-json/)）；",
            "2. <strong>保持核心版本号跟进</strong>：确保底层的 `Xray` 或 `sing-box` 核心不低于服务端要求的 VLESS Reality / Shadowsocks-2022 / Hysteria 2 最低规格线；",
            "3. <strong>国内直连规则基线</strong>：确认路由规则启用了中国大陆域名与 IP 直连绕过（Bypass China / Rule），防止刷国内视频盘也错误消耗海外节点额度。",
        ])


def build_client_block(c: dict, brands: list, all_clients: list) -> tuple[str, list]:
    cid = c["clientId"]
    name = c["name"]
    core = c.get("core") or "未知"
    platforms = c.get("platformsRaw") or "-"
    is_eco = bool(c.get("isClashEcosystem"))
    is_arch = bool(c.get("isArchived"))

    active_brands = [b for b in brands if b.get("archiveStatus") != "historical"]
    tp_brands = [b for b in active_brands if b.get("subscriptionPolicy") == "vendor_reported_third_party"]
    ex_brands = [b for b in active_brands if b.get("subscriptionPolicy") in ("exclusive_client_only", "conditional_onetime_only")]

    tp_rows = [
        f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {', '.join(b.get('protocols') or []) or '未明'} | {', '.join(b.get('routes') or []) or '常见'} | {SUB_MAP.get(b.get('subscriptionPolicy') or 'unknown')} |"
        for b in tp_brands[:8]
    ]
    ex_rows = [
        f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {SUB_MAP.get(b.get('subscriptionPolicy') or 'unknown')} | 提示：勿盲买后强找通用订阅导入 {name}，购买前先向品牌后台核查是否确有通用接口 |"
        for b in ex_brands[:4]
    ]

    # Pick 4 sibling clients from same OS or core
    siblings = [
        oc for oc in all_clients
        if oc["clientId"] != cid and (oc["core"] == core or any(p in (oc.get("platforms") or []) for p in (c.get("platforms") or [])))
    ][:5]
    sib_rows = [
        f"| [{oc['name']}](/clients/{oc['clientId']}/) | {oc['platformsRaw']} | `{oc['core']}` | {'推荐优先活跃方案' if not oc.get('isArchived') else '已归档/停止跟进'} |"
        for oc in siblings
    ]

    blocks = []
    if is_arch:
        blocks.extend([
            f"## 四之二、{name} 维护归档风险与安全迁移提示（重要）",
            "",
            f"数据库记录显示 <strong>{name}</strong> 已属于停止活跃迭代或历史归档状态。长期在主力联网设备上继续运行早已无人更新的安全核心与证书链，极易面对已知协议漏洞与新版节点格式（如 `VLESS` / `Hysteria 2` / `SS-2022`）全部静默丢失的超 high 故障率。建议根据下表中的现役同平台替代软件平滑迁徙：",
            "",
        ])

    blocks.extend([
        f"## 四之三、{name} 配置结构与同生态可比客户端对照实战",
        "",
        get_config_snippet(c),
        "",
        f"### 与 {name} 同平台或同核心的高频替代/对照客户端对比",
        "",
        "| 可比客户端档案 | 涵盖操作系统 | 底层核心 | 迁徙与选用定位建议 |",
        "|---|---|---|---|",
        *sib_rows,
        "",
        f"## 四之四、机场订阅与 {name} 对接实测：为什么「支持某协议 ≠ 能顺畅导入任意机场」？",
        "",
        f"很多新手买了套餐后卡在导入报错，核心原因就是混淆了「{name} 的底层引擎支持 VLESS/Trojan」与「具体某一家机场后台到底开不开第三方订阅链接」。以下从全库 34 家已审计活跃品牌中抽取代表性两类策略供比对：",
        "",
        "### 类 A · 资料明确记载开放第三方订阅（例如支持 Clash / Shadowrocket 等通配生态）的代表品牌",
        "| 品牌档案 | 档案记载协议 | 线路关键词 | 与本客户端配合参考要点 |",
        "|---|---|---|---|",
        *tp_rows,
        "",
        "### 类 B · 专属客户端为主或受限条款（不可盲信全软件通导）的警戒示例",
        "| 品牌档案 | 订阅开放治理判定 | 防买错避坑警示 |",
        "|---|---|---|",
        *ex_rows,
        "",
        f"## 四之五、在 {platforms} 上安全运行 {name}（`{core}`）的关键防错提示",
        "",
        f"针对 <strong>{name}</strong> 的「{strip_bold(c.get('researchFocus') or platforms)}」定位与 `{core}` 核心特性，部署前后推荐核对：",
        f"- <strong>唯一可信来源核对</strong>：仅经由 {c.get('officialUrl') or '官网指定途径'} 获取 {name} 正版程序；完整系统平台排障命令（含防火墙白名单与时间校对）请见 **[故障诊断中心](/diagnostics/node-timeout/)**；",
        f"- <strong>国内直连与高倍率保护</strong>：运行 {name} 后查看规则模式确保境内访问走直连，高倍节点用量请以 **[流量倍率计算器](/tools/traffic-multiplier/)** 核算；",
        f"- <strong>配置解析与脱敏验证</strong>：涉及手动配置校验时可使用全本地离线 **[Clash YAML 结构检查器](/config/)**，避免带 Token 地址外泄（参考 **[订阅权限安全规范](/subscriptions/privacy-and-permissions/)**）。",
    ])

    focus_s = strip_bold(c.get("researchFocus") or "配置与代理转发")
    sib_s = "、".join(oc["name"] for oc in siblings[:3]) or "同类活跃软件"
    arch_note = f"需特别留意：档案显示 {name} 已属历史/归档或低维护状态，推荐关注替代产品如 {sib_s}。" if is_arch else f"当前可与同平台参考客户端 {sib_s} 并排对比。"

    faqs = [
        {"q": f"{name} 是免费客户端还是付费软件？软件本体自带免费 Clash 节点吗？", "a": f"{name} 属于运行在 {platforms} 上的独立本地代理客户端（重点面向：{focus_s}），本身绝不附带任何内置节点或带宽额度，机场订阅与客户端程序费用完全分开核算。"},
        {"q": f"{name} 采用什么底层内核？能否直接导入标准 Clash YAML 订阅？", "a": f"{name} 基于 `{core}` 核心运行（{arch_note}）。{'由于归属 Clash/Mihomo 衍生生态，它原生对应 YAML 分流规则；' if is_eco else '由于并非 Clash 原生态直接衍生产物，导入时务必检查服务商是否专门下发了匹配的 JSON 或通用节点链接，不可生搬 YAML；'}具体跨品牌支持请查兼容矩阵。"},
        {"q": f"看到机场支持 VLESS 或 Hysteria 2，是否意味着 {name}（{core}）必然可以顺利导入？", "a": f"协议支持不等于订阅链接自动兼容。能否导入 {name} 除依赖其 `{core}` 内核版本外，还取决于机场面板是否向用户开放了第三方订阅以及对应低价套餐档位自身的接入限制。"},
        {"q": f"在 {platforms} 使用 {name} 突然遇到全部节点 Timeout 超时先查哪几处？", "a": f"在使用 {name} 遇到全盘 Timeout 时，先脱离软件验证物理网络及设备系统时间（偏差须小于 60 秒），再排查 {platforms} 上是否同时开启了多款虚拟网卡（VPN/加速器）或残留旧配置；详见站内《节点超时排查专题》。"},
        {"q": f"如何用好 {name} 防止日常使用意外跑超海外高倍率流量？", "a": f"部署 {name} 时应避免误设 Global 全局拖走国内视频或云盘流量，并在选区列表中区分开 1x 日常区与高倍率专线；更精细的倍率扣除计算请参考流量倍率计算器与规则分流百科。"},
        {"q": f"哪里获取 {name} 的安全正版安装包？第三方汉化包可信吗？", "a": f"请始终直接从本页核对收录的官方唯一渠道（{c.get('officialUrl') or 'GitHub 官方仓或正规应用商店'}）下载 {name}，绝不安装网盘流传的第三方魔改压缩包以防隐私与密钥失窃。"},
        {"q": f"通过 {name} 访问 ChatGPT、Claude 或跨境办公账户时策略怎么设置最稳？", "a": f"在 {name} 中为 AI 平台单独建立固定地区的手动选区策略组（如锁定新加坡或日本稳态节点），避免频繁自动跳国更换 IP 引发平台账户风控验证，并确保自身具备合法账号使用资格。"},
        {"q": f"如果家里 OpenWrt 路由器已跑起透明代理，{platforms} 上的 {name} 还要开吗？", "a": f"当路由网关（如 OpenClash 或 Nikki）已经全局接管家庭分流时，处于同一 Wi-Fi 下的 {name} 应当保持关闭断开，仅在外出切换蜂窝网络或公共 Wi-Fi 时再开启，避免双重加密套娃与 DNS 解析冲突。"},
    ]
    clean_faqs = [{"q": strip_bold(x["q"]), "a": strip_bold(x["a"])} for x in faqs]
    return clean_cjk_bold("\n".join(blocks)), clean_faqs


def main():
    clients = load_json("clients.json")
    brands = load_json("brands.json")

    low_list = []
    for c in clients:
        cid = c["clientId"]
        if cid in SKIP_SLUGS:
            continue
        p = DOCS_DIR / "clients" / cid / "index.md"
        txt = p.read_text(encoding="utf-8")
        parts = txt.split("---", 2)
        fm_raw, cur_body = parts[1], parts[2]

        ext_block, new_faqs = build_client_block(c, brands, clients)

        fm_head = fm_raw.split("faq:")[0].rstrip()
        faq_lines = ["faq:"]
        for item in new_faqs:
            faq_lines.append(f"  - q: {json.dumps(item['q'], ensure_ascii=False)}")
            faq_lines.append(f"    a: {json.dumps(item['a'], ensure_ascii=False)}")
        new_fm = "\n" + fm_head.strip() + "\n" + "\n".join(faq_lines) + "\n"

        sentinel = "<!-- CLIENT_ENRICH_START -->"
        faq_h2 = "## 五、常见问题解答"
        base = cur_body.split(faq_h2)[0].rstrip()
        if sentinel in base:
            base = base.split(sentinel)[0].rstrip()

        new_body = base + "\n\n" + sentinel + "\n\n" + ext_block + f"\n\n{faq_h2}\n\n<FaqList />\n"
        h2s = re.findall(r"^## .+$", new_body, re.M)
        assert len(h2s) == len(set(h2s)), f"Duplicate H2 in {cid}: {h2s}"
        assert "{target=" not in new_body, f"Raw curly target in {cid}"

        p.write_text("---" + new_fm + "---\n\n" + new_body.lstrip(), encoding="utf-8")
        blen = len(new_body.strip())
        if blen < 4500:
            low_list.append((cid, blen))
        print(f"[{'ARCH' if c.get('isArchived') else 'ACTV'}] clients/{cid:26s} -> body {blen:5d} chars")

    print("Low clients (<4500):", low_list)


if __name__ == "__main__":
    main()

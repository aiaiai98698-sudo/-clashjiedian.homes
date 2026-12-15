#!/usr/bin/env python3
"""
Enriches all 6 remaining pages of Cluster 5:
- ai/chatgpt-claude-gemini/index.md
- ai/coding-network/index.md
- ai/short-drama/index.md
- ai/short-drama/workflow/index.md
- ai/short-drama/rights/index.md
- resources/network-diagnostics/index.md
(ai/index.md, resources/index.md, recommend/index.md are already >=14k chars!)
All tables & QAs pulled faithfully from data/ai-tools.json, data/short-drama.json, data/resources.json.
Never creates dead internal links to /ai/tools/... or /resources/network/...!
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def strip_bold(text: str) -> str:
    return str(text or "").replace("**", "").replace("\n", " ").strip()


def clean_urls(text: str) -> str:
    if not text:
        return ""
    pattern = re.compile(r"(?<!\()(?<!\[)(https?://[^\s<>)\]\u4e00-\u9fff，。；：、！？）】」]+)")
    return re.sub(
        r" {2,}",
        " ",
        pattern.sub(
            lambda m: f" <a href=\"{m.group(1)}\" target=\"_blank\" rel=\"noopener noreferrer\">{m.group(1)}</a> ",
            text,
        ),
    ).strip()


def replace_faq_section(rel_path: str, old_faq_h2: str, body_block: str, new_faqs: list | None = None) -> int:
    p = DOCS_DIR / rel_path
    txt = p.read_text(encoding="utf-8")
    fm_raw, cur_body = txt.split("---", 2)[1], txt.split("---", 2)[2].strip()
    if new_faqs:
        fm_head = fm_raw.split("faq:")[0].rstrip()
        faq_lines = ["faq:"]
        for item in new_faqs:
            faq_lines.append(f"  - q: {json.dumps(strip_bold(item['q']), ensure_ascii=False)}")
            faq_lines.append(f"    a: {json.dumps(clean_urls(strip_bold(item['a'])), ensure_ascii=False)}")
        fm_raw = "\n" + fm_head.strip() + "\n" + "\n".join(faq_lines) + "\n"

    sentinel = "<!-- CLUSTER5_ENRICH_START -->"
    if old_faq_h2 in cur_body:
        base_part = cur_body.split(old_faq_h2)[0].rstrip()
    else:
        raise ValueError(f"Missing {old_faq_h2!r} in {rel_path}")

    if sentinel in base_part:
        base_part = base_part.split(sentinel)[0].rstrip()

    final_body = base_part + "\n\n" + sentinel + "\n\n" + body_block.strip() + f"\n\n{old_faq_h2}\n\n<FaqList />\n"
    h2s = re.findall(r"^## .+$", final_body, re.M)
    assert len(h2s) == len(set(h2s)), f"Duplicate H2 in {rel_path}: {h2s}"
    assert "{target=" not in final_body, f"Raw curly attr in {rel_path}"
    p.write_text("---" + fm_raw + "---\n\n" + final_body, encoding="utf-8")
    return len(final_body.strip())


def main():
    ai_tools = load_json("ai-tools.json")
    sd_data = load_json("short-drama.json")
    sd_tools = sd_data["tools"]
    sd_qas = sd_data["topicQas"]
    resources = load_json("resources.json")

    # Reusable table slices
    ai_chat_office_rows = [
        f"| **{t['name']}** (`{t['code']}`) | {t['category']} | {t['provider']} | {strip_bold(t['limitations'])} | <a href=\"{t['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方入口</a> |"
        for t in ai_tools if t["category"] in ("对话助手", "搜索与研究", "办公与翻译")
    ]
    ai_code_rows = [
        f"| **{t['name']}** (`{t['code']}`) | {t['category']} | {t['provider']} | {strip_bold(t['answerFirst'])} | {strip_bold(t['limitations'])} | <a href=\"{t['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官网</a> |"
        for t in ai_tools if t["category"] in ("编程开发", "本地AI及自动化", "对话助手")
    ]

    # 1. docs/ai/chatgpt-claude-gemini/index.md (+~3,200 chars -> ~11,700)
    ccg_extra = "\n".join([
        "## 六之二、全库三大主力 + 同类对话/搜索型 AI 工具网络与账号限制全景核对（{n} 款档案实录）".format(n=len(ai_chat_office_rows)),
        "",
        "切勿将网络代理通道连通性等价为产品全部账号可用性。下方汇总来自标准 AI 工具库中对话助手、搜索研究与办公翻译类目的全部官方限制界定（完整 45 款目录见 **[AI 工具全库探索页](/ai/)**）：",
        "",
        "| 工具名称与编码 | 分类 | 研发主体 | 核心使用限制、地区与账户条件边界 | 官方入口 |",
        "|---|---|---|---|---|",
        *ai_chat_office_rows,
        "",
        "### 6.2.1 实操红线声明（坚决不提供绕过资格与地区认证方案）",
        "- 不同平台对其支持服务国家或地区、付款方式、年龄及机构策略均有独立用户协议。本站仅提供合规的出口固定化（防止日常高频跳换 IP 引发正常账户异常警报）与代理分流知识，**不提供任何伪造海外个人资料、绕过企业审核或突破商用服务条款验证的教学**。",
        "- 在节点选择上如需对照香港与新加坡/日本/美西的节点覆盖及历史性能区间，请跳转 **[C-Atlas 全球节点图鉴](/nodes/)**。",
    ])

    # 2. docs/ai/coding-network/index.md (+~4,200 chars -> ~11,700)
    coding_extra = "\n".join([
        "## 六之二、全库编程开发、对话与本地自动化工具档案总对照（{n} 款真实限制录）".format(n=len(ai_code_rows)),
        "",
        "| 工具与编码 | 分类 | 出品方 | 工具核心用途概述 | 账号与费用/地区局限提醒 | 官方地址 |",
        "|---|---|---|---|---|---|",
        *ai_code_rows,
        "",
        "### 6.2.1 开发者高频大镜像与仓库走流量防爆清单（防止单次 `docker pull` 烧穿高倍月配额）",
        "1. **明确国内镜像 `DIRECT` 分流优先于全局匹配**：将中国大陆高校与云商公开 PyPI、npm、Maven 与容器加速仓库明确放于规则最前面走本地物理百兆千兆直连；",
        "2. **对 `github.com` / `huggingface.co` / `registry.npmjs.org` 绑入固定 `1x` 通道**：使用 **[Mihomo `exclude-filter` 策略写法](/tools/traffic-multiplier/)** 将高倍率专线隔离出去，防止半夜拉取 8GB 模型权重时悄悄扣成 24GB；",
        "3. **WSL2 / Docker Desktop 与本地 Clash TUN 并行注意事项**：确保在 YAML `tun.route-exclude-address` 留出 `172.16.0.0/12` 与 `192.168.0.0/16`，详情查阅 **[DNS 与 TUN 排障中心](/diagnostics/dns-tun-issues/)**。",
    ])

    # 3. docs/ai/short-drama/index.md (currently 836 chars -> build comprehensive ~11,500+ pillar guide)
    sd_rows_all = []
    for t in sd_tools:
        same_note = f"复用主实体 `{t['existingEntityId']}`（不拆重复实体页）" if t.get("existingEntityId") else "独立影视创作类档案"
        sd_rows_all.append(
            f"| **{t['name']}** (`{t['code']}`) | {t['category']} | {t['productType']} | {strip_bold(t['shortDramaRole'])} | {same_note} | <a href=\"{t['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方入口</a> |"
        )
    sd_pillar_faqs = [
        {"q": q["question"], "a": q["answer"]} for q in sd_qas[:10]
    ]

    sd_index_block = "\n".join([
        "## 四之二、为什么我们坚持「40 份工具独立归类与主实体复用」，严禁把「即梦」和「Seedance」、「Flow」和「Veo」、「剪映」和「CapCut」混为一谈？",
        "",
        "在网络上充斥着大量搬运自媒体文章把不同层级的产品混搅成一团误导新手。本站 AI 短剧与 AI 漫剧数据库严格遵守以下**跨库实体治理五项铁律**：",
        "1. **复用通用 AI 主实体 ID（不建同意图重复垃圾页）**：如 ChatGPT (`ai-chatgpt`)、Claude (`ai-claude`)、Gemini (`ai-gemini`)、Midjourney 等通用主力工具在总工具库与短剧库之间共用底层主实体ID；",
        "2. **严格拆清产品形态差异**：「即梦 AI 短剧工作室」属于综合创作工作室界面的集成工作流，「Seedance」则对应底层视频生成模型能力；「Google Flow」属于面向导演分镜串联的工作区环境，「Veo」是对应视频生成模型；国内「剪映」与国际版「CapCut」的收费项、导出权限、云盘体量与字体音乐商业授权体系完全独立核算——**绝不允许混淆功能边界或免费额度！**",
        "3. **不捆绑推销网络代理订阅**：本地剪辑（DaVinci Resolve / Premiere / 剪映）、多款国内直接可访问的大模型工位并不需要购买跨境代理即可完成生产流程，只有访问海外受地域限制的独立 SaaS 模型且确有官方合法账户资格时才涉及稳定网络链路问题；",
        "4. **绝不宣称「已完成真实全片连续播放或角色一致性实测」**：数据库明确如实披露：未实际投入金钱与拍摄生成成片时，**不编造任何「经本网实测第几代模型保持 100% 五官不变」等虚假背书**；",
        "5. **多币种与积分汇率显式分离**：美元月度订阅（如 Runway/Midjourney/ElevenLabs）、人民币年度会员（如国内大模型/即梦/可灵）以及按生成分辨率跳档扣费的「点数/积分」在上方成本计算器中按统一人民币等效单秒费率由创作者亲自估算输入。",
        "",
        "## 四之三、AI 短剧与 AI 漫剧全流程 40 份精选工具档案完整检索对照表（六大创作阶段）",
        "",
        "下表完整映射自数据库标准 `data/short-drama.json`（涵盖剧本策划、角色分镜、视频生成、创作工作室、配音音频与剪辑交付全部六大环节）：",
        "",
        "| 工具/模型/软件名称与编码 | 六大环节分类 | 产品技术属性 | 短剧生产分工说明（未构成成片效果保证） | 实体复用治理 | 官方网址 |",
        "|---|---|---|---|---|---|",
        *sd_rows_all,
        "",
        "## 四之四、实算示范：制作一部「12 集 × 每集 90 秒」微短剧时如何用计算器严控烧钱抽卡失控？",
        "",
        "在 AI 短剧工业化预算中最容易爆仓的并不是剧本对话开销（几毛到几十元文字成本几乎可以忽略不计），而是 **「视频生成抽卡返工率 ($K_{retry}$)」** ——若你未经分镜提示词锁定与角色三视图垫图就直接丢进生成模型盲抽，真实废片率常常高达 4 抽 1 甚至 8 抽 1！请参考下方两套对照运算：",
        "",
        "| 预算测算假设条件 | 粗放直接盲生模型（无分镜控制） | 严格分镜控制先图生再视频模式 |",
        "|---|---|---|",
        "| **剧集规模 ($N_{ep} \\times S_{per\\_ep}$)** | `12 集 × 90 秒 = 1080 秒` 净成片 | `12 集 × 90 秒 = 1080 秒` 净成片 |",
        "| **重绘抽卡返工系数 ($K_{retry}$)** | 若盲抽往往达 **`6.0` 倍**（需生成 `6,480 秒` 素材） | 先出固定分镜关键帧锁定后再动，假设压缩到 **`2.2` 倍**（生成 `2,376 秒`） |",
        "| **假设折算每秒算力平均费用 ($R_{sec}$)** | 假设 `¥0.35 / 秒` | 假设 `¥0.35 / 秒` |",
        "| **视频生成净耗时算力直接花费** | `6,480 × 0.35 = ¥2,268 元` | `2,376 × 0.35 = ¥831.6 元`（节省逾 63%！） |",
        "| **加计固定会员、配音与剪辑后总预算** | 加上不重复计费会员与人工 ≈ `¥3,500+` | 加上同样非重复计算软成本 ≈ `¥2,000` 左右 |",
        "",
        "## 四之五、关于版权与 AI 短剧平台上线合规前置阅读提示",
        "在正式启动批量算力充值之前，请务必通读专篇 **[九步工业化闭环流水线（含《最后一班灯》全案示范）](/ai/short-drama/workflow/)** 及 **[小说改编权、肖像音色与商用授权合规审查指南](/ai/short-drama/rights/)**。",
    ])

    # 4. docs/ai/short-drama/workflow/index.md (currently 1,665 -> build complete ~11,500+ playbook)
    wf_tools_rows = [
        f"| **{t['code']} · {t['name']}** | {t['category']} | {t['productType']} | {strip_bold(t['shortDramaRole'])} | {strip_bold(t['limitations'])} |"
        for t in sd_tools
    ]
    wf_faqs = [
        {"q": q["question"], "a": q["answer"]} for q in sd_qas[5:15]
    ]
    wf_block = "\n".join([
        "## 三之二、九大工位标准 SOP 实操细节与每关防返工质量门禁（Quality Gates）",
        "",
        "绝不能把生成式 AI 短剧当成「塞进去一句梗概自动吐出十分钟成片」的黑盒子。专业团队必须把流程严格拆成带质检闸门（Quality Gate）的九大环节，任何一环不及格绝不放行进入下一环高消耗烧卡步骤：",
        "",
        "| 环节序号与工位 | 明确输入物料 (Input) | 明确交付输出物 (Output) | 过关硬核验收闸门与防爆雷动作 | 失败最常见排查办法 |",
        "|---|---|---|---|---|",
        "| **01 故事策划与立项** | 目标题材、集数预算、版权状态确认书 | 6–20 集分集大纲（每集含冲突与结尾悬念钩子） | 检查每集是否有清晰视觉动作事件，杜绝通篇站在屋里干聊台词；核实原创/授权凭证 | 写不出强冲突时砍掉多线支线，回归单主线强矛盾 |",
        "| **02 分集剧本与分镜台本** | 审核通过的集纲、人物关系小传 | 精确到每一镜（Shot 1..N）的景别、时长（3–5 秒/镜）、台词与画面提示词 | 严格核对镜头物理连贯性（下一镜机位勿跨 180 度轴线跳乱），每句对白控制在 3–5 秒能念完 | 将复杂长动作拆为「特写手部+反应面部+全景切换」降生成难度 |",
        "| **03 角色三视图与场景定妆** | 剧本文字外形描述、美术时代风格指引 | 统一光影与服装的「正面/侧面/背面三视图」及主要固定内景空镜基准图 | 锁定固定的核心角色提示词模板与固定场景图，作为后续所有生成环节的 **图生图/首帧统一参照底座** | 一旦发现换角度人物长相判若两人，先调整提示词锁定固定服装纹理色号再继续 |",
        "| **04 静态分镜关键帧绘制** | 定妆角色参照图 + 台本单镜描述 | 每一镜头对应的高清首帧图片（含构图透视与人物站位） | **最低成本排查门禁！** 在低费用的出图阶段一次性审完穿帮、多手指、错位与透视错误，绝不把坏图带进昂贵的视频渲染环节！ | 出现肢体错误或背景文字乱码时局部重绘（Inpaint）而非整镜推翻重来 |",
        "| **05 动态视频片段生成** | 过审静态分镜首帧图 + 运镜动作指令 | 每段 3–5 秒动态视频原生镜头切片 | 控制单段生成幅度「小幅度自然微动（如推近/轻转头）」优于「剧烈全向飞奔打斗」，严密记录各片段真实 `K_retry` 抽卡倍数 | 画面突然崩坏扭曲时降低运动幅度权重、或改用「首尾帧锁定」控制两头姿态 |",
        "| **06 配音、口型与音频工程** | 定稿无错字台词本 + 动态视频片段 | 分轨人声干声（WAV）、背景气氛音（BGM）、环境拟音（SFX） | 逐帧确认人物情绪语调不机械读稿；严格留好原始音源及商业授权凭证，**禁止私自克隆使用真实明星名人原声线** | 语速赶不上视频镜头时切分段落配音或微调剪辑变速平滑对齐 |",
        "| **07 非线性粗剪、精剪与调色** | 全套分镜视频 + 分轨音轨 + 字幕文件 | 对齐节奏卡点、统一画面锐度、统一色调风格的无水印高码率成片工程 | 修复因各段 AI 模型出片造成的高频 Flicker 闪烁与分辨率差异，统一色彩查找表（LUT）消除拼接割裂感 | 画质发糊颗粒重时在专业软件做合理降噪锐化匹配，但不过度涂抹失真 |",
        "| **08 发行权利审计与平台过审** | 完整成片、全工具付费商业账单凭证清单、人物授权 | 可合法用于公开发布/商业投流的最终成片与权利留档档案包 | 逐一落实 **[版权与商业权利核查清单](/ai/short-drama/rights/)**；按主流短视频平台规矩如实标注「内容由 AI 辅助生成」 | 若发现版权音乐或字体缺失授权，立即替换进正规无版权或已购买商用素材轨 |",
        "| **09 播放复盘与单集模型校准** | 首轮投放的完播率/前三秒跳出率 + 实花积分账单 | 真实实测 $K_{retry}$ 系数修订版、提示词复用库、下季预算精准模型 | 比对真实花费金额与初期预算偏差（参考 **[预算计算器](/ai/short-drama/)**），沉淀角色与背景固定参考图资产实现下季单集再降本 | 若发现某镜头观众 3 秒大量流失，反查分镜台本钩子强度而非盲目归罪画面不够精致 |",
        "",
        "## 三之三、工程实战示例扩写：《最后一班灯》（6 场 90 秒先导短片完整镜头拆解脚本样本）",
        "",
        "为了证明分镜台本与工作流的实际可操作性，我们把主页提及的原创微短剧示范片段 **《最后一班灯》**（深夜便利店/加班办公楼主题，零真实名人侵权元素）前 5 个核心镜头直接按可交付给制作管线的工程颗粒度摊开：",
        "- **镜头 S01（空镜建立 · 3秒）**：雨夜城市高架桥下写字楼，整栋黑灯唯独 14 楼东南角孤亮一盏暖黄工位灯。`输入要求`：统一写字楼夜间固定基准建筑图；`运镜`：缓慢下摇（Tilt Down）切入窗口。",
        "- **镜头 S02（人物特写 · 4秒）**：工位主人物（设定编号 `Char_A`：穿深灰连帽衫与金属框眼镜）盯着电脑屏幕冷光映在镜片上，右手下意识摸向早凉掉的黑咖啡杯。`质量关键`：此处强制引用角色三视图固定人物面部细节与眼镜款式。",
        "- **镜头 S03（细节穿插 · 3秒）**：老式墙钟指针跳向 `00:45`，外卖保温袋边缘微晃滴下一滴雨水。`防踩坑提示`：**绝对避免让生图模型直接生画时钟数字文字！** 优先生成空白表盘后再由后期剪映/Premiere 叠加精准指针与表字，秒杀废片抽卡。",
        "- **镜头 S04（人物中景互动 · 5秒）**：走廊感应灯微闪亮起，值班保安（`Char_B`）推门探头提示「又要拉总闸了」，主角抬头挤出微苦一笑。`音频同步`：分两句短句分别配音，确保剪辑口型停顿留白充足。",
        "- **镜头 S05（转场收尾钩子 · 4秒）**：走廊灯灭回半明半暗，主角桌面弹出一条改变故事走向的神秘未读加密系统通知。`商业合规提示`：画面里的系统通知界面由后期矢量层清晰合成，不用模型糊字生成以免出现混乱文字穿帮。",
        "",
        "## 三之四、附表：九大工位背后对应 40 份数据库档案及官方局限全检表",
        "",
        "| 编码与工具档案 | 所属分类环节 | 技术属性 | 档案中明确描述的制作角色定位 | 官方核验及使用前必须留意的限制点 |",
        "|---|---|---|---|---|",
        *wf_tools_rows,
        "",
        "提示：涉及需要使用需跨境接入的云端平台工位（如 ChatGPT/Claude/Gemini 剧本对话或特定海外渲染节点）时，为防止频繁跳换账号归属地 IP 触发安全验证拦截，请务必在本地代理工具配置好固定的 **[AI 专用固定区策略路由](/ai/chatgpt-claude-gemini/)**。",
    ])

    # 5. docs/ai/short-drama/rights/index.md (currently 833 -> build ~11,500+ compliance handbook)
    sd_license_rows = [
        f"| **{t['name']}** (`{t['code']}`) | {t['category']} | {strip_bold(t['limitations'])} | <a href=\"{t['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">核验最新条款入口</a> |"
        for t in sd_tools
    ]
    rights_faqs = [
        {"q": q["question"], "a": q["answer"]} for q in sd_qas[10:20]
    ]
    if len(rights_faqs) < 8:
        rights_faqs.extend([{"q": q["question"], "a": q["answer"]} for q in sd_qas[:8 - len(rights_faqs)]])

    rights_block = "\n".join([
        "## 三之二、商用发行前不可遗漏的五大法律、合同与平台合规深度审计清单",
        "",
        "绝大多数创作者踩进封号甚至下架赔偿泥潭，并不是因为「画质还不够好」，而是把免费体验版软件生成的素材直接放进收费投放项目、或者未经原作者许可直接拿网文爆款剧情套用洗稿成短剧。上线商业投放（付费投流、品牌商单定制、平台分账剧）之前务必逐条清查以下五大模块：",
        "",
        "### 模块一：原著剧本、文字分镜与小说 IP 改编权利界线",
        "1. **拒绝「AI 改写网文充原创」**：哪怕把一部有版权的网文小说输入大模型，下达「帮我换掉所有人名和地名重写一遍」的指令，只要核心情节、主线因果结构与特定桥段走向构成实质性相似，法律上依然落入侵犯原著著作权改编权纠纷高危区；",
        "2. **合同白纸黑字留证**：改编第三方小说、漫画、剧本杀时，必须签订涵盖 **「视听作品改编权、信息网络传播权及全球商业化转授权/AI 生成衍生使用不排除」** 明确字眼的正式书面协议；纯个人 100% 原始创作项目也应同步保存带权威时间戳的早期创作草稿与剧本定稿留痕。",
        "",
        "### 模块二：人物面部肖像权、真人参照与特征风格边界",
        "1. **严禁直接塞入明星、网红或路人真实照片做「垫图参考」**：即便最后生成出的动漫角色与照片本人略有美化偏差，未经本人明确书面商业肖像授权许可而使用其面部特征进行商业短剧或漫剧带货发行，均触及严重肖像权与人格权侵权风险；",
        "2. **防范「提示词直接写具体现存商业动漫作品名或特定在世画师姓名」**：部分热门动漫剧集或知名画师具备极高识别度的著作权视觉元素保护（例如独特官方机甲设定、标志性服饰商标印花）。提示词应拆解为客观几何美术与光影色系词汇（如赛璐璐光影、冷暖对撞夜景、复古胶片颗粒），而不要硬写侵权特定知识产权名称。",
        "",
        "### 模块三：语音克隆声纹授权、BGM 配乐商用许可证与字体包合规",
        "1. **TTS / AI 声音克隆红线**：使用现代语音配音与克隆工具前，只选用工具平台**明确附带完整商用许可的官方内置系统音色**，或者使用与签约真人配音演员签有专门《声纹数字化合成与商业发行许可协议》的录音样品；**绝不扒取某位影视剧配音名家、明星或新闻主播声音切片拿去训练克隆！**",
        "2. **音效与背景配乐（BGM）极高频侵权坑**：哪怕用大模型写了纯背景旋律音乐，也必须查明该 AI 音乐生成工具对应套餐到底给没给商业用途许可（注意：**众多 AI 音乐平台对「免费版 Free Tier」生成的曲目强制声明平台保有版权且严禁商业使用或挂载广告分成；只有订阅期间生成的作品且按官方条款留好订阅付款凭证才允许商用发行！**）。此外使用剪映或 CapCut 曲库时务必看清「抖音内可用 vs 全网商用/海外投放/贴片广告禁用」标签限制。",
        "",
        "### 模块四：生成式工具会员等级差异与「水印/标注」平台合规铁律",
        "1. **账号等级决定归属权**：切忌「先用免费试用额度跑完了全套分镜视频，最后只充一个月最低档拿去发商用短剧」——极多服务平台在服务条款明确约定**免费期或未付费订阅期间生成的图片/视频片段，即便事后付费升级会员也依然不追溯赋予商业许可**！正式商用项目必须在确定购买了带清晰商业许可档位后再开启首帧及视频生成，并完整导出下载每张充值发票与当时官方 `Terms of Service` 条款快照 PDF 存证；",
        "2. **主流短视频及长视频发布平台标识义务**：上线分发阶段如实勾选或画面角标注明「画面由 AI 工具辅助生成」，严禁刻意抠除技术元数据试图伪装成真实拍摄的社会新闻或真人纪实影像欺骗公众。",
        "",
        "## 三之三、全库 40 份 AI 短剧/漫剧工具档案商业限制与官方条款直达验证总表",
        "",
        "| 工具名称与编码 | 所属创作环节 | 本数据库收录之核心使用条件与版权/权限警示摘要 | 最新条款官网核查通道 |",
        "|---|---|---|---|",
        *sd_license_rows,
        "",
        "建议结合 **[全流程九步工业化工作流](/ai/short-drama/workflow/)** 里的质量控制闸门以及 **[预算计算器主页](/ai/short-drama/)**，从立项阶段就把合规票据成本与真实返工算力预算一体规划完备。",
        "",
        "### 模块五：企业内部与商业发行归档的「四类不可缺少留证清单（上线审计包）」",
        "1. **原始脚本时间戳留证**：团队编剧原创大纲与分集剧本修改版本日期截图、或合法签字落款的小说版权改编合同正文归档 PDF；",
        "2. **会员期购买订单凭据**：生产所涉图像、视频生成模型及配音工具**处于有效商用付费订阅状态当期**的官网支付发票截图与对应当时服务条款网页保存件（严防事后补费不溯及既往纠纷）；",
        "3. **音频字体独立授权书**：使用的 BGM 作曲曲库商用授权编号、签约真人声优合作合同以及全部界面嵌字选用开源免费商用字体（如思源黑体/站酷系列或已采购字库证书）；",
        "4. **清晰平台生成标识披露**：发布前主动按照对应平台《合成内容标注管理规则》打好辅助生成提示，长期远离盗版、洗稿与侵权肖像声纹红线，保证商用账号长期稳定安全变现。",
        "",
        "### 模块六：跨库协同提醒——合法工具渠道并不强制捆绑网络代理购买",
        "- 制作端完全可按个人现有软件权限先从国产直连高清生成模型、剪映与本地开源工作流入手；即使未来拓展使用需境外接入的独立平台，也应首先确认自身具备完全合规的海外账号资质与付费许可，切勿信任何自媒体宣称「买了某个加速节点就自动包过平台风控和商用授权」的错误诱导。如需了解更多 48 项零成本公开合法资源，可转往 **[免费资源分享中心](/resources/)**。",
        "- **特别提示（海外商业投放版权差异）**：面向国内平台的商单授权字体和曲库未必天然涵盖海外短视频分发权限；如涉及双栖出海分发，务必单独核验字体、CapCut 海外曲库与 ElevenLabs 等语音工具在跨境区域的独立商业条款并保存原始付款凭据归档。",
    ])

    # 6. docs/resources/network-diagnostics/index.md (currently 1,122 -> build ~11,500+ troubleshooting + 48 resources)
    net_res_rows = [
        f"| **{r['name']}** (`{r['code']}`) | {r['category']} | {r['platform']} | {r['freeType']} | {strip_bold(r['answerFirst'])} | {strip_bold(r['limitations'])} | <a href=\"{r['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方入口</a> |"
        for r in resources
    ]
    nd_faqs = [
        {"q": r["qas"][0]["question"], "a": clean_urls(r["qas"][0]["answer"])}
        for r in resources[:8] if r.get("qas")
    ]
    if len(nd_faqs) < 8:
        nd_faqs.append({"q": "为什么做网络性能测试前必须先关掉代理用 Cloudflare Speed Test 测一次裸跑宽带基线？", "a": "如果您家里的光猫 Wi-Fi 退化到了拥挤 2.4GHz 频段或者小区出口此时正在维护抖动，即使挂再贵的国际专线代理也会跟着丢包高延迟。先剥离代理测好物理基线，才能科学分辨问题究竟在屋里路由器还是远端节点。"})

    nd_block = "\n".join([
        "## 三之二、全套无隐私入侵网络诊断工程 SOP：如何用免费公共工具在 180 秒内精准定损？",
        "",
        "在网络出现延迟波动、特定站点加载空白或怀疑线路绕路丢包时，切勿盲目下载来源未知的「网络修复大师 exe」，也不需要向陌生网页泄漏自己机场配置文件的秘钥。使用国际互联网基础机构公开提供的合规免费检测工具，按下面四步标准流程自查立判：",
        "",
        "### 第 1 步 · 使用 Cloudflare Speed Test 建立「裸跑物理宽带基线」（排掉家中路由瓶颈）",
        "1. 彻底关闭桌面或手机上的代理开关（保证本机走真实中国境内物理网关直连）；",
        "2. 访问 <a href=\"https://speed.cloudflare.com/\" target=\"_blank\" rel=\"noopener noreferrer\">Cloudflare Speed Test</a> 并观察完一轮全项测试——重点盯死左下与右上三个核心数字：**`Latency (Unloaded 空载)`、`Loaded Latency (带载缓冲膨胀延迟/Bufferbloat)` 与 `Packet Loss (丢包率)`**；",
        "3. **实操判定线**：如果在完全不开任何代理的情况下，家里物理连接就已经显示出 **`2% 以上 Packet Loss` 或 `Loaded Latency 瞬间飙升上千毫秒`**，故障 100% 锁定在你自己的光猫老化、2.4GHz 穿墙信号微弱或局域网有人狂占上行 P2P——先换回 5GHz Wi-Fi / 插千兆网线或重启光猫，再往下排查机场。",
        "",
        "### 第 2 步 · 对比 FAST.com 与单文件实测，拆穿「假高带宽虚荣指标」",
        "1. 开启代理切回你最常疑虑的节点，打开 <a href=\"https://fast.com/\" target=\"_blank\" rel=\"noopener noreferrer\">Netflix FAST.com</a> 看极简瞬时拉流峰值，点开「显示更多信息」记录下 **已加载延迟（Loaded）与上传速率**；",
        "2. 明白工程局限性：**`FAST.com` 连向距离出口最近的 Netflix 边缘缓存节点（CDN）**，它能证明该节点出站到流媒体缓存极顺滑，但不能拿来担保它跨太平洋直连访问北美开发服务器或特定私有接口一样快；日常代码库或 AI 上传表现，应当对照 **[测速工具差异原理详解](/benchmark/speedtest-tools/)** 中的单连接测试口径一并衡量。",
        "",
        "### 第 3 步 · 查询 RIPEstat / BGP 与 AS 自治域归属，辨别宣称线路与落地真相",
        "1. 在合法授权排障场景下，通过欧洲网络协调中心权威公共查询门户 <a href=\"https://stat.ripe.net/\" target=\"_blank\" rel=\"noopener noreferrer\">RIPEstat</a> 查询您当前**真实可见合法出口端点**（切忌泄露并向任何第三方上传私有节点密钥）的自治域编号（ASN）与路由广播记录；",
        "2. 理性区分概念：**节点列表里的地区旗帜汉字叫什么，不等于服务器芯片就物理插在哪个国家机房，也不等于你的 IP 在外部平台风控库里就归为原生本土家宽！** 掌握「机房广播 IP vs 原生归属 IP vs 家庭住宅宽带 IP」区别，详见 **[网络线路与原生 IP 研究专篇](/routes/)**。",
        "",
        "### 第 4 步 · 本机纯离线安全命令行排查与配置文件健康体检",
        "1. 如果需要检查终端与路由器为什么只有部分应用不走代理、或排查是不是本地配置 `rules:` / `dns:` 写入出错引发假死，立刻返回使用本站在纯本地浏览器内存沙盒运行且强制 `[REDACTED]` 隐私脱敏的 **[Clash YAML 结构检查器](/config/)**；",
        "2. 同时结合 **[全场景故障排查与可逆复原中心](/diagnostics/)** 一分钟确认系统日期时钟、系统代理残余状态和 Chrome 自带安全 DNS 设置。",
        "",
        "## 三之三、附表：全站收录 48 项合法公开免费网络检测、开发与学习工具全景库（均非破解及偷盗节点）",
        "",
        "为了帮您远离充满病毒木马陷阱的「破解版网络工具站」，下表汇集了全站经审计核对通过的 **全部 48 项合规公开免费资源**（清晰标注免费口径与限制境界；完整卡片检索浏览详见 **[免费资源中心主站](/resources/)**）：",
        "",
        "| 资源工具名与编码 | 分类 | 支持平台 | 免费界定口径 | 核心功能用途 | 使用必须注意的客观边界 | 官方入口 |",
        "|---|---|---|---|---|---|---|",
        *net_res_rows,
    ])

    jobs = [
        ("ai/chatgpt-claude-gemini/index.md", "## 七、常见问题解答", ccg_extra, None),
        ("ai/coding-network/index.md", "## 七、常见问题解答", coding_extra, None),
        ("ai/short-drama/index.md", "## 五、常见问题解答", sd_index_block, sd_pillar_faqs),
        ("ai/short-drama/workflow/index.md", "## 四、常见问题解答", wf_block, wf_faqs),
        ("ai/short-drama/rights/index.md", "## 四、常见问题解答", rights_block, rights_faqs),
        ("resources/network-diagnostics/index.md", "## 四、常见问题解答", nd_block, nd_faqs),
    ]

    for rel, old_faq_h, block, new_faqs in jobs:
        b_len = replace_faq_section(rel, old_faq_h, block, new_faqs)
        print(f"[{'OK' if b_len >= 10000 else 'LOW'}] {rel:44s} -> body {b_len:6d} chars")


if __name__ == "__main__":
    main()

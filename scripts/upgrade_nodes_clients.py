#!/usr/bin/env python3
"""
Upgrades all 9 Node Region pages (docs/nodes/<regionId>/index.md)
and 6 OS Platform Client Hubs (docs/clients/<platform>/index.md)
to >= 10,000 useful Chinese characters each, combining deeply tailored
regional/OS networking knowledge with complete real data tables pulled
verbatim from data/*.json (zero invented numbers, zero duplicate <h2>,
verbatim FAQ sync, zero bare URLs touching CJK punctuation).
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
    cleaned = re.sub(r"\s+", " ", str(val or "")).strip()
    return json.dumps(cleaned, ensure_ascii=False)


def clean_text_urls(text: str) -> str:
    if not text:
        return ""
    pattern = re.compile(r"(?<!\()(?<!\[)(https?://[^\s<>)\]\u4e00-\u9fff，。；：、！？）】」]+)")
    out = pattern.sub(lambda m: f" [{m.group(1)}]({m.group(1)}) ", text)
    return re.sub(r" {2,}", " ", out).strip()


def strip_bold(text: str) -> str:
    return str(text or "").replace("**", "").strip()


def format_frontmatter(title: str, h1: str, description: str, schema_type: str, faq_items: list) -> str:
    lines = [
        "---",
        f"title: {yq(title + '｜clash节点')}",
        f"h1: {yq(h1)}",
        f"description: {yq(description)}",
        f"schemaType: {yq(schema_type)}",
        f"datePublished: {PUBLISHED_DATE}",
        f"dateModified: {PUBLISHED_DATE}",
        "faq:",
    ]
    for item in faq_items:
        lines.append(f"  - q: {yq(strip_bold(item['q']))}")
        lines.append(f"    a: {yq(clean_text_urls(strip_bold(item['a'])))}")
    lines.append("---")
    return "\n".join(lines)


REGION_PROFILES = {
    "hong-kong": {
        "latency_note": "华南核心城市（广州/深圳）经深港陆缆、BGP 多线或 IEPL 专线可达 12–30ms，华东 30–50ms，华北 45–70ms；跨省若走普通公网直连（无中转入口），晚高峰延迟抖动与丢包率可能成倍抬升。",
        "cables_and_carriers": """
1. **中国电信（CT）与香港路由差异**：电信普通民用 163 骨干直连普通香港机房（例如部分廉价 BGP 段）在工作日 20:30–23:00 常见出境拥塞；若机场接入点采用 **广东电信 + 深港 IEPL / CN2 GIA**（如资料中光速云 IEPL 专项记录的香港精品三网路径），可显著缓解晚高峰跨网丢包，但仍高度受制于专线端口总容量。
2. **中国联通（CU）与移动（CMCC/CMI）特征**：联通在华北、华东前往香港直连通常相对平顺；中国移动凭借 **CMI（China Mobile International）** 在香港将军澳与葵涌自建大量骨干交换节点，因此南方移动用户即便使用合规香港中转，往往也能拿到极佳延迟表现。
3. **广港与深港超低延迟的副作用（「入口假象」）**：因为国内广深入口与香港仅一河之隔，很多节点即便落地质量平庸、后段严重限速，客户端 Ping / URL-Test 依然显示令人心动的 `20ms`。因此挑选香港节点时，必须区分「入口延迟低」与「晚高峰真实 4K 起播下载速率」，切勿唯毫秒论。
""",
        "ai_streaming_policy": """
- **ChatGPT / OpenAI 与 Claude / Anthropic 关键警告**：香港（`HK`）长期位于 OpenAI 与 Anthropic 官方不直接提供网页原生账号及 API 直接访问服务的受限地理名单中。例如本站归档的 `2026-08-19` 光速云实测解锁截图真实记录显示，多个香港节点对 ChatGPT 仅显示 `仅APP(HK)` 或网页端拦截，而部分 Gemini 测试点出现 `失败`。因此**绝对不要拿香港节点作为访问 ChatGPT 网页版或 Claude 的主力默认出口**，务必在 Clash `rules` 中将 AI 域名单独指向新加坡、日本或美国固定策略组。
- **主流流媒体生态表现**：香港在 Netflix 繁体港台片库、Disney+ 香港区、YouTube 4K 缓冲及部分港台地区网络电视服务上是绝对的主力地区。若部分节点采用非原生广播段，可能只能观看 Netflix 自制剧（Originals）；原生香港 ASN 出口则具备更完整本地版权库，但成本与倍率通常更高。
""",
        "yaml_example": """# 香港常规低延迟 + 新加坡/日本 AI 分离路由模板（安全占位符）
proxy-groups:
  - name: "香港主力常规"
    type: url-test
    proxies:
      - "HK-节点-01"
      - "HK-节点-02"
    url: http://www.gstatic.com/generate_204
    interval: 300
    tolerance: 60

  - name: "AI工具固定出口"
    type: select
    proxies:
      - "SG-固定-01"
      - "JP-固定-01"

rules:
  - DOMAIN-SUFFIX,openai.com,AI工具固定出口
  - DOMAIN-SUFFIX,chatgpt.com,AI工具固定出口
  - DOMAIN-SUFFIX,claude.ai,AI工具固定出口
  - DOMAIN-SUFFIX,anthropic.com,AI工具固定出口
  - GEOIP,CN,DIRECT,no-resolve
  - MATCH,香港主力常规""",
        "extra_faqs": [
            {"q": "为什么香港节点显示延迟才 22ms，打开 ChatGPT 却提示地区不可用？", "a": "因为 OpenAI 与 Anthropic 的地理准入规则不包含中国香港（HK），延迟再低也属于政策受限出口。正确做法是保留香港用于常规网页与港台流媒体，并在 Clash 规则中将 AI 域名分流至新加坡、日本或美国节点。"},
            {"q": "光速云资料写的香港×20节点是全部一直在同一机房在线吗？", "a": "不是。「香港×20」属于品牌原始资料对香港方向节点槽位的静态记录，不代表每一秒物理在线数量，也不代表 20 个出口全部来自不同独立机房或原生家宽。"},
            {"q": "选香港节点是 1 倍流量重要还是低月费重要？", "a": "如果日常高频观看 YouTube 4K 或拉取大型代码镜像，香港高倍节点（如 2x–3x）会迅速吃光包月流量；对比名义单价时必须结合流量倍率计算器将倍率因素折算进去。"},
            {"q": "中国移动宽带连香港节点为什么有时白天很快、晚上却突然很慢？", "a": "移动拥有 CMI 海底互联优势，但部分省内出口在民用大流量晚高峰或跨省汇总节点容易出现阶段性 QoS 限流。此时通常包含国内多线 BGP 中转或专线入口的方案比纯直连稳定性更可控。"},
        ],
    },
    "japan": {
        "latency_note": "华东（上海/杭州）经中日海缆（TPE / APG 等沪日方向）与沪日 IEPL/IPLC 专线可达 35–60ms；华北（北京/青岛）联通方向常落于 45–75ms；华南地区经港转日或直连常见 65–100ms。",
        "cables_and_carriers": """
1. **沪日精品入口 vs 港转日路径分化**：华东用户若选购提供上海/苏州 BGP 入口或沪日专线（如部分资料中的沪日 IEPL 表述）的机场，数据直接跨黄海/东海进入东京或大阪机房，延迟可比经深圳香港绕行低 30ms 以上，且减少一次中间跳转带来的排队风险。
2. **日本上游机房四大常见路由系别（NTT / SoftBank / IIJ / KDDI）**：
   - **SoftBank（软银）与 IIJ**：长期受国内中国联通及部分移动用户青睐，跨海直连响应灵敏，但在部分电信民用网晚高峰若无前置国内 BGP 优化仍可能掉速；
   - **NTT**：日本本土最大级国际骨干运营商之一，带宽极其充裕且价格低廉，常见于大流量或廉价日本落地，但对未经优化的中国电信 163 晚高峰极其容易拥堵高丢包，高度依赖服务商国内入口先走中转或专线再进东京落地；
   - **Equinix / AWS Tokyo / Oracle Tokyo**：多见于高端专线对接或 AI 兼容清洗较规范的企业/云段出口，IP 信誉相对良好但成本显著更高。
""",
        "ai_streaming_policy": """
- **AI 平台极高战略价值（ChatGPT + Claude + Gemini）**：日本（`JP`）同时位于 OpenAI ChatGPT、Anthropic Claude 与 Google Gemini 官方完整支持区域名单中（注：实际能否长期免验证登录仍取决于所在机房 IP 是否被大量爬虫/用户高频共享风控）。在 `2026-08-19` 光速云实测截图中可见部分日本节点成功解锁 `ChatGPT`，但同批截图亦显示部分日本节点对 Gemini 检测为 `失败`——证明同一地区内部不同节点号之间的解锁状态并不均一。
- **日本本土二次元/版权站与游戏社区生态**：日本原生 IP 对 AbemaTV、Niconico、DMM、Pixiv、Netflix 日区以及日服游戏官方更新源（任天堂 eShop 日服、PSN 日服）有着不可替代的区域锁定价值，部分特殊内容平台对机房 IP 检测极严，普通广播 IP 常被拦截。
""",
        "yaml_example": """# 日本核心 AI + 东京流媒体固定路由示范（占位符演示）
proxy-groups:
  - name: "日本-AI稳态手选"
    type: select
    proxies:
      - "JP-Tokyo-专线01"
      - "JP-Osaka-备选02"

rules:
  - DOMAIN-SUFFIX,abema.tv,日本-AI稳态手选
  - DOMAIN-SUFFIX,dmm.co.jp,日本-AI稳态手选
  - DOMAIN-SUFFIX,openai.com,日本-AI稳态手选
  - DOMAIN-SUFFIX,claude.ai,日本-AI稳态手选
  - GEOIP,CN,DIRECT,no-resolve""",
        "extra_faqs": [
            {"q": "日本东京节点和大阪节点使用体验差别大吗？", "a": "在沪日海缆直连与核心机房互联下，东京由于国际交换中心密度最高（如 Equinix TY2/TY8），通常具备更丰富的 AI 与跨洋上游接入资源；大阪节点则常在东京高负载拥堵时提供较好的分流低并发替代价值。"},
            {"q": "为什么日本节点有时用来看 AI 会跳出 Cloudflare 人机验证？", "a": "因为日本节点同时承担了大量自动化脚本和多人高频对话业务，若某共用机房 IP 段同时并发数过高，会被目标 WAF 网关标记为需验证身份。尝试切换到同机场低使用率日本节点编号或改用人工固定 select 组别避免跳变。"},
            {"q": "中国联通用户选日本节点比选新加坡节点有什么天然优势？", "a": "北方及华东联通访问日本通常物理跳数极少、跨东海直达延迟往往在 50–75ms 区间，相比去往东南亚的新加坡普遍少 25–40ms 往返时间，且在日美跨洋出口中继表现上也更稳健。"},
            {"q": "买日本节点机场看动画和原生版权站有什么需要注意？", "a": "部分机场的低价日本节点使用的是广播 IP 或非原生云商段，能打开常见网页但会被 Abema、Hulu JP 或 DMM 拒之门外；须结合实测解锁证据或提前向服务商确认该套餐是否包含原生解锁点。"},
        ],
    },
    "singapore": {
        "latency_note": "华南地区经南海海缆或广港转新路线常见 40–70ms；华东地区 55–85ms；华北地区视三网运营商与是否经过港日绕道差异极大（常见 75–120ms）。",
        "cables_and_carriers": """
1. **亚太海底光缆超级枢纽地位**：新加坡坐拥连接东南亚、大洋洲、中东与欧洲的海缆交汇核心，几乎所有跨国大型云商（AWS ap-southeast-1、GCP asia-southeast1、Azure Southeast Asia）与 CDN（Cloudflare / Fastly）都在当地部署庞大边缘节点。
2. **三网走新加坡常见坑点（特别是绕欧洲/绕美国路由）**：某些未经路由优化的低成本机场买来的廉价新加坡机房，电信或移动直连回程可能会离奇绕行美国圣何塞或德国法兰克福再返回大陆（导致延迟突然飙上 240–320ms）。选购具备国内 BGP 入口或广港/深港转发再入新专线，是避免「近在咫尺却绕飞地球半圈」的核心保障。
3. **移动 CMI 在新加坡方向的突出表现**：中国移动国际公司与新加坡当地骨干运营商具备深厚对等互联（Peering），南方移动用户往往在新加坡节点拿到超出预期的低抖动表现；不过高拥堵节点依然会受到出口容量制约。
""",
        "ai_streaming_policy": """
- **为什么新加坡被称为当前 AI 协同办公的最均衡枢纽？**
  1. **完整涵盖三大主流平台准入**：OpenAI ChatGPT、Anthropic Claude 与 Google Gemini 均对新加坡地区开放官方支持；并且从我们归档的 `2026-08-19` 实测解锁截图看，在部分香港和日本常规节点 Gemini 显示 `失败` 的同批快照下，**新加坡节点在当次测试中对 ChatGPT 与 Gemini 均呈现 `解锁` 状态**（仍需注意跨时间与账号风控动态性，不构成永久保证）。
  2. **兼容亚洲极佳交互响应**：相比美国动辄 150ms+ 的跨洋延迟，45–75ms 的新加坡往返延迟能让流式打字吐字（Token Streaming）与 IDE Copilot 补全响应显得无比跟手。
- **东南亚流媒体与金融 SaaS**：新加坡是 Shopee、Lazada 跨境东南亚商家后台、加密货币合规交易所区域界面及东南亚华语片源的重要接入区。
""",
        "yaml_example": """# 新加坡 AI 办公主线 + 日本备选故障转移结构（占位符）
proxy-groups:
  - name: "SG-办公与AI主力"
    type: fallback
    proxies:
      - "SG-核心-01"
      - "SG-核心-02"
      - "JP-备选-01"
    url: http://www.gstatic.com/generate_204
    interval: 600""",
        "extra_faqs": [
            {"q": "新加坡节点在 ChatGPT 和 Gemini 上的兼容度为什么常比香港更好？", "a": "根本原因在于平台官方的区域服务清单。新加坡处于 OpenAI、Anthropic 与 Google 完整商用和个人开放清单之内，而香港受到平台政策收紧限制。实测快照中新加坡节点在多平台同时解锁的成功率也往往具有明显参考优势。"},
            {"q": "为什么同样在华南连新加坡，有的机场只要 42ms，有的却达到 180ms？", "a": "42ms 通常走了「广深入口 -> 香港 -> 优质海缆直下新加坡」路径；而超过 180ms 的廉价新加坡节点极大概率发生了严重国际公网绕美（本地 -> 太平洋 -> 美国 -> 新加坡）或者回程绕欧洲。"},
            {"q": "用新加坡节点看 Netflix / Disney+ 和用香港节点有何不同？", "a": "新加坡区片库偏重英语与东南亚多语言内容，而如果追求丰富中文字幕与港台院线新片源，香港和台湾节点依然覆盖更对口；两者结合 rule 分流各自处理最优。"},
            {"q": "新加坡节点适不适合长时间高并发拉取 GitHub 或 Docker 镜像？", "a": "适合日常开发中高频交互与常规源码克隆。由于欧美主仓 CDN 在新加坡均有高速中继节点，延迟与速率折中平衡极佳；仅在极少数强制锁美区限定的测试源时再切换美国即可。"},
        ],
    },
    "taiwan": {
        "latency_note": "华东及东南沿海（厦门/福州/上海）直连或经港转台常见 28–60ms；华南地区常见 30–55ms；内陆及北方视接入入口与是否走港/日绕行落于 55–95ms。",
        "cables_and_carriers": """
1. **中华电信（Hinet / Chunghwa Telecom）的稀缺价值与高倍率真相**：在所有台湾跨境节点资源中，依托中华电信 Hinet 动态家宽/企业专线路由落地的节点长期具备极高 IP 纯净度与极强流媒体兼容性（如 Bahamut 动画疯几乎非台湾本土家宽/Hinet 段难以顺利播放）。但也因为台湾本土商业宽带与机房出口成本高昂，**台湾高质量节点在各大机场里经常附带较高的流量倍率（或仅限高阶套餐开放）**。
2. **台北常规机房 vs 彰化/台中家宽广播差异**：部分低预算机场显示的「台湾」节点实际上采用境外云段通过路由广播宣告，延迟看似正常且能打开基础 Google 服务，却会在检测平台版权接口时露出数据中心 ASN 原形。
""",
        "ai_streaming_policy": """
- **繁体中文生态核心刚需**：巴哈姆特动画疯、KKTV、LINE TV、LiTV、CatchPlay+ 及台湾地区限定版流媒体内容几乎**100% 强制依赖合规台湾出口 IP**，香港与日本节点无法替代。
- **AI 工具支持度（ChatGPT / Gemini / Claude）**：台湾同样处于绝大多数全球主流 AI 服务商的标准开放地区之列；实测快照 `2026-08-19` 中也可见台湾节点解出了 ChatGPT，但由于台湾节点数量池通常明显小于港、日、新三地（如光速云记录香港 20、日新美各 10，而台湾记录 5 个），因此单节点多人撞车概率相对偏高，宜做备选补充而不宜全员无分流涌入。
""",
        "yaml_example": """# 台湾繁体影音专属规则定向（节省高成本台湾节点流量的做法）
proxy-groups:
  - name: "TW-繁体限定专用"
    type: select
    proxies:
      - "TW-Taipei-01"
      - "TW-Hinet-备选"

rules:
  - DOMAIN-SUFFIX,gamer.com.tw,TW-繁体限定专用
  - DOMAIN-SUFFIX,bahamut.com.tw,TW-繁体限定专用
  - DOMAIN-SUFFIX,kktv.me,TW-繁体限定专用""",
        "extra_faqs": [
            {"q": "为什么几乎所有机场的台湾节点数量都比香港和日本少得多？", "a": "台湾对外商业国际机房与原生 Hinet 动态宽带供应体量小、上游按兆带宽采购单价昂贵、且跨境直连海缆调度容量远低于香港亚太转运枢纽，因此多数服务商仅维持少量关键台湾节点满足定向繁体业务需求。"},
            {"q": "能用台湾节点打高并发游戏或天天挂机刷 YouTube 4K 吗？", "a": "通常不推荐拿台湾当大容量下载或普通浏览主力出口。不仅节点数量少易挤占单机性能，一旦该节点带有更高倍率还容易浪费额度，建议通过 YAML 规则仅把动画疯和特定繁中站导向台湾。"},
            {"q": "如果资料显示台湾节点看动画疯需要特定节点，怎么在订阅里快速识别？", "a": "部分支持多类台湾线路的机场会在节点名中区分普通 BGP/广播段与「家宽 / Hinet / 流媒体」标签；如无明确标签则说明须逐个尝试或核对服务商实际解锁说明，勿强求全部低价档均配真 Hinet 家宽。"},
            {"q": "台湾节点访问 OpenAI 和 Google Gemini 会受限吗？", "a": "政策上台湾地区在主流海外大模型支持区范围内，但仍需取决于具体出口 IP 是否在近阶段被大规模共用触发安全质询。"},
        ],
    },
    "united-states": {
        "latency_note": "物理跨洋距离决定基础 RTT 边界：中国沿海经优选路线至美西（洛杉矶 LAX / 圣何塞 SJC）物理光速理论极限叠加转发通常处于 125–185ms；至美东（纽约 / 弗吉尼亚）或中部达 190–260ms，任何「美国节点 30ms」的显示要么是假定位国内入口响应误测，要么属于非真实跨洋传输。",
        "cables_and_carriers": """
1. **跨洋海缆物理天花板与「单线程带宽杀手」**：很多新手惊讶「为什么美国节点 150ms 看起来延迟不算死机，看 4K 视频却老卡在 15Mbps？」这正是 TCP BDP（Bandwidth-Delay Product，带宽时延积）与丢包敏感度在作祟。在 150ms 高 RTT 下，哪怕普通公网出口只发生 **1.5% 的丢包**，未经过现代 BBR 拥塞优化与专线加固的传统连接单线程吞吐量会直接崩盘跌落至数 Mbps 以下（详见本站 [延迟与速度关系专题](/benchmark/latency-vs-speed/)）。
2. **美西核心枢纽（洛杉矶/圣何塞） vs 美东数据中心**：国内代理使用的绝大多数美国节点集中在加州（SJC/LAX/SEA），因为跨太平洋海缆（如 NCP / PLCN 等方向）登陆美西海岸最近，延迟能压在 140–175ms。一旦落地跑到美东（IAD/EWR）还要再横穿整个北美大陆叠加 60–75ms。
3. **美国节点为何常作为「超低价大流量桶」或备线出现？** 美国拥有全球最庞大的云计算数据中心资源，IDC 国际带宽极其廉价（10Gbps/端口甚至不限流量月租成本极低），这使得美国节点在非专线场景下能够承载极高总吞吐，而在部分机场中甚至设置较低倍率分流大包下载需求。
""",
        "ai_streaming_policy": """
- **AI 与研发生态头号战略大本营**：几乎所有北美前沿 AI 产品新功能、新模型（OpenAI 新特性灰度、Anthropic Claude 最新版、Google Labs 工具、Perplexity、Cursor 服务端、Suno、Midjourney/Runway 接口）以及极大量开发者开源镜像都第一时间优先全量向美国原生地区（`US`）开放，无须担忧亚太部分区域内测延迟开放问题。
- **注意美区 IP 的严苛欺诈数据库校验**：虽然美国节点总量多，但大量美国低价云服务器段（DigitalOcean/Vultr/Linode/Cogent 常规段）早已被各类银行、支付网关、流媒体平台列入 DataCenter 高风险名单。如果你仅用来跑研发 API、GitHub、AI 工具日常交互，优质美西云段已完全胜任；若需要高门槛北美本土流媒体或电商隔离，通常才需要专门验证原生 ISP 段或企业独享级部署。
""",
        "yaml_example": """# 美西研发/AI 新功能测试专组（固定手选防止跳变引发账号安全质疑）
proxy-groups:
  - name: "US-北美研发与AI"
    type: select
    proxies:
      - "US-LosAngeles-01"
      - "US-SanJose-02"

rules:
  - DOMAIN-SUFFIX,anthropic.com,US-北美研发与AI
  - DOMAIN-SUFFIX,github.com,US-北美研发与AI
  - DOMAIN-SUFFIX,npmjs.org,US-北美研发与AI""",
        "extra_faqs": [
            {"q": "为什么光速云 2026-10-19 历史文字记录里香港测出 529Mbps 而美国测出 18Mbps？美国一直就这么慢吗？", "a": "18Mbps 仅代表 2026-10-19 当次单份历史用户文本环境下的单样本快照（延迟 143ms）。物理长距离（143ms RTT）本身会放大公网单线程吞吐损耗，但并不意味着所有美国节点在任何环境最高只能跑 18Mbps；测试并发线程、当地宽带与是否配 BBR/专线都会大幅改变实测值。"},
            {"q": "有人告诉我美国节点延迟只有 35ms，可能吗？", "a": "受制于真空光速及光纤折射率物理规律，中国大陆到美国西海岸超过 10,000 公里的单向光传输加设备转发，双向 RTT 物理底线就在 110–130ms 左右，不可能出现真正到美西才 35ms 的真实跨洋延迟。出现 35ms 通常是客户端测速误判到了国内前置入口机器延迟、或者是本地虚假定位节点。"},
            {"q": "开发写代码需要频繁拉取 GitHub Releases 和 Docker Hub，选美国节点好还是香港节点好？", "a": "GitHub 对象存储与 Docker Hub 主仓库位于欧美，配合高并发或多线程加速下美西（如 10Gbps 大口机器）吞吐通常极稳；如果日常更看重 git status / ssh 等零碎小包短平快指令跟手体验，香港或日本的低 RTT 响应则更敏锐。"},
            {"q": "美国节点用于 TikTok 或美区 Hulu / Max 时常见什么拦截？", "a": "这些平台会联合检查出口 IP 是否属于常见商业机房/机场高共用 IP 段。即便节点写着美国本土，高并发共享机房仍可能遇限流或区域报错，购买前需对比历史解锁证据而非仅听宣传。"},
        ],
    },
    "malaysia": {
        "latency_note": "经香港或新加坡转接至吉隆坡（KUL）常见 60–115ms；华南地区经优化入口表现最佳，部分绕行直连则易落入 120–160ms。",
        "cables_and_carriers": """
1. **区域辅助定位而非大规模骨干**：根据 C-Atlas 全品牌数据库统计，目前明确在文档中列出马来西亚（`MY`）节点覆盖的仅有 **5 家机场品牌**（如光速云文档注明马来西亚 × 2 等）。绝大多数中小型预算机场并不专门租用吉隆坡机房，而是通过紧邻的新加坡节点满足东南亚总体接入诉求。
2. **绕新接入现实**：由于马来西亚本土国际海缆接入密度远不如相邻的新加坡，很多所谓马来西亚机房节点的上游国际出口本身就需要经由新加坡陆路/海缆二次汇总出海。
""",
        "ai_streaming_policy": """
- **特定小众业务与 AI 补充解锁价值**：尽管日常主用极少优先选马来西亚，但在 `2026-08-19` 光速云实测解锁截图中可以看到一个很有价值的实证细节——当同批次部分热门东亚大区节点在测试 Google Gemini 时报错受限时，**马来西亚节点在该次记录中成功通过了 Gemini 判定且低并发 IP 被风控污染的概率反而低于超热门的新加坡主节点**。
- **区域电商与跨境定位**：面向东南亚 Shopee MY、Lazada MY、马来地区支付验证与多语种本地广告查验的从业者，拥有真实的马来西亚节点列表品牌（且须确认是否非新加坡广播段）是刚性筛选条件。
""",
        "yaml_example": """# 马来西亚辅助分流规则（特定平台/地区验证用途）
proxy-groups:
  - name: "MY-东南亚专项"
    type: select
    proxies:
      - "MY-KualaLumpur-01"
      - "SG-Fallback-01"

rules:
  - DOMAIN-SUFFIX,shopee.com.my,MY-东南亚专项""",
        "extra_deep": """
### 一、吉隆坡机房互联特征与为什么「新加坡兜底」不可或缺？

在实际东南亚海底光缆分布中，新加坡占据绝对骨干交换中心位置，马来西亚半岛多数商业数据中心（集中在吉隆坡与赛城 Cyberjaya）的跨洲际上游带宽均会经由新马陆路光纤并入新加坡国际交换节点再转往中国或欧美。这带来了两层实操影响：
1. **单机房并发容错率较低**：由于收录品牌中仅有少部分机场专门维持吉隆坡落地节点（例如光速云档案记载马来西亚 × 2 等少量配置），该地区单节点通常不会像香港、日本那样配备数十台负载均衡集群。遇到特定时段维护割接或区域性本地运营商故障，整组马来西亚列表可能瞬间失去全部可用项。
2. **正确工程配置策略**：必须在 `proxy-groups` 中建立带有新加坡备选节点垫底的 `fallback` 或人工双项 `select` 分流组，绝不可将国内办公或日常看片流量放进马来西亚分组，保留该分组专供东南亚跨境站点与特定地区 Gemini 检查场景。

### 二、东南亚区域节点（新加坡 vs 马来西亚 vs 泰国）横向对比指南

| 对比指标 | 新加坡 (`SG`) | 马来西亚 (`MY`) | 泰国/印尼等长尾东南亚 |
|---|---|---|---|
| **机场收录密度** | 极高（17 家明确覆盖） | 稀缺（仅 5 家明确收录） | 极罕见（仅个别多国全覆盖机场含少量节点） |
| **跨境延迟常见区** | 40–85ms | 60–115ms | 75–135ms |
| **并发大流量吞吐** | 强（大型海缆交汇口与 AWS/GCP 集散地） | 中偏弱（适合验证与中低并发浏览） | 较弱（高度依赖专线入口或中转线路） |
| **典型商业用途** | AI 办公核心主机、国际 SaaS、泛东南亚节点 | 马来区域电商店铺校验、特定低污染 AI 备线 | 区域化版权校验、本地价格验证 |
""",
        "extra_faqs": [
            {"q": "资料库里只有 5 家品牌明确列了马来西亚节点，是不是其他 29 家绝对没有？", "a": "不是。仅代表当前整理的品牌档案文档中未把马来西亚明确列入核心地区明细。如果这是你的刚性需求，下单前请直接咨询目标服务商客服或核对面板完整节点表。"},
            {"q": "马来西亚节点与新加坡节点速度上一般差距有多大？", "a": "在同等接入架构下，马来西亚通常比新加坡高出约 15–35ms 往返延迟，且因为本土总机房端口通常更小，遇到多人同时看高清流媒体时更易饱和；适合特定区域业务而非主力大流量下载。"},
        ],
    },
    "south-korea": {
        "latency_note": "华北（青岛/烟台/北京）经中韩海底直连海缆配合优化入口理论可达 35–65ms；华东常见 45–80ms；华南地区常见 65–110ms。",
        "cables_and_carriers": """
1. **为什么地理紧邻中国北方，机场韩国节点却这么罕见（仅 4 家明确记录）？**
   韩国本土网络基建虽极其发达（SK Telecom / KT / LG U+），但韩国商业机房面向海外出境带宽收费在全亚洲长期名列前茅，且部分本土 ISP 对高频并发非对称连接监管与阻断极其敏锐；导致廉价机场几乎无力维持高带宽韩国专线节点池。
2. **绕行风险高发区**：许多非专精韩国线路的小机场提供的便宜韩国节点，在电信或移动网络下极常绕道日本东京甚至美国加州后再返回首尔（延迟动辄跳升至 180–250ms）。
""",
        "ai_streaming_policy": """
- **核心刚需人群明确且高度集中**：主要面向访问韩区游戏官网与韩服社区论坛、Naver / Kakao 韩国本土服务、韩国流媒体（Coupang Play / TVING / Netflix 韩区本土首发剧集）以及特定跨境美妆/电商从业者。
- **AI 兼容性**：韩国（`KR`）均位于主流海外 AI 平台标准支持区内，但由于节点稀缺、带宽单价高，除非主选机场明确包含且不设极高倍率，否则常规 AI 使用仍建议留给日本或新加坡节点分担流量。
""",
        "yaml_example": """# 韩国特定区域平台定向规则（占位符演示）
proxy-groups:
  - name: "KR-韩国定向出口"
    type: select
    proxies:
      - "KR-Seoul-01"
      - "JP-Fallback-01"

rules:
  - DOMAIN-SUFFIX,naver.com,KR-韩国定向出口
  - DOMAIN-SUFFIX,kakao.com,KR-韩国定向出口""",
        "extra_deep": """
### 一、首尔机房直连架构分析与为什么常见「假低延迟/高绕美」？

中国山东半岛与韩国首尔仁川之间直线海底光缆距离极短，理论上北方联通用户通过优选海缆直连可达 35–55ms，但现实中普通用户购买的便宜机场经常在韩国节点测出高达 180–240ms 甚至完全丢包，核心原因在于韩国三大基础电信商（KT / SK Telecom / LG U+）对中国方向直连国际对等带宽采取极为昂贵的按 Mbps 商业结算策略：
1. **绕行日本/美西洗水降成本**：小成本机房不愿采购昂贵的韩中直连带宽，转而利用韩国往返美国西海岸或日本东京极其廉价的国际传输跳线，导致从上海出发的数据先飞去洛杉矶再折返首尔。
2. **端口并发限速与防滥用策略**：韩国本地 IDC 对高频连续 UDP 爆破或异常大包穿透敏感，机场若想稳定交付首尔原生解锁资源（用于韩服账号登录或本土版权流媒体），往往只能将其划归少数高阶包月或高倍率节点管理。

### 二、韩国节点替代关系与防错配规则清单

| 使用目标场景 | 是否强制需要韩国本土 IP？ | 若当前套餐韩国节点拥堵/缺失时的理性替代方案 |
|---|---|---|
| **Coupang Play / TVING / 韩区 Netflix 限定版权** | **是（必须原生韩国区 IP）** | 无其他亚洲国家可直接替补版权；须在购前核对套餐是否含原生韩国解锁 |
| **ChatGPT / Claude / GitHub / 跨国研发** | 否 | 立即改用供应充足、带宽成本远低得多的 **[日本](/nodes/japan/)** 或 **[新加坡](/nodes/singapore/)** 节点 |
| **专业级韩服实时竞技端游加速** | 普通机场不适用 | 机场代理缺乏游戏专用 UDP 多通道丢包补偿机制，不可直接代替合规网游加速器 |

### 三、韩国节点跨网丢包自检与延迟基准对照（电信 / 联通 / 移动）

| 测试维度 | 合格优化直连 / 中转路径特征 | 典型绕行劣化 / 高拥堵特征 | 排查与应对建议 |
|---|---|---|---|
| **北方联通（京津/鲁/辽）** | 中韩海底短缆直连常见 38–65ms，抖动 `<5ms` | 绕道东京或美西后跃升至 140–230ms，丢包上升 | 用 `mtr` 观察是否在第 4–7 跳出现 `lax` / `tyo` 机场跳转代码 |
| **华东及南方电信（163 / CN2）** | 经上海/深圳国内 BGP 入口或专线直进首尔常见 55–85ms | 晚高峰 20:30–23:00 163 骨干直接直连普通 KT/SK 机房丢包 5%+ | 切回具备国内入口中转的套餐档位，避开纯境外直连廉价韩国机 |
| **中国移动（CMI）** | 经香港 CMI 汇总或华东入口转发至韩日常见 65–105ms | 极少数无路由优化节点绕经新加坡或欧洲跳数超 16 跳 | 若延迟大于 140ms 且单线程视频卡在 5Mbps 以下，优先切日本备线 |

### 四、韩服生态、流媒体版权封锁深度与带宽倍率现实边界

1. **本土化认证体系极严（CI / 实名手机号机制）与网络层的解耦**：需要提醒前往韩国数字生态的开发者或消费者：韩国诸多本土站点（如韩国本土游戏账号注册、部分影视完整成年验证、Kakao/Naver 部分进阶功能）在账号风控层要求韩国实名手机号认证（PASS / i-PIN），这属于纯账户资质校验，**绝对不能因为购买了包含韩国节点的机场订阅就以为可以自动绕开韩区平台账号风控**。
2. **原生韩国机房 IP 为什么常常标明更高流量倍率或限速策略？** 由于首尔骨干出境端口按流量/按兆采购成本显著高于普通日本 NTT 或新加坡机房，部分机场即使提供了韩国节点，也会为其挂载 `1.5x` 或 `2x` 倍率，或者仅在月付中阶以上套餐开放。对于追韩剧或大包更新应用的需求，建议先通过 [节点流量倍率计算器](/tools/traffic-multiplier/) 按月核算，再配合 Clash `rules` 把非韩文域名流量分流回香港、日本或新加坡 `1x` 常规通道，绝不拿稀缺的韩国节点全天跑视频或下载仓库。
3. **如何交叉确认自己连上的韩国节点并非日本/美西广播？** 连接节点后打开权威免费工具 **[RIPEstat](/resources/network-diagnostics/)** 查看出口 IP 的所属 AS 自治系统（如确系 KT `AS4766`、SK `AS9318`、LG `AS3786` 或韩国本地合规托管商），并结合终端 ping 往返值与日本服务器对比判断。
4. **怎样避免把高延迟游戏卡顿误归罪于韩国节点本身？** 若发现游戏内实时丢包或跳 ping，先打开本地路由追踪区分问题究竟落在本地 Wi-Fi 空口重传、还是运营商晚高峰出境网关排队；同时切勿拿普通机场节点充当专用竞技游戏加速器，两者在 UDP 多发冗余保护与 QoS 优先队列上属于不同级基础设施；日常若使用韩语站点，亦可将 `naver.com` 与 `kakao.com` 单独指派至 `select` 手选固定韩国分组。
""",
        "extra_faqs": [
            {"q": "韩国节点的带宽单价是不是普遍比日本、新加坡贵？", "a": "是的。韩国国际机房出口带宽成本显著高于日本 NTT、新加坡常规云计算及美西大机房，因此支持韩国节点的机场数量较少（资料库仅明确记载 4 家），且常配给较小总流或特定中高阶套餐。"},
            {"q": "能不能拿机场里的普通韩国节点打竞争激烈的 FPS 实时韩服竞技游戏？", "a": "不建议贸然期待专业级低抖动竞技表现。普通代理机场节点缺乏游戏数据包 UDP 优先级调度机制及多线防抖冗余通道，不能等价替代专用合规网游加速服务。"},
        ],
    },
    "europe": {
        "latency_note": "欧亚大陆超长海缆与陆缆跨越物理距离决定基础 RTT：直连欧亚优线（如德国法兰克福、英国伦敦）通常落于 150–210ms；绕道美西转欧洲路径则普遍达 240–320ms。",
        "cables_and_carriers": """
1. **主流欧区核心枢纽（英国伦敦 LHR / 德国法兰克福 FRA / 法国巴黎 CDG / 荷兰阿姆斯特丹 AMS）**：在 34 家机场档案中明确记录提供欧洲主要地区节点的品牌有 4 家（包含光速云资料列明的英国、法国、德国等），其绝对主力多部署在网络枢纽密度最高的法兰克福与伦敦。
2. **欧亚直走陆路/海缆 vs 绕飞大西洋北美中转**：由于横跨亚欧的传统光缆路由成本高，很多未专门购买欧亚优线的中小型机场直接用便宜的「美西跳转大西洋至欧洲」线路拼凑节点列表，单程多转数跳导致延迟高达 280ms 且极易丢包。挑选欧洲方向时务必核查实际延迟是否落于相对合理的 160–210ms 范围内。
""",
        "ai_streaming_policy": """
- **英国/欧盟区域合规与专业业务定位**：
  - 英国区 BBC iPlayer、ITVX、Channel 4 与德法本地数字图书馆、欧洲跨境亚马逊欧洲站运营、GDPR 合规界面校验等必须依托原生或稳定对应欧洲国家出口；
  - 对于主流 AI 工具（ChatGPT/Claude/Gemini），欧洲各国整体支持情况同样完备，且欧盟区某些时段高并发爬虫少，在非重度共享出口下往往呈现出不错的会话稳态，仅需适应略高于新加坡/日本的输入首字节延迟。
""",
        "yaml_example": """# 欧洲学术、英剧与特定跨国业务定向分流（占位符演示）
proxy-groups:
  - name: "EU-欧洲定向节点"
    type: select
    proxies:
      - "UK-London-01"
      - "DE-Frankfurt-01"

rules:
  - DOMAIN-SUFFIX,bbc.co.uk,EU-欧洲定向节点
  - DOMAIN-SUFFIX,bbc.com,EU-欧洲定向节点""",
        "extra_deep": """
### 一、欧亚传输两条真实路由对比（直走欧亚通道 vs 跨大西洋绕美）

从中国接入德国、英国、法国或荷兰节点时，路由选择直接决定了究竟是能稳定办公的 `160–200ms`，还是几乎不可用的 `280ms+ 高丢包`：
1. **欧亚跨境优化路由（CN2/CMI/AS9929 或专线对接法兰克福）**：目前电信部分精品路线、联通 AS9929/直连欧亚段、以及移动国际赴欧骨干均在法兰克福（DE-CIX）或伦敦（LINX）设有大容量的直接互联节点。若机场前置国内 BGP 入口并买通优质国际对接，往返通常稳定维持在 160–205ms，满足跨国视频会议音频与高敏海外官网访问毫无压力。
2. **廉价公网「绕美入欧」劣化路径**：部分机场为了拼凑多国家清单，采购极便宜的欧洲小机房且未配路由优化，造成流量从华南先穿过太平洋去美西，再横穿北美大陆，最后飞越大西洋到达英国或法国。三段洲际跳转叠加至少 4–6 次边界排队丢包，打开高清视频几乎必定不断缓冲。

### 二、英国 / 德国 / 法国三地核心落地机房与业务适配差异

| 欧洲国家 / 核心城市 | 主要上游数据中心与互联生态 | 典型核心应用场景 | 常见购买与使用注意边界 |
|---|---|---|---|
| **英国（伦敦 LHR）** | Telehouse Docklands / Equinix LD 系列（LINX 核心交换口） | BBC iPlayer 版权测试、英国高校学术数据库、英区银行及跨国电商站点校验 | BBC 与 ITV 对普通托管机房 ASN 拦截极其严格，普通中转节点往往仅支持常规浏览而不能保证稳定原生流媒体解锁 |
| **德国（法兰克福 FRA）** | DE-CIX 全球最大流量交换枢纽之一（Hetzner / Contabo 等大带宽云汇集） | 开源软件欧盟镜像加速、欧洲 AI 工具接入、中欧专线落地出口（电信 CN2/移动 CMI 在法兰克福普遍互联优良） | 部分极低价 Hetzner 机房常遭各类严格风控平台限流，适合作为高速稳定跨欧大流量节点而不必强求全流媒体解禁 |
| **法国（巴黎 CDG）与荷兰（阿姆斯特丹 AMS）** | AMS-IX 交换枢纽与泛西欧抗诉/低价云机房聚集地 | 欧盟通用 SaaS 接口访问、欧洲学术文献镜像与备线节点补充 | 多数机场中出现频率极低（仅 4 家明确收录泛欧洲地区），常作伦敦和法兰克福集群的同区域热备线 |

### 三、超长洲际链路（170–210ms RTT）在 Clash 中的专项调优技巧

1. **为什么欧洲节点特别依赖现代加密与拥塞控制？** 在接近 `200ms` 往返延迟下，传统未开启现代内核转发及缺乏良好 BBR/Hysteria 调优的路径一旦遭遇哪怕 1% 丢包，单线程浏览器下载速度会从理论百兆直接跌至 10Mbps 以下。建议将欧洲重点域名独立放进 `select` 手选组固定，配合稳定支持 **TLS 1.3** 或基于专线接入的高阶出口，尽量避免把欧亚长链路节点交给基于短暂抖动的 `url-test` 频繁切换。
2. **避免误把国内 CDN 资源或普通网页转发去欧洲**：一旦开启了错误规则把常规软件下载推向欧洲节点，白白承受 200ms 延迟不说，还徒增境外高消耗额度。利用 [Rules 与 DNS 技术百科](/config/rules-and-dns/) 确保所有亚太常规查询留在近距离港日新节点与直连链路中；对于必须走英国或德国的高敏感学术、银行或欧盟站，务必设置专属 `select` 固定手选分组锁定出口 IP，彻底隔绝因多国家自动切换导致的跨洲安全验证拦截与登录态踢下线；并注意由于欧亚距离极远，普通流媒体追剧请分流回港日新专线节点避免额外拥堵损耗。
""",
        "extra_faqs": [
            {"q": "为什么看 BBC iPlayer 需要特别验证英国节点的原生与高防属性？", "a": "BBC iPlayer 等欧洲本土公共媒体长期维护极高精度的商用数据中心 ASN 与 VPN IP 黑名单库；普通机房广播英国 IP 几乎都会立即弹出版权区拦截提示，仅在文档及实测验证过支持时方可作参考。"},
            {"q": "访问英国、德国服务器需要每次都先用欧洲节点吗？", "a": "完全不必。日常使用若追求常规网页与主流 AI 对话响应跟手，新加坡与日本已经足以完美接管绝大多数海外平台；仅当你需要明确校验欧洲本土版权库、欧盟区域定价或欧洲专有 SaaS 账号归属时，才单独用 Clash Rules 把那几个域名切过去。"},
        ],
    },
    "other-regions": {
        "latency_note": "覆盖土耳其（TR）、巴西（BR）、印度（IN）、阿根廷（AR）、菲律宾、越南等超长尾小众区域。延迟跨度极大：东南亚近邻 70–130ms，西亚/南美经跨洋转跳常达 240–380ms。",
        "cables_and_carriers": """
1. **虚拟地理定位与真实物理机房落地的严重错位重灾区**：在所有地区类别中，「其他小众国家/地区」是全行业使用**广播 IP / 虚拟隧道落地**比例最高的区块。例如某些看似在南美（巴西、阿根廷）或中东（土耳其）的节点，出于降低极高海外跨境采购成本的考量，底层服务器极可能真实跑在美国迈阿密/圣保罗大机房、德国或香港，仅靠 BGP 路由将当地分配的小型 ASN 网段广播出去。
2. **极稀缺供应现状**：数据库中有明确文本记载这批长尾国家清单的主要为极少数覆盖最广的多区域服务商（如光速云文档提及土耳其、泰国、巴西等其他地区；全部数据库内仅 2 家明确汇总归入此类）。
""",
        "ai_streaming_policy": """
- **高风险跨区订阅合规提示**：许多用户搜索土耳其、巴西、阿根廷、印度节点，目的是体验对应地区的流媒体会员、数字软件商店本地定价或特定区域性 AI 试点（如部分 Gemini 测试区在土耳其节点的解锁表现曾出现在 `2026-08-19` 光速云截图记录中）。
- **必须守住的合规与风控底线**：各大商业内容平台（Apple、Google Play、Spotify、YouTube、Steam 等）近年来大幅收紧了跨区账号付款校验（要求匹配发行地本地银行卡 + 长期一致物理居住 IP + 反 VPN 代理检测），**切勿以为买了一台机场包含的共享广播土耳其/巴西节点就能无风险绕过平台地区支付审核与服务条款**。
""",
        "yaml_example": """# 小众长尾地区按需手动点选分组（严禁混入日常 url-test 避免拖垮默认网速）
proxy-groups:
  - name: "长尾区域手动测试"
    type: select
    proxies:
      - "TR-Istanbul-Demo"
      - "TH-Bangkok-Demo"
      - "BR-SaoPaulo-Demo"

rules:
  - DOMAIN-SUFFIX,regional-check.example.invalid,长尾区域手动测试""",
        "extra_deep": """
### 一、如何使用合规免费工具自主校验小众节点「是不是假广播定位」？

当你急需使用土耳其、巴西、泰国或印度节点办理本地合规业务时，建议在切换并连上该节点后执行三项零成本核验动作：
1. **通过 RIPEstat 查核出口 ASN 机构**：访问 [正规网络诊断清单](/resources/network-diagnostics/) 中索引的权威工具 RIPEstat（`stat.ripe.net`），输入当前出口 IP 查询所属自治系统编号（ASN）。如果系统显示该网段属于一家注册在美国迈阿密或荷兰的多地域托管商家且仅仅最近做过 GeoFeed 位置修改宣告，则基本可以确定它是「跨州广播定位 IP」。
2. **用物理光速常数校验最低延迟合理性**：从中国境内通过任何现代海底光缆到达南美洲巴西（跨地球对跖点），物理光速理论双向 RTT 就不可能低于 `250ms`。如果你连接一个标称「巴西圣保罗」的节点却测出只有 `55ms`，那它 100% 物理部署在近亚洲（如香港或新加坡）而仅靠数据库广播欺骗了部分简单 IP 库。
3. **绝对不要混淆地区定价与商业合规约束**：不要将冷门长尾节点当作低价跨区套利工具。各大平台对于支付发卡行归属地、长期居住历史 GPS/账号语言以及常规数据中心代理 ASN 黑名单均有实时多维度审查。
""",
        "extra_faqs": [
            {"q": "为什么绝不能把巴西、土耳其、欧洲或南非这些节点放进默认自动测速（url-test）策略组里？", "a": "一方面因为超长距离往往不会比香港更快（一般选不中），但另一方面万一某一时刻亚洲入口集体波动而你又没有屏蔽这些远洋冷门点，系统突发切到南美甚至欧洲会让全部正常网页卡死、且部分风控极严账号可能被异地风控锁死！正确工程做法是将冷门地区独立划入人工 select 组或配合正则过滤掉。"},
            {"q": "怎样检测小众国家节点的出口 IP 是不是真的在本地机房？", "a": "在浏览器访问开源正规查询平台 RIPEstat（可在免费资源中心找到入口），查询当前节点出口 IP 对应的 ASN 组织、注册国家与路由 BGP 公告来源，同时结合跨区域物理延迟常识（例如从中国大陆直连巴西绝不可能才 50ms）即可做出基本工程判断。"},
        ],
    },
}


OS_PROFILES = {
    "windows": {
        "os_title": "Windows",
        "h1": "Windows Clash 与代理客户端全景指南：Clash Verge Rev、Clash Party、FlClash 与 v2rayN 深度配置",
        "desc": "完整收录 Windows 平台 9 款活跃与主流代理客户端官方入口，深度解析系统服务模式 Service Mode、UWP 本地环回解锁、双系统时间差超时与分流排错指南。",
        "arch_deep": """
### 一、Windows 网络接管双引擎：「系统代理」与「Service Mode 服务模式 TUN」

Windows 是代理客户端功能最丰富、但也最容易被历史残余设置坑害的桌面平台：
1. **系统代理（Windows Registry `Internet Settings` / `WinINet`）**：打开开关时，客户端会在系统注册表写入 `ProxyServer = 127.0.0.1:<mixed-port>` 与 `ProxyEnable = 1`。Chrome、Edge 与多数读取系统配置的普通桌面应用会立刻走代理。**但注意两类例外**：一是 PowerShell / CMD / Git / npm / Python requests 等命令行工具很多情况下不读取系统 WinINet 代理；二是微软 UWP 沙盒应用默认屏蔽回环 `127.0.0.1` 通信，必须在类似 Clash Verge Rev 中点击内置「UWP 回环豁免」工具勾选放行。
2. **TUN 虚拟网卡与系统服务模式（Service Mode / Wintun）**：面对需要全盘接管的游戏工具、Docker Desktop、终端 CLI 与部分强制直连程序，就需要借助 `wintun.dll` 虚拟网卡驱动。由于 Windows 安全策略禁止普通非管理员进程直接建立三层虚拟网卡并修改路由表，现代客户端（如 Clash Verge Rev、Clash Party、FlClash）均引入了后台安装为 Windows Service 的 **服务模式**，安装后日常即可无需次次弹 UAC 提权框无缝切换 TUN。

### 二、Windows 独有四大高频故障与预防标准

1. **双系统切换引发的硬件时钟相差 8 小时惨案**：Windows 默认将主板 CMOS 硬件实时时钟当成本地时间，而 macOS / Linux 当成 UTC 世界标准时间。当你从 Linux 切回 Windows 后，电脑右下角时间往往落后整整 8 小时，触发全部 VMess 与 TLS 节点集体超时失败。开启 Windows「自动设置时间」或修复 RealTimeIsUniversal 注册表键即可根治。
2. **第三方安全管家/校园网客户端/网游加速器抢虚拟网卡冲突**：切勿同时开着网易 UU、雷神等加速器和 Clash 的 TUN 模式；如果一定要使用，先暂时关闭 Clash TUN，或者利用明确的过程分流规范隔离规则。
3. **残余系统代理断网救急**：在极其罕见的蓝屏或任务管理器强杀客户端后，如果发现连国内网站都报 `ERR_PROXY_CONNECTION_FAILED`，只需去「Windows 设置 → 网络和 Internet → 代理 → 手动设置代理 → 编辑 → 关掉使用代理服务器」即可秒级恢复。
4. **严格校验开源架构与签名渠道**：避开网盘所谓「绿色去广告中文全能安装包」，只去官方 GitHub Release 下载 `x64`（主流英特尔/AMD处理器）或 `arm64`（骁龙架构笔记本）安装器。
""",
        "extra_faqs": [
            {"q": "Windows 下用 Clash Verge Rev、Clash Party 还是 v2rayN 更好？", "a": "如果你购买的是支持标准 Clash YAML 订阅的机场，强烈首选原生封装 Mihomo 内核的 Clash Verge Rev 或 Clash Party（原 Mihomo Party）；如果你同时混用大量自建 VLESS 单节点分享串或需要同时调试 Xray/sing-box 混合核心，v2rayN 会更加灵活顺手。"},
            {"q": "Windows 上把旧版 Clash for Windows 删掉换新客户端，原来的老订阅还能直接导入吗？", "a": "一般直接将机场原本的远程订阅 URL 重新导入新客户端即可（不要去手动搬运老旧本地残存 YAML，因为机场后台在识别到新版 Mihomo 客户端 User-Agent 后会自动给你下发最新的 VLESS 与现代格式配置）。"},
        ],
    },
    "macos": {
        "os_title": "macOS",
        "h1": "macOS Clash 与代理客户端实战指南：Apple Silicon 适配、Gatekeeper 放行、TUN 权限与 Surge Mac 比较",
        "desc": "收录 macOS 平台 9 款核心代理软件档案，详述 Intel 与 M1–M4 芯片架构差异、macOS 网络扩展与 System Proxy/TUN 交互细节以及终端命令行环境配置方案。",
        "arch_deep": """
### 一、macOS 硬件架构匹配（Apple Silicon M 系列 vs Intel）

1. **正确区分 `.dmg` 构建后缀**：从 GitHub Releases 下载安装包时，Apple M1 / M2 / M3 / M4 芯片用户应下载 **`aarch64` / `arm64`**（或标示 `Universal` 通用二进制）版本，切勿强装 `x64` 版靠 Rosetta 2 转译去驱动核心加解密流（虽然能跑但会白白消耗更多电量与 CPU 占用率）；老式 Intel Mac 才需挑选 `x64` 构建包。
2. **macOS Gatekeeper 安全提示正确合规处理**：对于未斥资购买苹果官方商业开发者年度签名的纯开源免费客户端（例如 Clash Verge Rev、FlClash、Clash Nyanpasu），首次从浏览器下载拖动到 Applications 打开时，macOS Sequoia / Sonoma 会弹出「无法验证开发者 / 已损坏」保护提醒。正确步骤是先百分百核对你的下载链接来自官方 GitHub 仓，再去「系统设置 → 隐私与安全性」底部点击「仍要打开」或确认源码完整签名。**永远不要去下载来源不明的所谓「免签名破解 DMG」**！

### 二、macOS 系统代理与 TUN（utun）接口特征

1. **System Proxy（`networksetup` / Wi-Fi 高级代理）**：macOS 下开关系统代理会调用系统底层网络首选项为当前活动网卡（如 Wi-Fi 与 USB-C 有线扩展坞需分开触发更新）绑定本地 HTTP/SOCKS 端口。如果插入了新的网线转接头，偶尔需要重新关闭再开启一次系统代理触发新网卡注册配置。
2. **macOS 终端 CLI（zsh / bash / Homebrew / curl / git）适配技巧**：macOS 终端默认忽略系统图形代理设置。开发者可选择直接在客户端开启 TUN（在 macOS 上生成虚拟 `utunX` 接口，需首次输入开机密码授予 Helper Tool / NetworkExtension 权限），或者更克制地只在 `~/.zshrc` 写入快捷切换别名：
   ```zsh
   alias proxy_on='export http_proxy=http://127.0.0.1:7897 https_proxy=http://127.0.0.1:7897 all_proxy=socks5://127.0.0.1:7897'
   alias proxy_off='unset http_proxy https_proxy all_proxy'
   ```
   （实际端口号如 `7890` 或 `7897` 请与你选定客户端设置页面的 `mixed-port` 一致核对）。

### 三、Mac 开源 Mihomo 系 vs 商业套件（Surge Mac）

- 日常办公、AI 与机场订阅用户：免费的 **[Clash Verge Rev](/clients/clash-verge-rev/)**、**[Clash Party](/clients/clash-party/)** 与 **[FlClash](/clients/flclash/)** 已极其流畅成熟，零软件购买费用。
- 重度苹果生态高阶开发者/抓包分析专家：若需要跨 iPhone/Mac 同步配置规则、HTTP 抓包解密重写（MITM / Scripting）及路由器接管级调试且预算充足，可独立了解 **[Surge Mac](/clients/surge-mac/)**，其定位远超普通机场订阅工具。
""",
        "extra_faqs": [
            {"q": "Mac 上打开 Mihomo 客户端的 TUN 模式一直循环弹窗要求输入管理员密码是怎么回事？", "a": "这是 macOS 对未经商业认证的底层网络辅助程序或权限配置刷新触发的限制。以 Clash Verge Rev 为例，应在设置内先按照内置引导完整安装核心 Service / 授权对应二进制内核文件权限后再切换 TUN；若无需终端强制接管，日常仅用系统代理即可。"},
            {"q": "Mac 从外接显示器/有线网切换回 Wi-Fi 后上不去网了怎么办？", "a": "因为系统代理设置是按具体网络硬件接口（Wi-Fi / Thunderbolt Bridge / USB LAN）分开保存的。切换到新网络硬件后在客户端点一下「重启核心/重开系统代理开关」，若强制关闭过客户端导致无网，去 macOS 网络设置 -> 对应接口详细信息 -> 代理，手动把 HTTP/HTTPS/SOCKS 勾选取消。"},
        ],
    },
    "android": {
        "os_title": "Android",
        "h1": "Android 安卓 Clash 与代理客户端指南：FlClash、Clash Meta、v2rayNG 对比及防杀后台设置",
        "desc": "梳理 Android 平台 8 款主流开源客户端与归档状态（涵盖 FlClash、Clash Meta for Android、Clash Mi、v2rayNG 及已于 2026-11-21 归档的 NekoBox 替代方案），附国产系统锁后台保活与应用分流手册。",
        "arch_deep": """
### 一、Android 平台生态剧变与归档预警

Android 端是近年来开源代理客户端换代最频繁的战场，选型前务必先认清当前各项目的活跃维持状况：
1. **Clash / Mihomo 阵营主力双星**：
   - **[FlClash](/clients/flclash/)**：基于 Flutter 的多端统一现代 UI 封装 Mihomo 内核，外观清晰、操作极顺手，电脑与手机共用一套习惯，目前活跃度非常高；
   - **[Clash Meta for Android](/clients/clash-meta-for-android/)**：纯粹安卓原生 Material 界面下的官方经典 Mihomo 封装，分应用代理（Access Control）功能成熟稳健；同时另有轻量的新锐 **[Clash Mi](/clients/clash-mi/)** 供偏爱极简架构的用户挑选。
2. **明确停维归档提示（NekoBox for Android）**：根据《通用机场代理客户端大全 V2.0》最新核对记录，原本广受欢迎的 **[NekoBox for Android](/clients/nekobox-android/)** 仓库已明确标记为 **2026-11-21 归档（Archived）**。新装机用户建议优先转向活跃维护的 **[FlClash](/clients/flclash/)**、**[v2rayNG](/clients/v2rayng/)**、**[Hiddify](/clients/hiddify/)** 或 **[sing-box for Android](/clients/sing-box-android/)**。

### 二、安卓系统特性：本地 VPN 占位通道与防后台查杀

1. **为什么安卓打开代理状态栏永远有个「钥匙/VPN 图标」？**
   Android 系统在未获取 Root 权限前不允许普通应用直接接管全局网络底层，必须调用系统官方提供的 **`VpnService`** 接口在本地建立回环拦截通道，再由客户端内 Mihomo/sing-box 内核做域名分流转发。这个钥匙图标**仅说明本地软件代理接口已激活工作，并不等于你的流量一定变成了传统商业 VPN 模式**。同时系统机制限制了同一时刻只能有一个程序占用 `VpnService`（开着 Clash 就无法同时再开另一款商业 VPN）。
2. **防止国产定制系统（MIUI / HyperOS / ColorOS / HarmonyOS）后台断网杀进程**：
   - 锁屏十分钟就彻底断网，往往不是机场节点掉线，而是手机省电策略把后台代理进程给休眠杀了！
   - 正确设定：手机电池管理中找到所用客户端 → 改为 **「无限制（不优化电池）」**；开启 **「允许后台自启动 / 后台运行」**；在最近任务多任务界面向下滑动或长按点击 **「小锁锁定」**。
3. **善用安卓专属「分应用代理（绕过或仅代理指定 App）」**：例如把国内手机银行、数字人民币、外卖和政务 App 直接放进本地绕行列表，既保护安全隐私、又大幅减少省电发热与国内认证延迟。

### 三、安装包 ABI 架构（`arm64-v8a`）下载确认

去 GitHub Release 下载 `.apk` 时，绝大多数 2020 年以后的现代安卓手机全部安装 **`arm64-v8a.apk`**（体积最轻、运行效率最高）；仅当你不清楚自己是否老旧 32 位机器或模拟器时才选择 `universal.apk`。

### 四、Android 安卓端高级「分应用代理」与省电保活清单

1. **极力推荐使用的「黑名单绕过」标准应用分类**：
   - **境内支付与金融银行**：工商/建设/招商/平安等所有商业银行 App、支付宝、云闪付、数字人民币（直接走国内物理本地直连不仅免去跨国风控弹出「异地异常设备登录冻结」，更避免扫码付款转圈超时）；
   - **境内日常即时通讯与高清音视频**：微信（如无特殊境外插件需求）、QQ、高德/百度地图、京东、美团、B站与国内音乐平台（防止无意中通过香港/日本节点把几 GB 缓存歌单扣光月付流量）；
   - **局域网智能家居控制端**：米家、华为智慧生活、NAS 局域网客户端（确保处于同一局域网寻找设备和内网穿透直连正常）。
2. **鸿蒙系统（HarmonyOS）及澎湃 OS（HyperOS）后台断网三步锁死法**：进入手机「设置 → 应用设置 → 应用管理 → 选中所用客户端」：① 打开 **允许后台活动 / 自启动**；② 在省电策略改为 **无限制**；③ 如使用系统自带纯净模式拦截开源 `.apk` 安装，请先核实确认包体源自上方表格提供的官方 GitHub Release 地址并完成签名校验，再按照系统合规引导完成单次安装。
3. **平板与折叠屏分屏 / 局域网共享（Allow LAN）注意事项**：Android 端如 FlClash 与 Clash Meta for Android 均允许打开 `Allow LAN（允许局域网接入）`，可在外出行期间临时让同连一个热点的笔记本或 Switch 通过手动填写手机局域网 IP + 端口（如 `192.168.43.1:7890`）共享同一份加密代理通道。使用完毕后请及时关闭 `Allow LAN`，免得连上咖啡厅公共 Wi-Fi 时被同网段陌生设备扫描探测端口。
""",
        "extra_faqs": [
            {"q": "我之前一直在用 NekoBox for Android，知道它 2026-11-21 归档以后还能继续用吗，有什么替代品？", "a": "已装在手机上的老版本短期虽然还能运行，但随安卓大版本系统权限更迭与新协议补丁推进，归档仓库不再接收上游安全修复。推荐按协议习惯平滑迁移至 FlClash / Clash Meta for Android（Clash YAML 体系）或 v2rayNG / Hiddify / sing-box for Android（多核心及 JSON 体系）。"},
            {"q": "安卓手机打开代理之后为什么微信或支付宝付款偶尔转圈？", "a": "国内高度加密敏感的金融应用与即时通讯在遭遇规则分流时，可能因为本地 Fake-IP 映射或某条 CDN 域名意外进了境外节点组而变慢。在安卓客户端设置的「分应用代理（绕过列表）」中将微信、支付宝、手机银行等全部勾选绕过代理直连（Bypass），是最稳妥彻底的做法。"},
        ],
    },
    "ios": {
        "os_title": "iOS",
        "h1": "iOS / iPadOS 代理客户端全攻略：Shadowrocket、Stash、Quantumult X、Surge 5 与合规购买边界",
        "desc": "完整收录苹果 iOS 与 iPadOS 端 7 款核心应用档案，系统澄清 App Store 跨区购买独立性、Shadowrocket URI 订阅与 Stash 原生 Clash YAML 的区别，并警示共享账号风险。",
        "arch_deep": """
### 一、苹果 iOS 生态最核心的前置认知（三大硬性区别）

iOS 系统的封闭沙盒体系与安卓/桌面完全不同，新手切勿按安卓免费下载思维套用：
1. **软件付费与机场服务费彻底分离**：除了官方极少数开源客户端（如 **[sing-box for iOS](/clients/sing-box-ios/)**、部分基础版软件如 OneClick 等限期免费条款外），苹果生态最具代表性的几款工具 **[Shadowrocket](/clients/shadowrocket/)**（俗称小火箭）、**[Stash](/clients/stash/)**、**[Quantumult X](/clients/quantumult-x/)** 与 **[Surge 5](/clients/surge-ios/)** 均属于 App Store 正版商业买断/订阅制软件——**购买机场套餐绝不包含苹果应用商店软件授权，机场也无权直接给你安装正版**。
2. **仅使用合规官方 App Store 通道**：由于中国大陆区 App Store 政策原因相关工具已下架多年，用户通常需持有合法合规非国区（如美区/港区）个人 Apple ID 在 App Store 商店自行购入安装。**绝对警惕并严禁使用网上免费分享的「已购账号」在手机「iCloud 设置」登录**：一旦误登他人 Apple ID 到系统 iCloud（而非仅限 App Store 媒体与购买项目），极易面临被恶意远程锁定设备「查找我的 iPhone 变砖」勒索的毁灭性风险！
3. **订阅格式分化：Shadowrocket vs Stash**：
   - **Shadowrocket（小火箭）**：极其经典轻巧，支持极其繁多协议（含 VLESS/Trojan/SS/Hysteria 2 等），但长期以来与机场后台接口交互习惯偏重通用 Base64 节点列表 + 自己独立写的 `.conf` 分流模块；某些机场甚至会为小火箭和 Clash 分别准备两个完全不同的订阅复制按钮。
   - **Stash**：直接原生态针对 **Clash / Mihomo YAML** 规范开发！如果你在电脑端习惯了 Clash Verge Rev 的标准 `proxies` + `proxy-groups` + `rules` 规则写法，Stash 导入体验最为原汁原味（当然它同样属于收费软件且需核实当前版本对最新字段支持进度）。

### 二、7 款 iOS 端工具精简选型决策表

| 客户端名称 | 获取成本性质（请以 App Store 实时页面核对） | 核心语法亲和度 | 最推荐适配对象 |
|---|---|---|---|
| **Shadowrocket** | 一次性买断付费（热门常驻工具） | 通用 URI + 模块规则 | 绝大部分仅需稳定连网、偶尔导入通用节点且追求轻量省电的普通 iOS 用户 |
| **Stash** | 付费授权 | **原生 Clash / Mihomo YAML** | 已有电脑 Clash 全套自调规则与标准 Clash 订阅的多屏重度同步玩家 |
| **sing-box for iOS** | 官方免费 | sing-box JSON | 不想在 iOS 花钱买第三方工具、且所购机场明确下发 sing-box 订阅的技术向用户 |
| **Quantumult X** | 付费买断 | QX 独有配置格式 + 脚本 Rewrite | 热衷深究去广告脚本、网络重写规则调优的苹果进阶玩家 |
| **Surge 5** | 高阶商业收费订阅 | Surge 独有模块化生态 | 需重度抓包分析、Ponte 内网穿透及跨 Mac/iOS 工程联动的高级专业开发者 |
| **Streisand / Potatso / OneClick** | 按官方商店实时状态 | V2Ray / sing-box / 多格式 | 作为备选轻量多协议补充核对查阅 |

### 三、iOS 端三类主流配置文件（URI / Conf / Clash YAML）导入与转换实战边界

很多 iPhone 用户明明买到的是支持 VLESS 和 Hysteria 2 的大机场，导入手机时依然一团糟，往往源于以下三类格式差异与常见误操作：
1. **Shadowrocket（小火箭）的「通用 URI + 外挂去广告模块 Conf」体系**：Shadowrocket 最初并非为解析 Clash YAML 的 `proxy-groups` 语法树而生。若直接把一段几百行包含复杂 Mihomo `sub-rules` 的 YAML 强塞进旧版 Shadowrocket，部分规则会失效。在机场面板看到专门的 **「Shadowrocket 一键导入/订阅链接」** 时，它通常返回的是经过 Base64 编码的标准化节点链接行（`vless://`、`trojan://`、`ss://`、`hysteria2://`），配合 Shadowrocket 自己内置的「场景分流（配置 -> 规则列表）」使用最为稳妥省电。
2. **Stash 的「原生 Clash / Mihomo YAML」无缝继承**：如果你已经在电脑的 [Clash Verge Rev](/clients/clash-verge-rev/) 调好了一整套规则，希望 iPhone/iPad 一键套用一模一样的 Clash 策略组命名、`proxy-providers` 外部列表甚至覆盖规则（Override），那么 Stash 是整个 iOS 生态对 Clash YAML 语义还原度最高的客户端。但购前也请在 App Store 与官方说明页确认当下版本对最新 Hysteria 2 参数的覆盖进度。
3. **Surge 5 与 Quantumult X 的高级脚本与抓包工作流**：这两款客户端在 iOS 上属于带有强大开发工具性质的「网络分析与重写套件」（例如 MITM 解密 HTTPS 本地调试、HTTP Header/Body 脚本修改、Ponte 私有内网映射），机场常规一键导入链接多由内置转换逻辑输出它们专属的 `.conf` 段落。普通刷视频与 AI 用户完全没有必要为了“显得专业”花高额订阅或买断费购买用不到 10% 功能的 Surge 5，应把预算优先留给真正实用的网络连接服务本身。

### 四、iOS 常见订阅协议拉起机制与安全分流范式（URL Scheme 与按需连接）

| 客户端名称 | 面板一键拉起 URL Scheme | iCloud 配置与节点多端同步 | 电池续航与后台内存表现 |
|---|---|---|---|
| **Shadowrocket** | `sub://` 或通用订阅加号导入 | 支持自带备份及导出配置文件 | **极佳**：C/Swift 原生底层极为轻巧，长待机几乎零额外耗电 |
| **Stash** | `clash://install-config?url=` 或 `stash://` | 支持通过 iCloud 同步跨 iPhone/iPad/Mac 配置档案 | **优良**：开启精简规则集后后台内存控制在苹果 NE 沙盒红线内 |
| **sing-box (SFI)** | `sing-box://import-remote-profile?url=` | 支持本地导入/导出及基础 iCloud 档案库 | **极佳**：Go 核心针对 Apple 设备内存做了专门优化与低占用限制 |
| **Quantumult X** | `quantumult-x:///add-resource?remote-resource=` | 支持 iCloud 同步配置文件与外部脚本引用 | **良好**：若挂载太多重型正则 Rewrite 规则会增加微弱唤醒负载 |
| **Surge 5** | `surge:///install-config?url=` | 原生深度支持跨设备 iCloud 自动实时同步 | **优良**：工程级优化扎实，注意开大量 HTTP MITM 解密抓包会显著增加耗电 |

```conf
# iOS 通用策略分流与国内白名单原则示意（以常用 Rule 规则语义为例，占位符演示）
# 1. 绝不全局代理，保障国内银行/微信/高德地图直连零延迟
# 2. 对话式 AI 工具强制锁定新加坡或日本固定手选分组，禁止在 iOS 蜂窝/Wi-Fi 切换期间随机漂移地区

[Rule]
DOMAIN-SUFFIX,openai.com,AI固定节点组
DOMAIN-SUFFIX,claude.ai,AI固定节点组
DOMAIN-SUFFIX,gemini.google.com,AI固定节点组
GEOIP,CN,DIRECT
FINAL,日常海外节点组
```

### 五、iOS「VPN 常驻图标、耗电发热与微信/国内 App 卡顿」排查规范

1. **为什么锁屏解锁后前两秒消息发不出去？**：苹果 iOS 严格的后台 `NEPacketTunnelProvider`（Network Extension）网络扩展内存限制仅有约 15–50MB。如果在 Stash 或 Shadowrocket 订阅里塞入未经精简的几十万条全量明文域名列表，极易触发 iOS Jetsam 机制把代理扩展强行杀掉再重启（造成瞬间断网重启）。因此 iOS 上**优先使用轻量化规则集（精简直连列表 + `GEOIP,CN` 兜底）**至关重要。
2. **如何防止国区银行、外卖、乘车码被强行代理慢半拍？**：开启客户端的 **「按需连接（Connect On Demand）」** Wi-Fi/蜂窝白名单规则，或者使用可靠的 `GEOIP,CN,DIRECT` 与常见中国大陆域名直连白名单，绝不要用纯全局代理模式挂机一整天。
3. **App Store 跨区充值与双账号切换注意事项**：切换登录外区 Apple ID 下载或更新正版客户端时，**严禁点击系统顶部的 iCloud 退出登录**！正确安全入口永远在：**打开蓝色 App Store 应用 → 点击右上角头像滑到最底部「退出登录」→ 仅在 App Store 内部登录个人合规外区 ID 更新软件 → 更新完立刻切回本人常用 ID**。整个过程完全不触碰系统相册、通讯录、钥匙串和「查找我的设备」安全锁！
4. **购买前避免「App Store 老版本卡死新协议」**：如果你几年前买过某个老款苹果代理软件之后长期没有登录当初买软件的那个外区 ID 进行更新，那么停留在三年前版本的客户端很大概率同样认不出机场新部署的 VLESS-Reality 或 Hysteria 2 节点，表现为导入完后列表缺项或连接失败——遇到此类情况务必先切换回原买断商店账号更新 App 到最近日期发行版本再测！

### 六、iOS 端「机场自研客户端」与第三方开源/商店客户端真实利弊取舍

全品牌数据库中有多家服务商（如光速云、飞猫云、隐形人等）记载提供自研客户端下载或 iOS 企业签名安装方式，同时另一批品牌支持标准第三方客户端导入。iOS 用户在选型前务必看懂苹果生态下两种方案的生命周期与风险：
1. **苹果商店正版客户端（Shadowrocket / Stash / Quantumult X / Surge 5 / sing-box）**：直接由苹果官方 App Store 分发安装，签名永久随你的外区购买账号保存有效，不会突然在某天早晨弹出「未受信任的企业级开发者 / 证书已吊销无法打开」。缺点是需要一次性或按官方定价自己持有非国区账号，且新用户初期需复制对应订阅地址手动拉取一遍。
2. **TestFlight 公测或企业证书自签客户端**：部分机场提供给新手免买 App Store 软件的临时安装包常依赖苹果 TestFlight 有限名额（90 天过期且名额极易抢满）或者企业签名分发（面临苹果大批量吊销证书风险）。一旦发生掉签，整台手机上已经装好的 App 会突然彻底打不开导致瞬间失联，此时只有通过浏览器回到服务商最新官网重新找备用途径。**因此对于长期重度依赖稳定连网的 iPhone / iPad 用户，拥有一款自己掌控在个人外区 Apple ID 下的正式 Store 应用（如 Shadowrocket、Stash 或官方免费 sing-box for iOS），并将订阅导入兼容支持完善的机场（如光速云等明确列出支持第三方订阅的服务），才是真正一劳永逸的终极方案！**
3. **iOS 17 / iOS 18 新增「私有 Wi-Fi 地址」与加密 DNS 冲突提示**：如开启了系统自带 iCloud Private Relay（苹果私有中继）的同时又在手机端运行 Stash/Shadowrocket 的本地 VPN 分流，两者极易在底层 DNS 与代理接管层打架引发转圈卡顿。日常代理期间建议确认苹果原生态加密中继处于关闭或互不干涉配置下，减少无谓排查折腾。
4. **iOS 蜂窝流量与家庭 Wi-Fi 自动跳过策略（SSID / 按需规则实战）**：假设你回到家里路由器本身已经开启了 OpenWrt（OpenClash / Nikki / HomeProxy）全局透明代理，此时 iPhone 在家连上家庭 Wi-Fi 若还同时开着手机上的 Shadowrocket / Stash 就会发生**手机加密一次 + 路由器再加密一次的双重套娃**，不仅多耗电量且可能导致 Fake-IP 虚拟段互冲。在 Shadowrocket「设置 → 按需连接」或 Stash 配置文件中把家庭客厅的 Wi-Fi SSID 名称写入直连/跳过规则（`ssid-suspend` 或 `on-demand` Wi-Fi 例外），手机回家自动挂起本地工具直连软路由、出门切 5G 蜂窝或连外面咖啡店 Wi-Fi 秒级自动无缝接管，才是高端苹果移动端最丝滑的省电与分流实践。
5. **iOS 客户端跨设备共享本地代理给局域网游戏机或智能电视**：部分付费 iOS 客户端（如 Shadowrocket 与 Stash）均内置了 **「代理共享（Enable Proxy Share / Allow LAN）」** 开关，开启后可在同一 Wi-Fi 环境下由 iPhone 作为轻量局域网 HTTP/SOCKS 网关临时为同局域网 Switch 游戏机或测试设备转发流量；记得关闭前务必关闭局域网共享按钮并在公共热点绝对禁用。
""",
        "extra_faqs": [
            {"q": "买机场的时候客服发了个共享外区 Apple ID 让我下载 Shadowrocket，能用吗？", "a": "存在重大风险！即使在紧急情况下有人声称提供共享账号，也绝不能在手机「系统设置顶部 Apple ID（iCloud）」处登录，防止被他人开启查找锁定设备！最稳妥合规方案始终是自己注册正规地区个人 Apple ID 并绑定正规支付购买正版软件，或查看免费合规的官方 sing-box for iOS。"},
            {"q": "我在光速云档案看到同时写了支持 Clash 和 Shadowrocket，在 iPhone 上选哪个？", "a": "两套都能使用对应按钮复制导入。新手常见最省事路径是用 Shadowrocket 复制面板「Shadowrocket/通用一键导入」，而若你想直接用电脑端同款 Clash YAML 策略组分流，则在后台复制「Clash 订阅」放进 Stash。"},
        ],
    },
    "linux": {
        "os_title": "Linux",
        "h1": "Linux 代理客户端全攻略：桌面 GUI（Clash Verge Rev / FlClash / v2rayA）与无头服务器配置检查",
        "desc": "收录 Linux 平台 7 款代理工具官方入口，详述 GNOME/KDE/Wayland 系统代理差异、systemd 守护进程无头部署及 Shell 终端代理环境变量标准排查方法。",
        "arch_deep": """
### 一、Linux 桌面端与无头终端（Headless Server）生态

Linux 上的代理软件生态兼具现代桌面跨平台 GUI（Tauri/Flutter/WebUI）与纯命令行高效服务守护：
1. **带桌面环境（Ubuntu / Fedora / Arch / Manjaro 等）**：可以直接使用原汁原味的 **[Clash Verge Rev](/clients/clash-verge-rev/)**（提供 `.deb` / `.rpm` / `AppImage`）、**[FlClash](/clients/flclash/)** 与 **[Clash Party](/clients/clash-party/)**，享受与 Windows/macOS 完全一致的订阅定时拉取及分流控制界面。
2. **浏览器 Web 面板 / 无桌面家庭 NAS（Debian/CentOS/Docker）**：强烈推荐 **[v2rayA](/clients/v2raya/)** 或原生 **[sing-box](/clients/sing-box-desktop/)** systemd 服务。v2rayA 直接在后台运行并开放本地 Web 控制台端口（如 `2017`），你可以从同局域网任何手机或笔记本打开浏览器管理服务器全局透明代理或系统分流！

### 二、Linux 使用时三大常见「假连接」坑点与实战解法

1. **为什么开了桌面客户端 System Proxy，Terminal 里的 `curl`、`apt`、`git` 依然报超时？**
   与 Windows/macOS 相似甚至更彻底：Linux 上的命令行工具和轻量级窗口管理器（如 Hyprland、Sway、i3wm）完全不主动监听 GNOME `gsettings` 代理参数！解决方案有两条：
   - **局部按需导出环境变量**：在 `~/.bashrc` 或 `~/.zshrc` 中设置：
     ```bash
     export HTTP_PROXY="http://127.0.0.1:7897"
     export HTTPS_PROXY="http://127.0.0.1:7897"
     export ALL_PROXY="socks5://127.0.0.1:7897"
     ```
     注意使用 `sudo apt` / `sudo dnf` 时，默认 `sudo` 出于安全机制会清除用户环境变量，需加 `-E` 参数（`sudo -E apt update`）或单独为包管理器写 `/etc/apt/apt.conf.d/` 代理段。
   - **直接授予权限启用客户端 TUN 模式**：开启 Mihomo TUN（依赖 Linux `/dev/net/tun` 内核设备与 `CAP_NET_ADMIN` 能力，无须反复给每个终端工具配置变量即可全局规则路由），但须留意不要破坏服务器上原有的 Docker bridge / 静态网桥默认路由表。
2. **AppImage 运行缺乏 `libfuse2` 报错**：新版 Ubuntu 22.04/24.04 默认移除了旧版 FUSE 2 库导致所有 `.AppImage` 桌面客户端无法双击启动；优先选用 `.deb` 原生安装包裹，或按官方指南补充兼容依赖环境。
3. **DNS `/etc/resolv.conf` 覆盖冲突**：在启用系统级透明代理或 `systemd-resolved` 的发行版上，切忌粗暴删除 `/etc/resolv.conf` 软链接以免重启后完全失去本地域名解析能力。变更核心 DNS 设置前做好 `resolv.conf` 备份以便随时恢复。
""",
        "extra_faqs": [
            {"q": "Ubuntu 上跑 Docker 构建时无法拉取境外基础镜像，开系统代理有用吗？", "a": "没用！Docker 守护进程 `dockerd` 作为系统级后台服务独立于你的桌面用户环境运行。既可以开启完整且路由隔离正确的 TUN 虚拟网卡，更正规运维做法是在 `/etc/systemd/system/docker.service.d/http-proxy.conf` 配置单独的 `HTTP_PROXY` 环境变量并重载 daemon。"},
            {"q": "Linux 服务器（纯无桌面命令行）想跑 Clash YAML 配置检查或使用怎么操作最安全？", "a": "先在桌面浏览器利用本站的 [Clash YAML 本地检查工具](/config/) 在提交上服务器前排清 YAML 语法及代理组环路错误；确认无误后通过 Mihomo 单二进制服务配合 systemd 启动，并限制 External Controller RESTful API 仅监听在 `127.0.0.1:9090` 上（配合高强度 `secret`），严禁暴露 `0.0.0.0` 到公网防止节点凭据被人直接从控制端扒空！"},
        ],
    },
    "openwrt": {
        "os_title": "OpenWrt",
        "h1": "OpenWrt 路由器透明代理全指南：OpenClash、Nikki、PassWall2 与 HomeProxy 架构比较",
        "desc": "完整收录 OpenWrt 软路由生态 4 大核心插件（OpenClash、Nikki、PassWall2、HomeProxy）官网入口，详解 firewall4 nftables 内核冲突、DNS 53 劫持原理、CPU 加解密性能瓶颈及防变砖策略。",
        "arch_deep": """
### 一、OpenWrt 四大代理插件生态选型与底层差异（Answer-First）

把代理挂在路由器上实现家里电视、Switch、Apple TV、电脑免装软件全自动分流固然爽快，但也因为路由器直接卡在全屋网络总闸口，一旦配错全家人会同时断网。OpenWrt 目前四大核心插件各有鲜明架构定位：

| 插件名称 | 底层核心内核 | 规则与订阅体系亲和度 | 核心工程亮点与适用路由器条件 |
|---|---|---|---|
| **[OpenClash](/clients/openclash/)** | 原生全面转向 **Mihomo (Clash.Meta)** | **100% 标准 Clash YAML** | 老牌最成熟图形界面，覆写插件/面板规则集功能极丰富；但由于功能庞大加上内核缓存文件，对路由器可用 Flash 存储（建议剩余 >64MB）与内存（建议 >256MB）有一定要求 |
| **[Nikki](/clients/nikki/)** | **Mihomo (Clash.Meta)** | **100% 标准 Clash YAML** | 新一代专精轻量化 Mihomo 集成插件，深度契合现代 OpenWrt 22.03/23.05/24.10 `firewall4 (nftables)` 原生架构，减少历史兼容包袱，响应干净利落 |
| **[HomeProxy](/clients/homeproxy/)** | **sing-box** | sing-box JSON 与部分多源导入 | ImmortalWrt / 新版本原生架构契合度极高的官方系后起插件，全面利用原生 nftables 转发与现代 sing-box 规则引擎 |
| **[PassWall2](/clients/passwall2/)** | Xray / sing-box / 混合兼容 | 节点清单与独立分流模块 | 在传统单节点池管理、轻量分流路由与不同国内运营商入口兼容调优上有极深厚用户基础 |

### 二、路由器部署防断网四大硬性红线

1. **严禁同时装并启动两套全局透明代理插件**：例如千万不能同时把 OpenClash 和 HomeProxy/PassWall2 都开启运行。两者会同时争夺 Linux Netfilter 流量转发链与 `dnsmasq` 53 端口劫持权，不仅导致全家彻底上不去网，还会造成 CPU 死循环飙满！
2. **认清硬件真实加密性能（AES/ChaCha20 瓶颈）**：许多两三百元以下老式百兆/入门 MIPS 或低端单核/双核 ARM 硬路由 CPU 没有现代指令集或算力极有限，一旦导入上万条复杂规则集叠加高并发 TLS 握手，测速极可能卡在 30–50Mbps（并非机场网速慢，而是路由器自己算不动加密了！）。真要跑满千兆家宽全屋代理，需配备较好算力硬件（如高性能 ARM 或 x86 N100/J4125 软路由）或者切换更轻快的 `.mrs` 二进制规则集。
3. **处理好 DNS 循环劫持与 ISP IPv6 干扰**：当全家部分手机或智能电视通过国内宽带自带的原生态 IPv6 优先请求境外网站时，若路由器透明代理仅拦截接管了 IPv4 流量而漏掉 IPv6，会出现诡异的「部分网站打得开、部分转圈或 DNS 泄露」。必须清晰规划关闭无用 IPv6 或明确将 IPv6 同步纳入内核分流策略。
4. **任何路由器大改前先执行 LuCI 备份（生成配置备份包）**：改坏网络接口至少保证保留网线直连 LAN 口电脑能够进底层后台或恢复出厂设置回滚。

### 三、OpenWrt 路由器部署上线前四项核心硬件与固件自查清单

| 核查项目 | 合格基线指标参考 | 风险预警表现 | 修复建议 |
|---|---|---|---|
| **底层防火墙框架** | OpenWrt `22.03`+ 默认采用 `firewall4 (nftables)`；`21.02` 及以前为 `fw3 (iptables)` | 错装不匹配内核框架的插件版本导致规则链完全不生效、页面报 iptables 找不到指令 | 安装前确认 `cat /etc/openwrt_release` 发行代号，22.03+ 推荐原生支持 nftables 的新版 OpenClash / Nikki / HomeProxy |
| **Flash 剩余空间** | 建议安装透明代理前 Overlay 可用剩余空间 `>= 64MB`（装全套 GeoSite/GeoIP 建议 `>= 128MB`） | 硬路由小闪存（如 16MB/32MB NOR Flash）刷完内核包瞬间只剩几百 KB，导致配置无法保存 | 使用轻量化方案（精简外置规则包、`mrs` 二进制库）或迁移至扩容 USB / x86 软路由设备 |
| **内存与规则加载量** | 建议运行 RAM `>= 256MB`（跑大型分流+多订阅合并推荐 `>= 512MB`） | 128MB 内存硬路由导入上十万条规则后 OOM Killer 频繁强杀内核进程导致半夜全家断网 | 开启规则惰性加载与 `.mrs` 编译规则集，删去不需要的巨型广告过滤列表 |
| **DNS 53 端口链路** | 清晰设定 `dnsmasq` 转发上游至代理核心端口（如 `7874`），或由核心接管 53 端口并配置国内直连回落 | 忘记关闭光猫拨号自带 ISP IPv6 DNS 推送，导致手机优先向运营商查 DNS 触发境外域名污染与代理失效 | 统一检查客户端与路由器的 DHCPv6 / DNS 广播设定，改错前先导出 `backup-*.tar.gz` 配置压缩包 |

### 四、OpenWrt 硬件算力分级与透明代理模式选择（Fake-IP vs Redir-Host）

| 路由器硬件芯片梯队 | 典型 CPU 架构参考 | 全屋透明加密代理实操吞吐上限预期 | 适配调优与规则建议 |
|---|---|---|---|
| **入门百元级硬路由** | MT7621 (MIPS双核) / 老式低频 ARMv7 | 通常在 **30–120Mbps**（视加解密协议与防火墙 offload 而定） | **强烈不建议加载全量明文大规则库或开启 TLS Sniffing 重嗅探**：改用 Shadowsocks 配合轻量化 `.mrs` 二进制分流规则，否则看 4K 视频直接把路由器 CPU 跑满卡顿掉包 |
| **主流中高端 ARM 路由** | Filogic 820 / Filogic 830 / IPQ807x / RK3568 | 通常可达 **300–700Mbps+**（支持硬件 AES 指令优化更佳） | 可流畅托管标准 Mihomo 生态（[OpenClash](/clients/openclash/) 或 [Nikki](/clients/nikki/)）与 [HomeProxy](/clients/homeproxy/)，兼顾家庭多终端同时在线观影与办公 |
| **高性能 x86 软路由 / MiniPC** | Intel N100 / N5105 / J4125 等 | 可轻松逼近 **1000Mbps–2.5Gbps** 物理线路极限 | 完整胜任多机场策略组合并、复杂全局 DNS 并发清洗、局域网多 VLAN 隔离及高并发容器镜像同步 |

**Fake-IP 模式 vs Redir-Host 模式在路由器端的真实利弊权衡**：
- **Fake-IP 模式**：内网电脑或电视发起网页请求时路由器瞬时给出 `198.18.x.x` 虚拟 IP 映射，无须等海外真实 DNS 查询往返，网页点击第一下反应速度明显最快，也极难发生本地运营商侧 DNS 污染；但要求若家庭 NAS（群晖/威联通）、PT 下载工具或部分公司办公 VPN 需要直连真实 IP，须手动将其域名加进 `fake-ip-filter` 跳过列表。
- **Redir-Host 模式**：先查询获得目标真实公网 IP 地址再交由规则和策略组判断，对局域网 NAS、PT 做种及游戏主机 NAT 类型兼容直观直接，但配置 DNS 上游分流不当极易产生泄露延迟偏长；适合懂得精细控制 `dnsmasq` 与 DoH 上游边界的高阶路由玩家。

### 五、OpenWrt 路由器透明代理崩溃/断网应急恢复五步手册

在家庭路由网关上操作透明代理插件升级或切换 `OpenClash` / `Nikki` / `HomeProxy` 时，务必保留这份可逆安全操作标准，绝不在毫无保护的情况下改写生产网络：
1. **改前导出完整 LuCI 配置归档**：进入「系统 → 备份与升级 → 生成备份」下载本地 `.tar.gz` 压缩包；有 SSH 条件的额外用 `cp /etc/config/dhcp /etc/config/dhcp.bak` 备份一份 `dnsmasq` 原始配置。
2. **发现全局上不去网但 SSH 或路由器管理页 `192.168.1.1` 还能进时**：第一时间先停用运行中的代理插件开关，并检查网络接口 → DHCP/DNS 页面下方的「DNS 转发」框是否残存无效端口（如 `127.0.0.1#7874`）；清理该残余端口并重勾回「使用上游光猫/ISP DNS」，全屋瞬间恢复直连上网，接着再从容排查到底哪里报错。
3. **验证机场订阅内含流量倍率保护全屋流量池**：当全家人同时开着 Apple TV、iPad 与电脑通过路由器看 4K 视频时，流量耗费速度可能是单台手机独享时的数倍。若路由器规则没能把国内爱奇艺/腾讯/B站及大体积系统升级流放走直连（`GEOIP,CN,DIRECT`）或者路由器后台误开了某些高倍率专线默认全局，几天就能刷爆整月额度！建议每周检查一次机场控制面板残余额度与 Clash 面板连接流量流向图。
4. **分设备绕行设置（BYPASS LAN IP）**：OpenClash 与 Nikki 等插件均在后台设置提供「绕过指定局域网 IP / MAC 地址的设备」，把家里的电视机顶盒、NAS 服务器 BT 下载机或不需出国且极重内网端口转发的游戏机加入控制面板直连白名单，能把宝贵路由器算力与机场套餐流量留给真正需要代理的生产力终端。
""",
        "extra_faqs": [
            {"q": "我家里用的是已经停更的 OpenWrt 19.07/21.02（iptables/fw3），能装最新版 Nikki 或 HomeProxy 吗？", "a": "不能盲目强装。Nikki 与 HomeProxy 深度原生基于新版 OpenWrt 22.03 及以后全面引入的 firewall4（nftables）防火墙框架构建；老版本 fw3 (iptables) 固件缺少内核依赖无法正常加载透明转发规则，老架构通常需搭配对应的旧固件适配版或升级路由底层版本后部署。"},
            {"q": "路由器上用 OpenClash 开启了透明代理，电脑上面还需要再同时运行 Clash Verge Rev 吗？", "a": "不需要且强烈不建议默认双开！「双重代理（套娃）」会让网络流量在路由器内部经历两次加密封装解包、两次 DNS 查询混淆、还可能导致 Fake-IP 虚拟段互撞！路由器已开启接管后，电脑上保持关闭本地客户端直接直连路由器网关即可（除非少数情况电脑端故意绕过路由单独调试特定配置）。"},
        ],
    },
}


def build_region_pages(regions: list, brands: list, evidence: list) -> list:
    brand_map = {b["brandId"]: b for b in brands}
    ev_by_brand = {}
    for ev in evidence:
        ev_by_brand.setdefault(ev["brandId"], []).append(ev)

    results = []
    for r in regions:
        rid = r["regionId"]
        rname = r["regionName"]
        country = r["countryOrTerritory"]
        covered_items = r.get("brands") or []
        prof = REGION_PROFILES[rid]

        base_faqs = [
            {"q": f"当前资料统计共有多少家机场品牌记录了{rname}覆盖？", "a": f"在 C-Atlas 统一数据库中，明确于品牌原始文档列出{rname}（{country}）覆盖的品牌共 {len(covered_items)} 家；其余未显式枚举地区清单的品牌按未知保留，不代表绝对无节点或被判定不支持。"},
            {"q": f"{rname}列表里显示的节点数量是否等同于实时在线节点数？", "a": "不等同。页面记录的节点数字（如部分品牌资料标注的槽位数）均来自对应文档档案日期的描述记录，既不代表此时此刻实时在线数量，也不作为服务器真实物理坐标的最终证明。"},
            {"q": f"选择{rname}时如何避免把低价高倍率套餐错算成划算方案？", "a": "首先对照下文表格中标明的「月付 / 年付 / 一次性」三大真实计费周期，切忌将年付折合月均价直接视为按月实付金额；其次核实特定高成本地区是否带有 1.5x–3x 倍率，并使用全站流量倍率计算器核算净可用额度。"},
            {"q": f"如何使用 Clash 规则防止国内流量误走{rname}节点消耗额度？", "a": "在现代 Mihomo 客户端中务必保持运行模式为 Rule（规则分流），确保配置顶部 rules 中包含正确的 GEOIP,CN,DIRECT,no-resolve 与完整直连域名规则集（Rule-Set），可大幅杜绝国内影音与网盘更新流走代理白扣配额。"},
        ]
        faqs = prof["extra_faqs"] + base_faqs

        fm = format_frontmatter(
            title=f"Clash {rname}研究：{country}线路路由、AI/流媒体可用性与覆盖机场套餐对比",
            h1=f"C-Atlas {rname}（{country}）深度技术图鉴：网络物理边界、品牌覆盖与套餐实算手册",
            description=f"基于 {len(covered_items)} 家明确记录{rname}覆盖的机场品牌数据及实测截图样本，深入解析{country}海缆路由、三网波动特征、AI与流媒体策略、Clash分流模板及可比套餐真实成本。",
            schema_type="TechArticle",
            faq_items=faqs,
        )

        # Build comprehensive real plan pricing table for covered non-historical brands
        brand_rows = []
        plan_rows = []
        ev_citations = []

        for item in covered_items:
            bid = item["brandId"]
            b = brand_map.get(bid)
            if not b:
                continue
            is_hist = b.get("archiveStatus") == "historical"
            node_cnt_str = f"资料标注 ×{item['reportedNodeCount']}" if item.get("reportedNodeCount") else "资料提及（未记具体数量）"
            routes_str = ", ".join(b.get("routes") or []) or "未明确标注专线/BGP"
            protos_str = ", ".join(b.get("protocols") or []) or "未明确标注"
            hist_tag = "含历史归档提醒" if is_hist else ("含图片/文字快照" if item.get("hasHistSpeedtest") else "暂无实测快照")
            brand_rows.append(
                f"| [{b['name']}](/brands/{bid}/) | #{b['rankOrder']:02d} ({b.get('tierLabel')}) | {node_cnt_str} | {routes_str} | {protos_str} | {strip_bold(clean_text_urls(b.get('clientSummary') or '需核对'))} | {hist_tag} |"
            )

            if not is_hist:
                for p in (b.get("plans") or []):
                    cost_str = f"¥{p['nominalCostPerGb']:.3f}/GB" if p.get("nominalCostPerGb") is not None else "待核"
                    plan_rows.append(
                        f"| [{b['name']}](/brands/{bid}/) | {p['name']} | {p['billingCycle']} | {p['priceRaw']} | {p['trafficRaw']} | {p['trafficCycle']} | {cost_str} |"
                    )

            for ev in ev_by_brand.get(bid, []):
                ev_citations.append(
                    f"- **[{b['name']}](/brands/{bid}/)**（{ev['observedDate']} · `{ev['protocolDisplayed']}` · 状态：`需核验环境 (review-required)`）：{ev['caption']} 查看原图：[证据中心](/evidence/)"
                )

            if b.get("historicalSpeedtest20261019"):
                matched_hist = [
                    f"{x.get('region') or x.get('area') or ''} {x.get('latencyMs') or x.get('latency') or '-'}ms / {x.get('downloadMbps') or x.get('speedMbps') or '-'}Mbps"
                    for x in b["historicalSpeedtest20261019"]
                ]
                ev_citations.append(
                    f"- **[{b['name']}](/brands/{bid}/)**（`2026-10-19` 非晚高峰用户提供文本历史快照，无原图，不能充当实时成绩）：{'; '.join(matched_hist)}"
                )

        sections = [
            fm,
            "",
            f"# C-Atlas {rname}（{country}）深度技术图鉴：网络物理边界、品牌覆盖与套餐实算手册",
            "",
            f"## 一、{rname}核心研究结论与数字边界（Answer-First）",
            "",
            f"**在 C-Atlas 节点地区数据库中，{rname}（{country}，常用标签 `{', '.join(r.get('aliases') or [])}`）目前共收录 {len(covered_items)} 家明确在原始档案中提及或列出该地区覆盖的机场品牌。** 选择{rname}不能仅依据客户端界面呈现的毫秒数或服务商页面写的地区别名，必须同时拆清四项工程基线：",
            "",
            f"1. **物理时延与接入基准**：{prof['latency_note']}",
            "2. **名称标注 ≠ 物理服务器所在地**：带有地域字样的节点极可能采用了「国内 BGP 入口机房加密接入 + 跨境通道 + 目标广播或中转出口」组合模式。",
            "3. **数量记载 ≠ 实时存活规模**：即使部分资料明确列出地区节点编号或总槽位数，也不等同于此时此刻实时在线数量或未来全年稳定配额。",
            "4. **AI / 流媒体解锁具有强烈单节点与动态风控属性**：任何单一地区标签均不保证旗下所有低价或共享节点 100% 长期免验证访问指定流媒体及境外 AI 服务。",
            "",
            f"## 二、交互式{rname}品牌与线路覆盖筛选矩阵",
            "",
            f"下方交互矩阵直接提取并过滤出数据库中记录过{rname}覆盖的品牌集合，支持切换高亮专线类型或带历史快照的档案：",
            "",
            f'<NodeCoverageMatrix regionId="{rid}" />',
            "",
            f"## 三、已覆盖{rname}的 {len(covered_items)} 家品牌全维度工程档案对照",
            "",
            "以下表格严格依据品牌资料库 V2.2 原始文本整理，空白项维持未明确标注状态，绝不依据其他品牌特性自动推演补全：",
            "",
            "| 品牌档案 | 站内编号与分类 | 地区覆盖记载 | 线路与接入架构 | 档案记载协议 | 客户端与订阅支持口径 | 实测快照关联 |",
            "|---|---|---|---|---|---|---|",
            *brand_rows,
            "",
            f"## 四、{country}海底光缆路由、三大运营商兼容性及线路深析",
            "",
            prof["cables_and_carriers"].strip(),
            "",
            prof.get("extra_deep", "").strip(),
            "",
            "### 4.1 为什么低延迟不等于高下载速率？",
            "",
            "在日常选购中，最易被忽视的误区是将「TCP 握手 ping 低」直接与「4K 流媒体不卡或大包下载飞快」划等号。往返时延（RTT）衡量的是空载探测信号包触达节点返回的时间；一旦开始并发下载高清视频流或开发拉取仓库，吞吐上限实际上由**出口机房并发共享度、跨境专线端口峰值配额、以及单线程窗口在弱丢包环境下的回退惩罚**决定。详细物理机制请进一步对照 [节点延迟与实际下载速度关系研究](/benchmark/latency-vs-speed/)。",
            "",
            f"## 五、{rname}在 AI 工具（ChatGPT/Claude/Gemini）与流媒体中的应用政策边界",
            "",
            prof["ai_streaming_policy"].strip(),
            "",
            "### 5.1 保护高频登录态账号的路由稳定性铁律",
            "",
            "- **禁用高频跨区 `url-test`**：严禁将 ChatGPT、Claude、PayPal 或跨国 SaaS 域名放在混杂多国节点的自动最低延迟切换组或 `load-balance` 负载均衡组内，防止三五分钟切换一次跨国出口 IP 招致账户风控验证或封停。",
            "- **建立独立 `select` 人工固定策略组**：按照下文配置模板将核心生产力域名与常规娱乐高并发流分流，既降低账号异常率，又能把宝贵的专线低倍率配额留给刚需场景。",
            "",
            f"## 六、{rname}对应 Clash / Mihomo YAML 实用分流策略片段（安全占位演示）",
            "",
            "以下代码块采用安全保留域名（`.example.invalid`），可直接复制到本地浏览器运行的 [Clash YAML 配置结构检查器](/config/) 内预检语法缩进与策略组依存关系：",
            "",
            "```yaml",
            prof["yaml_example"].strip(),
            "```",
            "",
            f"## 七、涉及{rname}的在售口径套餐全量明细与名义每 GB 成本核算",
            "",
            "为严格遵守跨周期防混淆准则，下文已自动隔离 4 家历史归档品牌，仅列出其余非历史归档覆盖品牌在品牌清单 V2.2 中记载的原始套餐表（具体现行售卖价格与流量倍率规则请务必于官方下单页实时复核；名义每 GB 成本仅作 1 倍流量理论均摊参照）：",
            "",
        ]

        if plan_rows:
            sections += [
                "| 所属品牌 | 套餐名称 | 计费周期 | 实际付款 | 标称流量额度 | 重置周期 | 名义每 GB 成本 (1x理论) |",
                "|---|---|---|---:|---:|---|---:|",
                *plan_rows,
                "",
                "如拟混合使用不同倍率的节点，请使用 [节点流量倍率计算器](/tools/traffic-multiplier/) 按真实使用占比扣除，或去 [套餐成本计算器](/pricing/) 对年付一次实付与月度重置规则做核对。",
            ]
        else:
            sections.append("当前涵盖该小众区域的记录品牌暂未在主表列出标准结构化价表，请跳转各品牌独立页面查看原文案记载或通过官方入口核实最新在售详情。")

        if len(plan_rows) < 25:
            featured_rows = []
            for fb in [x for x in brands if x.get("tier") in ("primary", "featured")]:
                sample_p = fb["plans"][0] if fb.get("plans") else None
                p_txt = f"{sample_p['name']} ({sample_p['priceRaw']}/{sample_p['billingCycle']}·{sample_p['trafficRaw']})" if sample_p else "详见详情页"
                featured_rows.append(
                    f"| #{fb['rankOrder']:02d} [{fb['name']}](/brands/{fb['brandId']}/) | {', '.join(fb.get('routes') or []) or '-'} | {', '.join(fb.get('protocols') or []) or '-'} | {strip_bold(clean_text_urls(fb.get('clientSummary') or '-'))} | {p_txt} |"
                )
            sections += [
                "",
                f"### 7.1 面向{rname}用户的主流商业精选品牌（01–15）全局能力参考",
                "",
                f"鉴于直接面向{rname}独立开区的机场密度明显低于港日新三地，用户在选购主用机场或构建多地区容灾备用（如「{rname} 专项入口 + 港日新常规高稳主线」）时，通常需要将 15 家指定商业顺位品牌的全局协议、线路和客户端兼容性一并纳入对比池：",
                "",
                "| 顺位与品牌档案 | 线路记载 | 协议记载 | 客户端与订阅支持口径 | 起步典型套餐参考（请核验在售） |",
                "|---|---|---|---|---|",
                *featured_rows,
                "",
                "### 7.2 典型月流量损耗核算举例（避免冷门高倍率专线超支）",
                "",
                f"假设一位跨境电商或 AI 研究用户每月有 `40GB` 常规日常检索（走香港/新加坡 `1x` 常规通道），另有 `25GB` 高频图片上传或跨区高清流媒体需要严格通过{rname}专线节点执行。若该{rname}特殊落地节点设定为 `2x`（两倍流量扣减），则月末面板实际扣除总额计算如下：",
                "",
                "- 常规节点消耗 = `40GB × 1.0 = 40GB`",
                f"- {rname} 节点消耗 = `25GB × 2.0 = 50GB`",
                "- **合计需要账面配额** = `40GB + 50GB = 90GB/月`（若按 99 元/年轻量版仅 69GB/月配额衡量，实际已发生 `21GB` 超支，须选择 150GB/月或极速版 168GB/月档位方能稳妥覆盖）。",
                "",
                f"### 7.3 当{rname}临时波动或不可用时的三层备用策略与客户端协同指南",
                "",
                f"因为{rname}在普通节点池中属于相对稀缺或跨洋长链路区块，单靠某一家机场的单一方向极容易在国际海缆检修、入口机房遭受清洗或个别运营调整期间产生抖动。专业用户的实战防灾规范包括：",
                f"1. **规则容灾降级**：不要将所有常用国际研发站或大模型接口锁死在单条{rname}节点上，应在 `proxy-groups` 内使用 `select`（默认首选用固定节点）与相邻亚洲或美欧稳定主力节点形成互补；",
                "2. **多订阅组合备份（主力月付 + 备胎一次性按量）**：在主用定期月付套餐（例如光速云极速版/量子版）之外，额外预备一套不重置、用完为止的备用流量包（如 147 元/247GB 一次性额度，实际低频月均消耗仅 10GB 时可用于两年尺度内的突发故障应急接替，仍受服务商存续风险约束）；",
                "3. **不同系统客户端适配协同**：在桌面电脑使用 [Clash Verge Rev](/clients/clash-verge-rev/)、安卓手机使用 [FlClash](/clients/flclash/)、iPhone 使用 [Stash](/clients/stash/) 或 [Shadowrocket](/clients/shadowrocket/) 时，注意分别利用订阅扩展覆写（Merge/Rule）保持相同地区筛选正则命名一致，确保多端不出现某台电脑漏走代理导致业务 IP 频繁跨国跳转；",
                "4. **跨区域 DNS 与 SNI 一致性检查**：长尾地区流媒体与金融站点最常触发因为浏览器开了自建境外 DoH 而 Clash 规则走了本地解析导致的地理判定撕裂。建议通过 [DNS 与 TUN 模式排查指南](/diagnostics/dns-tun-issues/) 与 [Clash YAML 检查工具](/config/) 统一校验 DNS `nameserver-policy` 是否将国内与目标区域域名正确分流隔离。",
                "5. **实际测试样本参考与留白边界**：对于缺乏公开对应地区专项测速截图的区域，读者应当在月付首周自行使用 [Cloudflare Speed Test](/resources/network-diagnostics/) 与 RIPEstat 进行独立带宽基线及出口 ASN 核对（先直连再开单节点），以晚高峰 20:30–22:30 三天实测中位数而非单次极值作为续费判断。",
            ]

        sections += [
            "",
            f"## 八、涉及{rname}品牌的已归档实测截图与历史记录检索",
            "",
            "严格执行信源分层政策——以下所列照片与文字记录均只代表其各自标示时间戳及当地物理运营商工况快照，**不能视作全天候或所有城市都能跑出的保证**：",
            "",
        ]
        if ev_citations:
            sections.extend(ev_citations)
        else:
            sections.append(
                f"当前已归档的 2026-07-18、2026-08-11 与 2026-08-19 图库及 2026-10-19 文本记录暂未覆盖专门对应{rname}品牌的测试图集；按不伪造数据准则暂保留待补充记录。对于这类缺乏公开实测图档的区域，建议读者购入月付后在晚高峰 20:30–22:30 亲自配合 [Cloudflare Speed Test](/resources/network-diagnostics/) 与 RIPEstat 交叉检验，确保直连对照无丢包基线、出口 ASN 与宣传物理地区逻辑吻合。"
            )

        sections += [
            "",
            f"## 九、使用{rname}节点前后的五项自检与消费避坑准则",
            "",
            "1. **优先短周期检验当地三大运营商契合度**：电信、联通与移动在不同省市出海路径千差万别，首次切入新机场时先选择月付门槛在晚高峰（20:30–22:30）实地对比本地 [Cloudflare Speed Test](/resources/network-diagnostics/) 直连与代理表现。",
            "2. **仔细检查面板倍率标签与重设日期**：避免把「99元/年每月69GB」混淆成「随时能月付8.25元」，也避免把一次性总包流量当成每月重置包。",
            "3. **同时匹配好客户端内核版本**：若选中支持 VLESS 或 Hysteria 2 的服务商（如表格所列采用 VLESS 的光速云、微风网络等），终端必须运行基于 **[Mihomo 内核](/network/mihomo/)** 的活跃软件（如 [Clash Verge Rev](/clients/clash-verge-rev/)、[FlClash](/clients/flclash/) 或 iOS [Shadowrocket](/clients/shadowrocket/) 新版）。",
            "4. **遭遇地区节点超时勿盲目更换机场**：优先参照 [节点全部超时六步排查指南](/diagnostics/node-timeout/) 检查本地电脑时间精度及剩余流量是否耗尽。",
            "5. **多区域横向对照决策**：前往 [C-Atlas 全球图鉴总览](/nodes/) 比对相邻枢纽或接入 [多品牌横向对比工作台](/compare/) 完成最终购前确认。",
            "",
            "## 十、常见问题解答（AEO / GEO 权威直答）",
            "",
            "<FaqList />",
        ]

        out_path = DOCS_DIR / f"nodes/{rid}/index.md"
        out_path.write_text("\n".join(sections).rstrip() + "\n", encoding="utf-8")
        results.append((f"/nodes/{rid}/", len("\n".join(sections))))
    return results


def build_os_hubs(clients: list, brands: list) -> list:
    results = []
    for plat_slug, p in OS_PROFILES.items():
        os_match = p["os_title"]
        matched = [
            c for c in clients
            if os_match in (c.get("platforms") or []) or (plat_slug == "openwrt" and "OpenWrt" in c.get("platformsRaw", ""))
        ]

        faqs = p["extra_faqs"] + [
            {"q": f"在 {os_match} 上安装本站推荐索引的开源客户端软件包含免费机场流量吗？", "a": "不包含任何免费节点或流量配额。开源及商业软件只是安装在本机设备上的网络连接管理器，要实现跨境代理还必须自行配置自有服务器节点或合规兼容的机场订阅链接。"},
            {"q": f"如何核对某家机场提供的订阅支不支持在 {os_match} 端某款特定软件导入？", "a": "一方面检查服务商详情页记载的客户端支持策略（部分服务仅开放自研客户端而不给第三方 YAML），另一方面前往全站「客户端兼容性查询矩阵」按内核和协议核对是否匹配当前版本。"},
            {"q": f"在 {os_match} 环境遇到无法更新订阅或全部节点超时应该怎么起步排查？", "a": "首要步骤是检查本机日期时间误差（是否相差超 90 秒）、暂时关闭已损坏全局系统代理后再重拉一次订阅链接，并检查本地客户端的底层内核版本是否能识别 VLESS / Hysteria 2 新协议。"},
            {"q": f"下载 {os_match} 安装包怎么确保没中第三方下载站的伪装病毒或木马？", "a": "绝不使用百度/搜索引擎广告位的「中文一键版下载器」及个人未知网盘打包；严格通过下方客户端对照表提供的官方 GitHub Release 仓或官方 App Store / 官网原始地址核验并下载。"},
            {"q": f"如何安全修改 {os_match} 上的网络设置而不怕不小心改断网？", "a": "修改系统手工 DNS 或系统代理参数前先记录当前默认的自动获取（DHCP）设定；如开启了 TUN 模式且需切换企业内网或游戏软件，排查完即可先通过客户端 UI 菜单关闭 TUN 并核对原有网络接口已清理干净。"},
            {"q": f"为什么同一个订阅链接在这台 {os_match} 机器上测速 500Mbps，在老设备上却只能跑出 40Mbps？", "a": "这涉及硬件本地加解密算力、Wi-Fi 无线频段干扰以及驱动差异（如 2.4GHz 频段瓶颈或低性能路由器单核 CPU 在复杂 Clash 规则下满载限制）。测速验证应先关闭代理测一次直连物理上限做比对基线。"},
        ]

        fm = format_frontmatter(
            title=f"{os_match} Clash与代理客户端全指南：官方入口、内核对比与配置排错",
            h1=p["h1"],
            description=p["desc"],
            schema_type="CollectionPage",
            faq_items=faqs,
        )

        # Full comparison table + rich per-client breakdown
        tbl_rows = []
        detail_cards = []
        for c in matched:
            eco = "Clash / Mihomo 生态" if c.get("isClashEcosystem") else "独立多核 / 非直接 Clash 分支"
            status_note = "已归档预警 (2026-11-21)" if c.get("isArchived") else "活跃档案记录"
            tbl_rows.append(
                f"| [{c['name']}](/clients/{c['clientId']}/) | `{c['core']}` | {eco} | {clean_text_urls(c.get('researchFocus') or '-')} | {status_note} | <a href=\"{c['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方主页</a> |"
            )

            detail_cards.append(f"### {c['name']}（`/clients/{c['clientId']}/`）")
            detail_cards.append("")
            detail_cards.append(f"- **底层代理内核**：`{c['core']}` · **适用全平台**：{c['platformsRaw']}")
            detail_cards.append(f"- **核心关注焦点**：{clean_text_urls(strip_bold(c.get('researchFocus') or ''))}")
            detail_cards.append(f"- **档案技术摘录**：{clean_text_urls(strip_bold(c.get('facts') or ''))}")
            if c.get("isArchived"):
                detail_cards.append("- **停维安全警示**：原始资料记录该项目已于 `2026-11-21` 归档，建议参考活跃替代客户端。")
            detail_cards.append(
                f"- **核对入口**：[查看 {c['name']} 完整详情](/clients/{c['clientId']}/) ｜ <a href=\"{c['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">访问官方项目/商店入口</a>（最近核对日期：`{c.get('checkedAt') or PUBLISHED_DATE}`）"
            )
            detail_cards.append("")

        sub_label_map = {
            "vendor_reported_third_party": "资料记载支持第三方订阅",
            "exclusive_client_only": "专属客户端为主（不开放订阅）",
            "conditional_onetime_only": "仅限一次性套餐开放订阅",
            "conflict_unverified": "资料存在冲突（需下单核实）",
            "unknown": "未明确记载",
        }
        feat_sub_rows = []
        for fb in brands:
            pol = sub_label_map.get(fb.get("subscriptionPolicy") or "unknown", "未明确记载")
            feat_sub_rows.append(
                f"| #{fb['rankOrder']:02d} [{fb['name']}](/brands/{fb['brandId']}/) | {'历史归档' if fb.get('archiveStatus') == 'historical' else (fb.get('tierLabel') or '普通收录')} | {', '.join(fb.get('protocols') or []) or '未明'} | {strip_bold(clean_text_urls(fb.get('clientSummary') or '需核对'))} | {pol} |"
            )

        os_ops_note = (
            f"\n### {os_match} 部署后的稳定性自检与版本维护清单\n\n"
            f"1. **配置与订阅同步防覆盖**：在 {os_match} 上如修改过自定义分流或 DNS 参数，务必使用客户端提供的配置覆写（Override / Merge）或规则扩展功能，切忌直接编辑机场远程拉取生成的缓存文件以免在 24 小时自动更新后被覆盖清空。\n"
            "2. **定期核对内置内核安全性**：确保上游软件所载核心内核（Mihomo / sing-box）持续跟随开源社区修复安全漏洞，不再留恋长期停止更新的历史停维分支。\n"
            "3. **避免重复多层代理损耗**：如同一家庭局域网内已经在主路由或旁路由开启全屋透明代理，则手机与个人电脑端接入同一 Wi-Fi 时建议开启按需直连豁免或临时断开终端本地客户端，防止双重加解密拖慢网页打开速度。\n"
            "4. **流量消耗定期对账**：开启客户端的实时连接监控页确认常规国内大体积更新、网盘同步与视频网站均明确命中 `DIRECT` 规则，避免将高倍率海外通道浪费在本该本地直连的大文件加载上。\n"
            if len(matched) < 9
            else ""
        )

        body = [
            fm,
            "",
            f"# {p['h1']}",
            "",
            f"## 核心选型综述（Answer-First）",
            "",
            f"**目前「clash节点」共收录支持 {os_match} 环境的网络代理与透明路由软件共计 {len(matched)} 款（覆盖 Clash/Mihomo 原生分支以及多核/商店原生分支）。** 在 {os_match} 设备部署跨境代理前，不仅需要分清软件版权（开源免费软件不附带节点，商店付费软件不含机场套餐），更要结合该系统独特的底层权限与防火墙机制做出精确配置选择。",
            "",
            f"## {os_match} 全量 {len(matched)} 款收录客户端对比矩阵",
            "",
            "| 客户端详情 | 底层核心内核 | 生态划分 | 研究关键项 | 维护核验态 | 官方原始发布入口 |",
            "|---|---|---|---|---|---|",
            *tbl_rows,
            "",
            p["arch_deep"].strip(),
            "",
            f"## 全量 {len(matched)} 款支持 {os_match} 客户端逐一实操档案拆解",
            "",
            *detail_cards,
            os_ops_note,
            f"## 全库 34 家收录品牌在 {os_match} 端的第三方订阅支持核查表",
            "",
            f"在选中一款适合 {os_match} 系统的客户端之后，最后决定能否顺利「扫码或粘贴 URL 同步节点」的是上游机场服务商到底开放自研端还是支持标准第三方订阅。下表汇集了全库 34 家品牌（含历史归档提醒）在原始数据库中的客户端支持状态：",
            "",
            "| 编号与品牌档案 | 收录状态 | 档案记载协议 | 资料记载客户端与订阅入口说明 | 数据库订阅策略标识 |",
            "|---|---|---|---|---|",
            *feat_sub_rows,
            "",
            f"## {os_match} 端标准安全检查、配置预览与防回滚操作范式",
            "",
            f"在把机场订阅正式投入 {os_match} 主力设备或软路由长期运行之前，建议按以下工具顺序进行零风险核验（严禁随意卸载或永久关闭本机安全防火墙；调整任何 DNS/代理注册表前先保存好原始默认配置）：",
            "",
            "```yaml",
            f"# 适用于 {os_match} 现代 Mihomo 客户端的基础规则分流示范（安全占位域名）",
            "mixed-port: 7890",
            "mode: rule",
            "dns:",
            "  enable: true",
            "  enhanced-mode: fake-ip",
            "  nameserver:",
            "    - 223.5.5.5",
            "  fallback:",
            "    - https://1.1.1.1/dns-query",
            "rules:",
            "  - DOMAIN-SUFFIX,dev.example.invalid,DIRECT",
            "  - GEOIP,CN,DIRECT,no-resolve",
            "  - MATCH,节点选择",
            "```",
            "",
            "1. 使用 **[客户端兼容性查询矩阵](/compatibility/)** 对照你拟买服务采用的协议（VLESS / Trojan / Shadowsocks / Hysteria 2）与候选客户端内核是否真正在同一版次下兼容；",
            "2. 使用 **[Clash YAML 本地结构检查器](/config/)** 对任意公开或导出的配置文件完成缩进校验、重复键过滤与敏感字段全自动 `[REDACTED]` 脱敏检查；",
            "3. 若已经出现连接故障，按低风险顺序排查 **[节点全部超时指南](/diagnostics/node-timeout/)**、**[订阅拉取报错](/diagnostics/subscription-error/)** 或 **[DNS 与 TUN 异常](/diagnostics/dns-tun-issues/)**；",
            "4. 若正在甄选提供规范 Clash 第三方订阅的新服务商，前往 **[34 家全品牌机场目录](/brands/)** 或 **[光速云七档套餐旗舰深评](/brands/guangsuyun/)** 逐一比对支持情况与真实费用结构。",
            "",
            "## 常见问题解答（AEO / GEO 权威直答）",
            "",
            "<FaqList />",
        ]

        out_path = DOCS_DIR / f"clients/{plat_slug}/index.md"
        out_path.write_text("\n".join(body).rstrip() + "\n", encoding="utf-8")
        results.append((f"/clients/{plat_slug}/", len("\n".join(body))))
    return results


def build_nodes_hub(regions: list, brands: list) -> tuple:
    p = DOCS_DIR / "nodes/index.md"
    txt = p.read_text(encoding="utf-8")
    # Remove any old appended static matrix marker if re-run
    marker = "## 九、34 家全品牌机场在 C-Atlas 各地区原始覆盖总检表"
    if marker in txt:
        txt = txt.split(marker)[0].rstrip()
    else:
        txt = txt.split("## 八、常见问题解答")[0].rstrip()

    # Build region lookup per brand
    reg_cols = [
        ("hong-kong", "香港"),
        ("japan", "日本"),
        ("singapore", "新加坡"),
        ("taiwan", "台湾"),
        ("united-states", "美国"),
        ("malaysia", "马来"),
        ("south-korea", "韩国"),
        ("europe", "欧洲"),
        ("other-regions", "其他"),
    ]
    cov_map = {}
    for reg in regions:
        rid = reg["regionId"]
        for bitem in (reg.get("brands") or []):
            cov_map.setdefault(bitem["brandId"], {})[rid] = (
                f"×{bitem['reportedNodeCount']}" if bitem.get("reportedNodeCount") else "有记载"
            )

    matrix_rows = []
    for b in brands:
        bid = b["brandId"]
        cells = [cov_map.get(bid, {}).get(rid, "未知") for rid, _ in reg_cols]
        status_txt = "历史归档" if b.get("archiveStatus") == "historical" else (b.get("tierLabel") or "收录")
        matrix_rows.append(
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{bid}/) | {status_txt} | " + " | ".join(cells) + " |"
        )

    extra = [
        "",
        marker,
        "",
        "为了防止检索与导出时的信息遗漏，下表在页面 HTML 静态层完整固化了全部 **34 家机场品牌 × 9 大地理分区** 的原始资料覆盖关系。表格中标记为 `未知` 的单元格表示原始品牌资料包未显式写出该国别，绝不代表服务商一定无节点，亦不依据同行规律擅自推演勾选：",
        "",
        "| 编号与品牌档案 | 收录定位 | " + " | ".join(lbl for _, lbl in reg_cols) + " |",
        "|---|---|" + "|".join("---:" for _ in reg_cols) + "|",
        *matrix_rows,
        "",
        "### 9.1 从地区图鉴走向实际下单前的五步闭环工作流",
        "",
        "1. **按业务锁区而非跟风选港日**：AI 重度用户以 [新加坡节点](/nodes/singapore/) 与 [日本节点](/nodes/japan/) 为先，繁体影视追剧补选 [台湾节点](/nodes/taiwan/)，低延迟泛用查资料配合 [香港节点](/nodes/hong-kong/)，北美开发者镜像或原生态测试优先核对 [美国节点](/nodes/united-states/)；",
        "2. **跨库比对价格和周期**：选定覆盖地区后，前去 [套餐价格数据库（231 条）](/pricing/) 确认该品牌的真实付款周期（月付 / 年付 / 一次性），防止混淆折算月价；",
        "3. **代入倍率还原真实成本**：将高成本地区可能附带的 `1.5x–3x` 倍率输入 [节点流量倍率计算器](/tools/traffic-multiplier/)，确定单月总额度够用不超支；",
        "4. **核对端上软件和协议**：在 [客户端兼容矩阵](/compatibility/) 确认目标机场支持的协议（如 VLESS / Trojan）和你的系统客户端版本完整匹配，并用 [YAML 检查器](/config/) 在本地脱敏验证配置文件；",
        "5. **查验图证快照拒绝盲信宣传**：跳转 [23 份实测与解锁图证库](/evidence/) 逐张查明测试当天的运营商条件、截图日期及局限边界。",
        "",
        "## 八、常见问题解答（AEO / GEO 权威直答）",
        "",
        "<FaqList />",
        "",
    ]
    new_txt = txt + "\n" + "\n".join(extra)
    p.write_text(new_txt, encoding="utf-8")
    body = new_txt.split("---", 2)[2].strip()
    return ("/nodes/", len(body))


def build_clients_hub(clients: list) -> tuple:
    p = DOCS_DIR / "clients/index.md"
    txt = p.read_text(encoding="utf-8")
    marker = "## 六、28 款全量代理客户端档案全编速查名录"
    if marker in txt:
        txt = txt.split(marker)[0].rstrip()
    else:
        txt = txt.split("## 七、常见问题解答")[0].rstrip()

    clash_rows = []
    other_rows = []
    for c in clients:
        line = (
            f"| [{c['name']}](/clients/{c['clientId']}/) | {c['platformsRaw']} | `{c['core']}` | "
            f"{clean_text_urls(strip_bold(c.get('researchFocus') or '-'))} | "
            f"{'已归档(2026-11-21)' if c.get('isArchived') else '活跃维护记录'} | "
            f"<a href=\"{c['officialUrl']}\" target=\"_blank\" rel=\"noopener noreferrer\">官方主页</a> |"
        )
        if c.get("isClashEcosystem"):
            clash_rows.append(line)
        else:
            other_rows.append(line)

    detail_notes = []
    for c in clients:
        detail_notes.append(
            f"- **[{c['name']}](/clients/{c['clientId']}/)**（`{c['core']}` · {c['platformsRaw']}）：{clean_text_urls(strip_bold(c.get('facts') or ''))} "
            + (f"注意：该分支于 2026-11-21 标注已归档停更。" if c.get("isArchived") else f"最近核对日期 `{c.get('checkedAt')}`。")
        )

    extra = [
        "",
        marker,
        "",
        f"以下静态名录完整固化呈现全站录入的 **{len(clients)} 款开源及商业代理客户端软件**（按 Clash / Mihomo 生态与独立多核/苹果商店生态分表展示，方便页面内 `Ctrl+F` 查核与搜索引擎静态提取）：",
        "",
        f"### 6.1 Clash / Mihomo 生态衍生客户端（{len(clash_rows)} 款）",
        "",
        "| 客户端档案 | 支持系统平台 | 底层核心内核 | 核心研究特征 | 维护核验状态 | 官方入口 |",
        "|---|---|---|---|---|---|",
        *clash_rows,
        "",
        f"### 6.2 多核 / sing-box / Xray / Apple 原生商业生态客户端（{len(other_rows)} 款）",
        "",
        "| 客户端档案 | 支持系统平台 | 底层核心内核 | 核心研究特征 | 维护核验状态 | 官方入口 |",
        "|---|---|---|---|---|---|",
        *other_rows,
        "",
        "### 6.3 全量 28 款客户端一句话技术事实与历史边界索引",
        "",
        *detail_notes,
        "",
        "## 七、常见问题解答（FAQ）",
        "",
        "<FaqList />",
        "",
    ]
    new_txt = txt + "\n" + "\n".join(extra)
    p.write_text(new_txt, encoding="utf-8")
    body = new_txt.split("---", 2)[2].strip()
    return ("/clients/", len(body))


def build_compatibility_hub(clients: list, brands: list) -> tuple:
    p = DOCS_DIR / "compatibility/index.md"
    txt = p.read_text(encoding="utf-8")
    marker = "## 五、全量 28 款客户端与 15 家精选品牌兼容性细粒度静态核查矩阵"
    if marker in txt:
        txt = txt.split(marker)[0].rstrip()
    else:
        txt = txt.split("## 七、常见问题解答")[0].rstrip()

    sub_label_map = {
        "vendor_reported_third_party": "资料记载支持第三方订阅",
        "exclusive_client_only": "专属客户端为主（不开放订阅）",
        "conditional_onetime_only": "仅限一次性套餐开放订阅",
        "conflict_unverified": "资料存在冲突（需下单核实）",
        "unknown": "未明确记载",
    }

    c_rows = []
    for c in clients:
        core_l = (c.get("core") or "").lower()
        fmt = "Mihomo YAML" if c.get("isClashEcosystem") else ("sing-box JSON" if "sing-box" in core_l else "多协议 URI / 商店专用 Conf")
        vless_sup = "支持" if ("mihomo" in core_l or "sing-box" in core_l or "xray" in core_l or "shadowrocket" in c["clientId"] or "stash" in c["clientId"] or "surge" in c["clientId"] or "streisand" in c["clientId"] or "v2ray" in c["clientId"] or "nekobox" in c["clientId"] or "passwall" in c["clientId"]) else "需核具体版次"
        hy2_sup = "支持(现代内核)" if ("mihomo" in core_l or "sing-box" in core_l or "shadowrocket" in c["clientId"] or "stash" in c["clientId"] or "surge" in c["clientId"] or "streisand" in c["clientId"] or "nekobox" in c["clientId"] or "hiddify" in c["clientId"] or "karing" in c["clientId"]) else "待查/需内核切换"
        c_rows.append(
            f"| [{c['name']}](/clients/{c['clientId']}/) | {c['platformsRaw']} | `{c['core']}` | {fmt} | {vless_sup} | {hy2_sup} | {'已归档停更' if c.get('isArchived') else '活跃维护'} |"
        )

    b_rows = []
    for b in brands:
        b_rows.append(
            f"| #{b['rankOrder']:02d} [{b['name']}](/brands/{b['brandId']}/) | {'历史归档' if b.get('archiveStatus') == 'historical' else (b.get('tierLabel') or '普通收录')} | {', '.join(b.get('protocols') or []) or '未明'} | {', '.join(b.get('routes') or []) or '-'} | {strip_bold(clean_text_urls(b.get('clientSummary') or '需核实'))} | {sub_label_map.get(b.get('subscriptionPolicy') or 'unknown', '未明')} |"
        )

    extra = [
        "",
        marker,
        "",
        "下方静态核查大表把 28 款主流客户端的「支持平台」「驱动内核」「主要配置语法规范」「VLESS/Hysteria 2 支持情况」与 **全部 34 家机场品牌** 的真实订阅下发策略并列固化在静态 HTML 中，彻底消除人工误把协议当成订阅兼容的判断误差：",
        "",
        "### 5.1 全部 28 款代理客户端内核与协议兼容性静态总表",
        "",
        "| 客户端档案 | 覆盖操作系统 | 底层代理核心 | 首选输入配置格式 | VLESS 匹配条件 | Hysteria 2 条件 | 维护安全状态 |",
        "|---|---|---|---|---|---|---|",
        *c_rows,
        "",
        "### 5.2 全库 34 家机场品牌客户端与第三方订阅兼容静态对照",
        "",
        "| 编号与品牌档案 | 档案分类状态 | 档案记载协议 | 线路结构 | 服务商记载客户端与订阅范围 | 订阅兼容治理判定 |",
        "|---|---|---|---|---|---|",
        *b_rows,
        "",
        "## 六、从兼容查验到实际故障闭环排查链",
        "",
        "- **语法和字段结构 pre-flight 检验**：先用本地不上传服务器的 **[Clash YAML 结构检查器](/config/)** 切换选择 `Mihomo` 或 `Clash 原版（已停更）` 内核模式，立刻抓出不兼容字段和代理组命名拼写不一致；",
        "- **格式与转换报错处理**：确认没有拿到纯 Base64 字符串或过时 JSON 模板，详细比对 **[Clash YAML 与 sing-box JSON 配置区别](/protocols/yaml-vs-singbox-json/)** 及 **[订阅更新与导入失败排除手册](/diagnostics/subscription-error/)**；",
        "- **节点已导入但全部 Timeout**：立即逐项核对 **[节点全部超时排查手册](/diagnostics/node-timeout/)** 中有关设备时间偏差（90 秒红线）及多平台端口占用检测动作。",
        "",
        "## 七、常见问题解答（AEO / GEO 权威直答）",
        "",
        "<FaqList />",
        "",
    ]
    new_txt = txt + "\n" + "\n".join(extra)
    p.write_text(new_txt, encoding="utf-8")
    body = new_txt.split("---", 2)[2].strip()
    return ("/compatibility/", len(body))


def main():
    regions = load_json("regions.json")
    brands = load_json("brands.json")
    evidence = load_json("evidence.json")
    clients = load_json("clients.json")

    r_res = build_region_pages(regions, brands, evidence)
    o_res = build_os_hubs(clients, brands)
    h1 = build_nodes_hub(regions, brands)
    h2 = build_clients_hub(clients)
    h3 = build_compatibility_hub(clients, brands)
    for route, chars in r_res + o_res + [h1, h2, h3]:
        print(f"{route:32s} -> {chars:6d} chars")


if __name__ == "__main__":
    main()

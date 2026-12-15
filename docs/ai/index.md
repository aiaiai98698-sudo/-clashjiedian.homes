---
title: AI工具大全(45款)与网络使用条件研究：ChatGPT、Claude、Gemini接入限制｜clash节点
h1: AI 工具知识库（45 款全收录）与网络访问条件边界研究
description: 完整导入 45 份 AI 工具档案，分类梳理对话助手、编程开发、图像视频、语音音乐与本地自动化八大工作流，系统剖析 ChatGPT、Claude、Gemini 等平台对账号、地区、支付及节点 IP 的独立约束条件。
schemaType: CollectionPage
datePublished: 2026-12-15
dateModified: 2026-12-15
faq:
  - q: 买了一个号称支持解锁 ChatGPT 与 Claude 的机场，为什么登录时依然报错地区不支持或账号被封？
    a: 使用海外 AI 平台同时取决于四个互相独立条件：账号注册归属地与手机验证要求、支付方式绑定卡段风控、目标平台年龄与服务区域限制（Account Eligibility），以及访问瞬间的出口 IP 干净程度（共享高并发数据中心 IP 极易触发安全验证）。没有任何机场套餐能单方面保证绕过平台风控审核与账户条约。
  - q: 为什么列表里 Sora 被标记了历史停运标注？
    a: 依照 AI 工具档案 V1.0 真实记录与核验时间戳管理规则，对于已宣布产品关停或服务退场的条目（如 Sora 历史记录标注官方说明网页和 App 体验于 2026-04-26 停止），我们如实保留历史档案与退场背景，不再展示已停运的旧注册入口或作出虚假活跃推荐。
  - q: 开通了 ChatGPT Plus、Claude Pro 或 Google AI 高级会员后，为什么在本地 API 或终端编程工具里还要单独充钱？
    a: 消费级网页订阅与开发者 API 计费属于两套完全独立的产品账户体系。ChatGPT 订阅权益不等于 OpenAI API 余额，Claude 网页订阅不等于 Anthropic API Key 或 Claude Code 按量额度，Google Gemini 消费版也不等于 Google AI Studio 生产计费。
  - q: 为什么国内用户访问 DeepSeek、Kimi、千问、豆包和即梦AI 不建议走海外代理节点？
    a: 这类本土官方服务本身面向中国大陆网络直连优化，若错误地让其流量绕行海外代理节点，不仅会白白增加往返延迟和消耗高倍率月流量，还可能因海外出口触发异常登录校验或地区入口跳转。正确做法是在 Clash 分流规则中将其明确设为 DIRECT 直连。
  - q: Devin Desktop 和原来的 Windsurf 是什么关系，NotebookLM 和 Gemini Notebook 又是什么关系？
    a: 按照官方资料与跨库实体记录，Devin Desktop 由原 Windsurf 桌面开发产品更名而来，使用旧教程时需标注版本且不能将其与云端 Devin 代理的额度混同；Gemini Notebook 则对应原 NotebookLM，原名称保留作为别名，实际入口与权限以 Google Workspace 及当前账户文档为准。
  - q: 既然 Ollama 和 LM Studio 标明是本地运行工具，为什么使用过程中依然会遇到网络报错？
    a: 本地推理引擎离线执行的是已下载模型权重的前向推理，但首次拉取模型文件（例如从官方库或 Hugging Face 下载数 GB 至数十 GB 的 GGUF 权重）、安装扩展插件、检查更新以及连接外部知识库 API 时仍高度依赖稳定的大文件下行网络。
  - q: 45 款 AI 工具全集与 AI 短剧专题里的 40 款工具有什么联动关系？
    a: 本站主库收录通用 AI 工具 45 款，AI 短剧与漫剧专题收录 40 款垂直制作工具，两者共用统一的主实体 ID 规范（例如 ChatGPT、Claude、Midjourney、可灵AI、即梦AI、ElevenLabs、Suno 等会在短剧工作流中直接复用），跨库去重后共对应 67 个独立主实体。
  - q: 在 Clash 配置中同时开启系统代理和随机负载均衡组访问海外 AI 为什么风险很高？
    a: 对话类与编程类 AI 平台普遍执行严格的会话连续性校验。若规则组使用 load-balance 或频繁切换节点的 url-test，几分钟内请求可能从日本跳往新加坡再跳往美国，系统会判定账号存在多地共享或凭据泄露风险，进而触发强制登出甚至封号风控。
---

# AI 工具知识库（45 款全收录）与网络访问条件边界研究

## 一、核心使用前提与四维独立边界声明（Answer-First）

**本中心汇总整理了 45 份 AI 工具档案，横跨「对话助手、办公翻译、编程开发、搜索研究、图像设计、视频制作、语音音乐、本地与自动化」八大分类，并与本站的 [AI 短剧与漫剧制作专题](/ai/short-drama/) 执行主实体 ID 去重联动。**

在配置任何网络线路、订阅账号或客户端规则之前，必须先确立一个不可动摇的技术事实：**代理节点与分流规则仅能改善本地设备到达目标 AI 服务接口的链路连通性、延迟稳定性与出口区域表征，绝对不能替代目标平台本身的账号合规资格、付费订阅权益或国家区域准入政策。** 任何海外 AI 工具的真实可用性，同时受制于以下四个相互独立的条件：

1. **账号资格与注册验证（Account Eligibility）**：是否符合平台当前开放的国家或地区服务清单、年龄限制、手机号一次性验证政策，以及企业/教育组织管理员策略。
2. **支付工具与账单风控（Billing & Payment Risk）**：绑定的信用卡发卡行地区、虚拟卡段声誉、账单地址一致性以及 Apple/Google 应用内购渠道政策。
3. **入口形态与额度隔离（Surface & Quota Isolation）**：网页版订阅（如 ChatGPT Plus、Claude Pro）、桌面 IDE 代理（如 Claude Code、Devin Desktop）以及开发者 API 控制台通常各自独立计费，互不通用。
4. **链路出口质量与会话粘性（Egress IP & Session Stickiness）**：出口 IP 是否位于官方支持区域、是否因数千人共享并发而被 Cloudflare 或上游风控标记为高风险数据中心 IP，以及单次会话期间 IP 是否频繁跨国漂移。

**合规声明**：本站不提供任何绕过平台条款的黑产共享账号、盗版软件安装包或所谓「100% 永不封号解锁保证」。所有研究均基于公开官方入口信息与网络工程原理展开。

---

## 二、全部 45 款 AI 工具交互索引目录

使用下方交互检索面板，可按工具名称、所属八大分类、提供方、历史停运状态或限制说明快速筛选全库 45 份档案，并直接跳转官方参考入口：

<CatalogExplorer kind="ai-tools" />

---

## 三、八大分类全量参考矩阵与官方限制核对（45 款明细）

以下将全库 45 份 AI 工具档案按八大核心工作流分类展开，逐一列明提供方、档案核验状态、官方参考入口与关键限制边界，便于团队在选型、立项或编写 Clash 分流规则时直接核对。

### 3.1 对话助手类（9 款）

对话助手是多数用户的最高频入口，同时也最容易出现「网页订阅、手机端入口与开发者 API 权限混为一谈」的误区。海外产品（ChatGPT、Claude、Gemini、Grok）需严格匹配官方服务地区与稳定出口；国内产品（DeepSeek、Kimi、千问、豆包、腾讯元宝）应保持直连以获得最低延迟与正常本土风控校验。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **ChatGPT** | OpenAI | 有官方资料支持 | <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">chatgpt.com</a> | 通用对话、写作、文件分析与多模态平台；网页订阅权益不等于 API 余额，受地区、年龄及组织策略约束 |
| **Claude** | Anthropic | 有官方资料支持 | <a href="https://claude.ai/" target="_blank" rel="noopener noreferrer">claude.ai</a> | 面向长文本推理、文档理解与知识工作；与 Claude Code 及 API 分别管理，需核查官方支持地区政策 |
| **Gemini** | Google | 有官方资料支持 | <a href="https://gemini.google.com/" target="_blank" rel="noopener noreferrer">gemini.google.com</a> | Google 通用 AI 助手；与底层模型、Google AI Studio 及 Workspace 集成属于不同入口，地区及年龄政策独立 |
| **Grok** | xAI（主体变化待核验） | 研究候选 | <a href="https://grok.com/" target="_blank" rel="noopener noreferrer">grok.com</a> | 通用问答与信息分析助手；需将独立入口与 X 平台内嵌权限分开研究，社交动态信息不可直接作为可靠事实 |
| **DeepSeek** | 深度求索 | 有官方资料支持 | <a href="https://chat.deepseek.com/" target="_blank" rel="noopener noreferrer">chat.deepseek.com</a> | 提供中文对话、深度推理及编程辅助，另有独立开发者 API；网页额度、API 计费与开放权重许可不能混同 |
| **Kimi** | 月之暗面 | 研究候选 | <a href="https://www.kimi.com/" target="_blank" rel="noopener noreferrer">kimi.com</a> | 侧重中文长文档整理、资料综述与复杂任务；文件容量及模型权限按产品页面核对，勿上传未授权涉密资料 |
| **千问（Qwen）** | 阿里巴巴 | 研究候选 | <a href="https://www.qianwen.com/" target="_blank" rel="noopener noreferrer">qianwen.com</a> | 中文通用助手；Qwen 开源权重家族、国际对话入口与云端百炼平台分开管理，开源权重协议不直接等同网页条款 |
| **豆包** | 字节跳动 | 研究候选 | <a href="https://www.doubao.com/" target="_blank" rel="noopener noreferrer">doubao.com</a> | 面向中文对话、日常创作与多模态交互；网页端、手机 App、企业服务及火山引擎 API 的权限口径各自独立 |
| **腾讯元宝** | 腾讯 | 研究候选 | <a href="https://yuanbao.tencent.com/" target="_blank" rel="noopener noreferrer">yuanbao.tencent.com</a> | 中文 AI 助手，适合研究日常问答、文档及腾讯生态关联入口；不能默认假设助手可读取全部腾讯系私有数据 |

### 3.2 办公翻译类（5 款）

办公与跨语言工具通常牵涉企业租户（Tenant）权限、文档上传合规性以及专业术语一致性，在团队引入前应首先审查数据处理协议。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **Microsoft Copilot** | Microsoft | 研究候选 | <a href="https://copilot.microsoft.com/" target="_blank" rel="noopener noreferrer">copilot.microsoft.com</a> | 微软 AI 助手体系；消费版 Copilot、Microsoft 365 Copilot 与 GitHub Copilot 为三款完全不同产品，受工作租户权限约束 |
| **Notion AI** | Notion | 研究候选 | <a href="https://www.notion.com/" target="_blank" rel="noopener noreferrer">notion.com</a> | 嵌入知识工作空间的 AI 能力，用于笔记整理与工作区检索；成员权限、外部连接器与工作区隐私须独立配置 |
| **Gamma** | Gamma | 研究候选 | <a href="https://gamma.app/" target="_blank" rel="noopener noreferrer">gamma.app</a> | 演示文稿与视觉内容快速排版工具；网页版交互效果与导出 PPTX 后的可编辑性存在差异，生成统计内容需人工核验 |
| **DeepL** | DeepL | 研究候选 | <a href="https://www.deepl.com/" target="_blank" rel="noopener noreferrer">deepl.com</a> | 专业机器翻译与多语言术语管理；涉密或合规文档须严格对照免费版与付费版的数据留存条款，译文仍需人工审校 |
| **Grammarly** | Grammarly（主体待核验） | 研究候选 | <a href="https://www.grammarly.com/" target="_blank" rel="noopener noreferrer">grammarly.com</a> | 英文写作润色、语气调节与语法校对；浏览器及桌面客户端插件权限、剪贴板读取范围与收费权益以官方现行条款为准 |

### 3.3 编程开发类（7 款）

AI 编程与 Agent 开发环境对网络的诉求与网页聊天截然不同：终端命令行、Git 子进程与桌面 IDE 往往不主动读取系统代理，且流式代码补全极度依赖长连接稳定性。具体终端调试与分流实战请参阅 [AI 编程与远程办公网络代理条件详解](/ai/coding-network/)。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **OpenAI Codex** | OpenAI | 有官方资料支持 | <a href="https://github.com/openai/codex" target="_blank" rel="noopener noreferrer">github.com/openai/codex</a> | 面向终端与代码仓库的编码代理；需区分 ChatGPT 账号登录额度与 API Key 计费，严禁默认无人值守推送生产代码 |
| **Google Antigravity** | Google | 有官方资料支持 | <a href="https://antigravity.google/" target="_blank" rel="noopener noreferrer">antigravity.google</a> | 面向代理式软件开发的产品体系，涵盖应用、CLI 与 IDE 扩展等形态；模型列表、配额与执行权限随账户版本动态变化 |
| **Claude Code** | Anthropic | 有官方资料支持 | <a href="https://code.claude.com/docs/en/overview" target="_blank" rel="noopener noreferrer">code.claude.com</a> | 深度面向代码仓的终端及编辑器开发代理；CLI 授权、API Key、工具执行审批及计费方式不可与 Claude 网页默认等同 |
| **Cursor** | Cursor / Anysphere（主体待核验） | 有官方资料支持 | <a href="https://cursor.com/" target="_blank" rel="noopener noreferrer">cursor.com</a> | AI 代码编辑器与多文件重构工作台；模型调用额度、慢速队列与第三方模型支持需核对最新套餐，不保证全量包含 |
| **GitHub Copilot** | GitHub | 有官方资料支持 | <a href="https://github.com/features/copilot" target="_blank" rel="noopener noreferrer">github.com/features/copilot</a> | 紧耦合 GitHub 与主流 IDE 的补全及编码代理；受组织机构许可和编辑器版本限制，生成代码必须经过人工审查与测试 |
| **Devin Desktop（原Windsurf）** | Cognition | 有官方资料支持 | <a href="https://devin.ai/desktop" target="_blank" rel="noopener noreferrer">devin.ai/desktop</a> | 由原 Windsurf 桌面开发产品更名演进而来；阅读旧文档需核对版本变更，切勿将桌面端权益与云端 Devin 代理混为一谈 |
| **Google AI Studio** | Google | 有官方资料支持 | <a href="https://aistudio.google.com/" target="_blank" rel="noopener noreferrer">aistudio.google.com</a> | Gemini API 的提示词实验与开发调试控制台；免费试验额度的数据隐私及使用条款与付费生产级 API 存在显著差异 |

### 3.4 搜索研究类（4 款）

研究与学术检索工具的核心风险在于「引用幻觉」与「网页入口仅展示登录墙」，任何带引文的 AI 总结都必须回源核对原始论文或官方文档。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **Perplexity** | Perplexity | 有官方资料支持 | <a href="https://www.perplexity.ai/" target="_blank" rel="noopener noreferrer">perplexity.ai</a> | 以实时联网检索与来源引用为特色的 AI 搜索工具；存在引文张冠李戴或抓取过时页面的风险，引用数量不代表准确率 |
| **Gemini Notebook（原NotebookLM）** | Google | 有官方资料支持 | <a href="https://workspace.google.com/products/gemini-notebook/" target="_blank" rel="noopener noreferrer">workspace.google.com</a> | 基于用户投喂文档源开展研究与音频概览生成（原 NotebookLM 保留为别名）；文件数量上限及功能依 Workspace 与个人账户而异 |
| **Elicit** | Elicit | 研究候选 | <a href="https://elicit.com/" target="_blank" rel="noopener noreferrer">elicit.com</a> | 学术文献发现、研究问题拆解与结构化证据抽取助手；检索库覆盖面有限且可能遗漏关键研究，不能替代人工系统综述 |
| **Consensus** | Consensus | 研究候选 | <a href="https://consensus.app/" target="_blank" rel="noopener noreferrer">consensus.app</a> | 聚焦同行评议文献的 AI 问答与观点聚合工具；各项研究存在样本与方法论异质性，不可将模型汇总百分比当作绝对科学定论 |

### 3.5 图像设计类（6 款）

图像生成是 AI 漫剧、分镜首帧锚定与视觉设计的核心起点。选择时需特别关注「隐私模式（Stealth Mode）、生成图片可编辑性、以及不同模型权重的商用许可」。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **Midjourney** | Midjourney | 有官方资料支持 | <a href="https://www.midjourney.com/" target="_blank" rel="noopener noreferrer">midjourney.com</a> | 高审美生成式图像与概念美术平台；商用归属、默认公开展示范围、隐私开关及最新输出参数须对照当前订阅条款 |
| **ChatGPT Image** | OpenAI | 有官方资料支持 | <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">chatgpt.com</a> | 集成在 ChatGPT 内的图像生成与多轮对话编辑能力；导出位图不等同分层可编辑源文件，须遵守肖像权与版权政策 |
| **Adobe Firefly** | Adobe | 研究候选 | <a href="https://firefly.adobe.com/" target="_blank" rel="noopener noreferrer">firefly.adobe.com</a> | Adobe 生成式创意平台；注意区分 Adobe 自研合规训练模型与平台内嵌的第三方合作模型，二者商用赔付条款并不相同 |
| **Canva AI** | Canva | 研究候选 | <a href="https://www.canva.com/" target="_blank" rel="noopener noreferrer">canva.com</a> | 嵌于在线平面设计工作台的 AI 辅助功能，适合短剧海报与社媒封面；模板、字体、配乐与 AI 生成内容的商用权限需分别核实 |
| **FLUX** | Black Forest Labs | 研究候选 | <a href="https://bfl.ai/" target="_blank" rel="noopener noreferrer">bfl.ai</a> | 热门图像生成模型家族；官方 API、开放权重（如 Schnell / Dev 非商用差异）与第三方托管属于不同授权层级，本地显存要求各异 |
| **Ideogram** | Ideogram | 研究候选 | <a href="https://ideogram.ai/" target="_blank" rel="noopener noreferrer">ideogram.ai</a> | 擅长画面内精确英文排版与平面海报设计的生成工具；生成的 Logo 图形并不自动具备商标独占权，文字拼写仍需逐字校对 |

### 3.6 视频制作类（5 款，含历史退场档案）

视频生成属于高算力消耗与高频素材上传场景。特别提示：本站严格执行档案真实性规则，已正式停止消费级网页及 App 服务的历史产品如实标记为历史档案，绝不留存虚假可用导流。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **Runway** | Runway | 有官方资料支持 | <a href="https://runway.com/" target="_blank" rel="noopener noreferrer">runway.com</a> | 专业 AI 视频生成与镜头编辑平台；生成耗时、平台自研模型与合作模型计费、版权条件随版本变更，禁止使用未授权真人肖像 |
| **Google Flow** | Google | 研究候选 | <a href="https://labs.google/fx/" target="_blank" rel="noopener noreferrer">labs.google/fx</a> | Google 的生成式视频创作工作室；必须与底层 Veo 视频模型、Gemini 对话助手区分开，开放国家与积分权益以当期官方页为准 |
| **可灵AI** | 快手 | 研究候选 | <a href="https://klingai.com/" target="_blank" rel="noopener noreferrer">klingai.com</a> | 主打角色动作控制与图生视频的国产视频创作平台；国内版与国际入口、积分规则、去水印条件及商用授权须分别核对 |
| **即梦AI** | 字节跳动 | 研究候选 | <a href="https://jimeng.jianying.com/" target="_blank" rel="noopener noreferrer">jimeng.jianying.com</a> | 字节跳动旗下图像、视频与短剧工作室平台；与底层 Seedance 模型系列属不同实体，图生视频并非对原图像素的无损动态化 |
| **Sora（历史档案）** | OpenAI | 历史档案（网页/App停止） | <a href="https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation" target="_blank" rel="noopener noreferrer">OpenAI 官方停运说明</a> | OpenAI 历史视频生成产品；根据官方停运公告，其消费级网页和 App 体验已于 2026-04-26 停止服务，严禁继续展示旧注册引导 |

### 3.7 语音音乐类（3 款）

语音合成与 AI 音乐在跨境短剧配音、独立播客及配乐中应用广泛，但同时处于版权与人格权（声音权）合规的高敏地带。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **ElevenLabs** | ElevenLabs | 研究候选 | <a href="https://elevenlabs.io/" target="_blank" rel="noopener noreferrer">elevenlabs.io</a> | 高拟真多语言语音合成与配音工作台；声音克隆必须持有本人明确书面授权，严禁冒充他人或绕过声纹保护，额度按字符与档位计费 |
| **Suno** | Suno | 研究候选 | <a href="https://suno.com/" target="_blank" rel="noopener noreferrer">suno.com</a> | 生成式原创歌曲与主题配乐工具；平台不保证生成作品享有排他性版权，免费档与付费档商用权属有别，禁止仿冒特定歌手或侵权歌词 |
| **Udio** | Udio | 研究候选 | <a href="https://www.udio.com/" target="_blank" rel="noopener noreferrer">udio.com</a> | AI 音乐片段生成与续写创作平台；其当前下载权限、分轨导出与商业发行授权条款变动较快，必须逐项核实最新协议，切勿照搬旧攻略 |

### 3.8 本地与自动化类（6 款）

本地推理软件与自动化编排工具能大幅降低重复调用成本并保护敏感原始文本，但它们并非完全「零网络需求」——模型下载、云端路由与 Webhook 回调仍然考验网络架构规划。

| 工具名称 | 提供方 | 档案状态 | 官方参考入口 | 核心定位与关键使用边界 |
|---|---|---|---|---|
| **Ollama** | Ollama | 有官方资料支持 | <a href="https://ollama.com/" target="_blank" rel="noopener noreferrer">ollama.com</a> | 命令行与本地服务化的开源模型运行工具；本地离线运行不代表所有扩展均断网，拉取大权重需高速下载线路，并须审查单个模型许可 |
| **LM Studio** | LM Studio | 有官方资料支持 | <a href="https://lmstudio.ai/" target="_blank" rel="noopener noreferrer">lmstudio.ai</a> | 面向桌面的图形化本地模型管理与推理工具；支持的硬件加速与模型格式依版本变化，开启本地兼容接口时严禁无鉴权暴露至公网 |
| **Hugging Face** | Hugging Face | 有官方资料支持 | <a href="https://huggingface.co/" target="_blank" rel="noopener noreferrer">huggingface.co</a> | 全球开源模型权重、数据集与 Spaces 演示协作社区；存在大量第三方上传内容，并非全部经过官方安全扫描，加载代码权重要防范恶意脚本 |
| **OpenRouter** | OpenRouter | 研究候选 | <a href="https://openrouter.ai/" target="_blank" rel="noopener noreferrer">openrouter.ai</a> | 多家主流大模型统一 API 聚合路由服务；各下游算力提供商的数据留存政策、路由地区与费率相互独立，严禁在客户端仓库中明文泄露 Key |
| **Dify** | Dify | 研究候选 | <a href="https://dify.ai/" target="_blank" rel="noopener noreferrer">dify.ai</a> | 可视化 LLM 应用、RAG 知识库与工作流编排平台；自托管开源版本与官方云端 SaaS 在协议、数据隐私及模型接口费用上完全不同 |
| **n8n** | n8n | 研究候选 | <a href="https://n8n.io/" target="_blank" rel="noopener noreferrer">n8n.io</a> | 节点式工作流自动化引擎，可串联授权的 AI 接口与办公应用；自托管需核对公平代码许可，自动化脚本不得无人审核直发或硬编码凭据 |

---

## 四、高混淆产品边界与更名历史深度辨析

在整理和核验这 45 份档案时，我们发现大量用户在网上的老旧教程中踩坑，核心原因往往是把**不同产品形态、不同区域版本或已更名/退场的旧实体**混为一谈。下表梳理了五组最高发的概念边界错误：

| 易混淆组合 | 真实档案区分 | 常见踩坑表现与正确做法 |
|---|---|---|
| **Sora（历史档案）与现行视频平台** | Sora 消费级网页与 App 体验已由 OpenAI 官方公告于 2026-04-26 停止 | 切勿轻信任何自称「代充 Sora 网页版无限额度」的渠道；视频生成任务请转向 Runway、可灵AI、即梦AI、Google Flow 等现行受核验工具 |
| **即梦AI 与 Seedance** | 即梦AI 是字节跳动旗下创作平台与短剧工作室入口；Seedance 是视频生成模型系列 | 不要把官方模型页公布的 Seedance 参数默认套用到所有即梦免费账号或第三方 API，具体规格以实际入口页面显示为准 |
| **Google Flow、Veo 与 Gemini** | Flow 为 AI 创作工作室；Veo 为关联视频生成模型；Gemini 为通用多模态助手 | 开通 Google 消费级会员后不代表自动拥有 Flow 的全量地区权限或企业级 API 配额，三者登录域与积分独立管控 |
| **Devin Desktop（原Windsurf）与云端 Devin** | Windsurf 桌面编辑器已更名为 Devin Desktop（Cognition 旗下） | 查找教程时注意区分 Windsurf 时期的旧插件路径，且桌面 IDE 订阅配额不能直接等同云端自主代理 Devin 的算力额度 |
| **Gemini Notebook（原NotebookLM）与开源模型权重** | NotebookLM 已逐步并入 Gemini Notebook 体系并保留原别名；FLUX/Qwen 权重许可与托管网页版隔离 | 下载开源模型权重商用前，必须回 Hugging Face 原仓库核对许可证（Apache 2.0 vs 非商用研究协议），切勿套用网页版条款 |

---

## 五、不同 AI 工作流对代理链路指标的差异化要求

并非所有 AI 工具都需要追求「百兆极速下载」或「最低 ping 值」。下表拆解了五类典型 AI 使用场景对代理节点真实诉求的权重排序，帮助你配合 [Clash 代理组配置指南](/config/proxy-groups/) 与 [流量倍率计算器](/tools/traffic-multiplier/) 合理分配节点资源：

| AI 使用场景 | 出口 IP 固定要求 | 核心网络瓶颈 | Clash 策略组推荐架构 | 流量倍率与成本提示 |
|---|---|---|---|---|
| **海外对话助手（ChatGPT / Claude / Gemini）** | 极高（严禁跨区频跳） | 会话风控、Cloudflare 质询、DNS 分流泄露 | 独立 `select` 人工固定组（日/新/美等支持区，排除香港） | 纯文本消耗极小，切勿为了省流量混入 `load-balance` |
| **AI 编程 CLI 与 IDE（Codex / Claude Code / Cursor）** | 高（避免跑批中途断权） | 终端不走系统代理、长连接 SSE 中断、Git/Docker 大文件拉取 | 开启 TUN 虚拟网卡或终端 `HTTP_PROXY` + 稳定低抖动专线 | 仓库依赖与 Docker 镜像体积大，务必避开高倍率专线或走直连镜像 |
| **图像与视频生成（Midjourney / Runway / Flow / ElevenLabs）** | 中高（防传图中断） | 频繁上传参考三视图、下载高清 PNG/MP4 带来的上行与下行吞吐 | 固定地区高带宽 `select` 组，确保支持高并发大文件分片 | 10 倍抽卡废片及高清素材反复上传极其消耗流量，建议核对 `1x` 节点 |
| **国内生态工具（DeepSeek / Kimi / 千问 / 豆包 / 可灵 / 即梦）** | 仅需本地直连 | 误走海外代理导致高延迟与异地风险校验 | 全部写入 `DIRECT` 直连规则 | 不应消耗任何机场套餐流量 |
| **本地模型与自托管编排（Ollama / LM Studio / Dify / n8n）** | 仅下载期需要稳定长连接 | 从 Hugging Face 拉取数十 GB 权重时的断点续传与连接稳定性 | 下载期使用 `1x` 低倍率高速节点，推理期完全离线或内网回环 | 4-bit/8-bit 大模型动辄 10GB–40GB，下载前先用计算器盘点剩余月配额 |

---

## 六、深入专项研究与实操手册导航

为了避免单篇索引过于冗长、同时让不同角色的用户直达可落地的配置文件与排查步骤，我们把四大核心深水区拆分为独立专题，建议按需延续阅读：

1. **[ChatGPT、Claude 与 Gemini 网络访问条件与风控诱因研究](/ai/chatgpt-claude-gemini/)**：详解为什么必须弃用 `url-test` 自动跳换、如何编写不泄露 DNS 的 Clash YAML `select` 规则组、以及遇到 403 / 人机验证循环时的逐层排错手册。
2. **[AI 编程与远程办公网络代理条件研究](/ai/coding-network/)**：提供 Git、npm、Docker、Python 与 Claude Code / Cursor 的环境变量、SSH 代理隧道与 TUN 模式完整配置示范。
3. **[AI 短剧与 AI 漫剧制作全指南（40 款工具矩阵与成本计算器）](/ai/short-drama/)**：整合 14 步工业化制作 SOP、《最后一班灯》示范分镜工程、返工系数数学公式以及商业版权合规核查清单。
4. **[正规免费网络检测与线路诊断工具全集](/resources/network-diagnostics/)**：手把手演示如何用 Cloudflare Speed Test、RIPEstat 与 MTR 独立核验出口 IP 归属与丢包真相。

---

## 七、常见问题解答

<FaqList />

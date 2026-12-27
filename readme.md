# 行研报告撰写-skill

**v0.3.1**　与用户一起提出研究问题、商定资料来源、核对测算和撰写中文行业研究报告。默认以券商研究所行业研究员的视角工作。只有明确委托时才讨论投行承揽。

[进入 Skill](skills/cn-industry-research/SKILL.md)　[查看稿件类型](skills/cn-industry-research/references/report.md)　[打开资料需求表](skills/cn-industry-research/assets/data-request.xlsx)

## 如何调用

**已经在 Codex 安装时**，直接发送下面这段。研究对象和问题都可以替换。

```text
请用 $cn-industry-research 和我一起写一篇中国光模块行业深度报告。
核心问题是 1.6T 产品放量能否带动厂商毛利额增长。读者是研究组同事。
先读我提供的材料，给出初步判断、最有力的反例和最关键的一张底表。
需要外查时先和我确认来源与范围。这一轮只做研究设计。
```

**使用普通聊天模型时**，先上传[单文件精简版](prompts/行研报告撰写-skill.md)。若不能上传，就把文件全文粘贴在任务前面。只发名称不会自动把本地文件传给另一台设备或另一个模型。

```text
请把我提供的《行研报告撰写-skill》作为本次研究方法。若无法读取，请明确告诉我。
研究对象为【行业或公司】，要回答【核心问题】，资料截止【日期】。
读者为【受众】，交付【报告类型、篇幅或文件格式】。已有材料为【清单】。
先用现有材料工作。若缺关键数据，告诉我最需要哪张表、哪些字段、为什么。
补查前和我确认范围与来源。成稿要有结论、证据、测算和可能改变判断的条件。
```

**没有文件、只能发一条消息时**，用以下短提示词。它概括核心方法，无法加载完整版中的范例、工作簿及脚本。

```text
请按中国券商研究所行业研究员的工作方式，帮我研究【对象】，回答【问题】。
先读已有材料，找出能推翻初步判断的证据。说明最缺哪张表，问我或研究组是否已有。
自行查询前先确认来源、范围和费用。区分已披露事实、公司指引、机构预测和你的测算。
给【读者】写【体裁和长度】，结论先行，关键数字列明出处并复算，写清何时会改判。
遇到重大缺口先与我沟通，不编造数据，不把内部核查任务写进成稿。
```

如果只想直接出稿，可把研究设计要求换成“仅依据所附财报和原预测，直接写一页公司点评，说明收入、毛利和全年预测的变化”。新会话若没有此前资料，应一并提供所需材料。

## 安装完整版

显示名称为 **行研报告撰写-skill**。为兼容既有配置，安装目录和内部标识仍用 `cn-industry-research`。在支持按标识调用的环境中使用 `$cn-industry-research`。

解压后把完整的 `cn-industry-research/` 目录放入 Agent 所用技能目录。使用仓库源码时，只复制 [skills/cn-industry-research/](skills/cn-industry-research/)。确保 `SKILL.md` 位于该文件夹第一层。以 Codex 为例，目标为 `$CODEX_HOME/skills/cn-industry-research/`，未设置时通常为 `~/.codex/skills/cn-industry-research/`。其他能读文件的 Agent 也可以直接读入口并按相对链接取用资料。

从 v0.1.0 升级时，新调用名为 `$cn-industry-research`。如装过 `cn-ib-industry-research`，将旧版备份至技能搜索目录之外，避免两个版本同时响应普通行研。安装包不会自动修改已有安装或项目。

> 用 $cn-industry-research 和我一起做国内商用设备行业研究。市场在讨论换新能否抵消新店减少。我有两份年报和渠道访谈，先判断哪张底表最重要，哪些材料还需要我协调。

> 用 $cn-industry-research，只看附件，给研究例会写一页调价快评。说清这次变化对不同厂商的毛利影响，什么情况会改变你的判断。

> 用 $cn-industry-research 对照三季报和上季预测写一页公司点评。毛利率改善能否抵消收入下滑？如果维持全年盈利预测，四季度需要做到多少？

## 按问题选读成稿

| 用途 | 阅读入口 | 重点 |
|---|---|---|
| 季报和年报点评 | [公司点评](skills/cn-industry-research/references/company-note.md) · [冷机三季报](skills/cn-industry-research/references/quarter-example.md) | 如何从累计数还原单季、拆解毛利率变化并检验全年预测 |
| 公司重大事项点评 | [软件许可与研发预算](skills/cn-industry-research/references/announcement-example.md) | 一次性许可、主业和新增投入怎样影响预测，原定价假设还能否成立 |
| 事件或政策快评 | [研究办法](skills/cn-industry-research/references/event.md) · [平台配送费快评](skills/cn-industry-research/references/event-example.md) | 怎样从条款算出首年增量，识别谁实际承担 |
| 年度策略与行业深度 | [推导方法](skills/cn-industry-research/references/strategy.md) · [工业泵年度展望](skills/cn-industry-research/references/strategy-example.md) | 怎样将新增、更新、出口和单价传到公司盈利，找到改判条件 |
| 公司研究和估值 | [经营分析](skills/cn-industry-research/references/analysis.md) · [盈利与估值](skills/cn-industry-research/references/valuation.md) | 怎样区分经营优势、盈利修订、市场预期与估值 |
| 只想审一篇稿 | [数字复核](skills/cn-industry-research/references/numbers.md) · [交付检查](skills/cn-industry-research/references/review.md) | 怎样定位基期、口径、标题、估值和防御性写法的问题 |

四篇样稿均为虚构教学案例。普通行研不需要借用投行项目线索，也不强制输出证券评级。研究员与 Agent 可以在工作过程中质疑和反驳，最终交给读者的文字要能独立成立。

## 协作

1. 先读已有材料，找可能推翻主张的证据。Agent 主动索取现成、团队整理或已购数据，提出可选分工。不需要用户先填表。
2. 先确定自行取数的来源、对象、时点、指标和权限。可直接回复“终端底表我提供，免费公告按你说的查，工商信息我给导出”。对已有明确授权不重复请示。
3. 在研究过程中讨论分歧，补证或修正判断。成稿只呈现经得起复核的结论、条件与风险。报告不附授权记录、工作批注和补件清单。
4. [投行内部分享](skills/cn-industry-research/references/ib.md)单独保留原有五章写法和[虚构示例](skills/cn-industry-research/references/ib-example.md)。仅在明确有此委托时使用。

## 资料与使用边界

- 该包提供方法和模板，不附带数据库、真实项目资料、联网工具、企查查接口或任何账户权限。能否自行取数取决于用户确认和当前 Agent 的工具。只交附件也可以使用。无需在聊天中提供密码、验证码或会话凭据。
- [首轮沟通单](skills/cn-industry-research/assets/request.md)可以直接改写。[底稿字段](skills/cn-industry-research/assets/working-papers.md)适合轻量项目。Excel 适合跨团队分工，三张表以需求编号衔接。先在项目目录另存副本，按本次课题删减预填。记录“申请查询”不会产生授权。
- [企业核查](skills/cn-industry-research/references/corporate-checks.md)说明如何记录股权沿革、穿透、处罚和司法事项。[终稿编辑准则](skills/cn-industry-research/references/editorial.md)区分研究过程中的疑问和必须保留的实质风险。
- 可选文字检查支持 UTF-8 Markdown、纯文本、DOCX。在仓库根目录运行 `python3 skills/cn-industry-research/scripts/review_copy.py "报告.docx"`。可定位批注、重复段尾和相反的节奏表述。它不自动改稿，不验证事实。无 Python 环境可按[交付复核](skills/cn-industry-research/references/review.md)人工检查。
- [数字复核脚本](skills/cn-industry-research/scripts/check_numbers.py)用标准库比对由 Agent 从稿件整理的 JSON 底稿。支持同口径多处数字、合计、量价、同比、环比、预测修订率、占比、百分点、毛利额、市盈率和市销率。自行录入前须先界定同一口径。它不会自动理解附件或抓取行情。在仓库根目录可用教学数据试跑。

```sh
python3 skills/cn-industry-research/scripts/check_numbers.py skills/cn-industry-research/assets/numbers-example.json
```

## 仓库维护

| 位置 | 用途 | 随安装包提供 |
|---|---|---|
| `skills/cn-industry-research/` | 独立运行的入口、指引、模板、界面元数据与可选检查脚本 | 是 |
| [单文件提示词](prompts/行研报告撰写-skill.md) | 无需安装，供普通聊天模型上传或粘贴 | 单独提供 |
| [agent.md](agent.md) | 开发约定及逐次 Git 提交规则 | 否 |
| `readme.md`、`tests/`、`tools/` | 项目说明、测试和打包工具 | 否 |

在仓库根目录使用 Python 3.9 及以上版本，无需联网或安装第三方依赖。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/package_skill.py
```

打包命令生成 `dist/行研报告撰写-skill-v0.3.1.zip`。只打包发布清单中的文件，检查入口、相对链接、资料模板和压缩包内容。可用 `--out-dir` 指定其他输出目录。已存在的同名不同内容文件不会被覆盖。发布前另做[无背景测试](tests/scenarios.md)，用全新会话验证实际研究与沟通行为。见 [v0.3.0 公司点评试用与修正](tests/v0.3.0.md)、[v0.2.0 试用记录](tests/v0.2.0.md)及[投行专项回归](tests/banking.md)。

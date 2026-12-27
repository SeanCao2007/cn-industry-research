# <img src="docs/research-mark.svg" width="34" height="34" align="center" alt=""> 行研报告撰写-skill

**和 AI 一起写中文研报。** 从一份财报或一张经营表出发，拆解业绩变化、复算关键数字，写行业深度、年度策略、公司点评和政策快评。也可以只审稿。

[安装](#安装)　·　[试写一段](#试写一段)　·　[免安装使用](#免安装使用)　·　[看完整样稿](#按任务选样稿)　·　[常用提示词](#常用提示词)　·　[资料模板](#资料模板与复核)

## 安装

**复制下面的 Prompt，发给你的 AI Agent 即可安装。** 需要 Agent 能访问 GitHub 并安装技能。

```text
请从下面的 GitHub 仓库为我安装「行研报告撰写-skill」。
https://github.com/SeanCao2007/cn-industry-research
只需安装 main 分支下的 skills/cn-industry-research 文件夹及其全部内容。
如果你是 Codex，请使用 $skill-installer。已有同名技能时请勿覆盖。
装好后请读取 SKILL.md 和 references/quarter-example.md 验证，
再告诉我安装位置和调用方法。
```

装好后，在 Codex 的下一条消息中输入 `$cn-industry-research` 即可调用。只用普通聊天模型？[直接使用单文件版](#免安装使用)。

<details>
<summary>手动安装、旧版升级与常见问题</summary>

**手动安装**　[下载仓库 ZIP](https://github.com/SeanCao2007/cn-industry-research/archive/refs/heads/main.zip) 并解压。打开 `skills/`，把其中的 [cn-industry-research](skills/cn-industry-research/) 文件夹完整复制到当前 Agent 的技能目录。只复制 `SKILL.md` 会缺少样稿、模板和脚本。

**Codex 找不到技能**　先确认安装后能看到 `cn-industry-research/SKILL.md`。手动安装时，可放在用户目录 `~/.agents/skills/` 或项目目录 `.agents/skills/`。使用内置安装器时，以它回报的安装位置为准。输入 `$` 搜索 `cn-industry-research`，仍未出现时重启 Codex。参见 [Codex 技能说明](https://developers.openai.com/codex/skills/)。

**已装过旧版**　请先把本地修改备份到技能目录之外。早期版本使用 `cn-ib-industry-research`，升级时将旧目录移出搜索路径，再安装新版，避免重复匹配。

**需要安装 Python 吗？**　读材料、写报告和使用模板都不需要。仅运行本仓库的可选复核脚本或打包工具时需要 Python 3.9 及以上版本。

</details>

## 试写一段

<picture>
  <source media="(max-width: 700px)" srcset="docs/quarter-bridge-mobile.svg" />
  <img src="docs/quarter-bridge.svg" alt="虚构季报案例。二、三季度毛利额都为 3 亿元，设备毛利从 1.80 降至 1.20 亿元，服务毛利从 1.20 升至 1.80 亿元。" width="1200" />
</picture>

不用准备附件。把下面这组虚构数据发给已安装技能的 Codex，试试它能否把毛利率和毛利额讲清楚。

```text
请用 $cn-industry-research 写一段 100 字以内的晨会点评。
只用以下虚构数据，不联网。公司只有设备和服务两项业务。
二季度设备收入 12 亿元，毛利率 15%。服务收入 3 亿元，毛利率 40%。
三季度设备收入 7.5 亿元，毛利率 16%。服务收入 4.5 亿元，毛利率 40%。
毛利率上升，毛利额为何没变？能据此上调全年净利润预测吗？
```

**参考成稿**

> **三季度毛利率环比提高 5 个百分点至 25%，毛利额仍为 3 亿元。** 服务毛利增加 0.60 亿元，恰好抵消设备毛利的降幅。仅凭毛利率回升，尚不足以上调全年净利润预测。

<details>
<summary>展开复算，看看下一步还要问什么</summary>

| 单季指标 | 二季度 | 三季度 |
| --- | ---: | ---: |
| 设备毛利（亿元） | 12 × 15% = 1.80 | 7.5 × 16% = 1.20 |
| 服务毛利（亿元） | 3 × 40% = 1.20 | 4.5 × 40% = 1.80 |
| 合计毛利（亿元） | **3.00** | **3.00** |
| 综合毛利率 | 3 ÷ 15 = 20% | 3 ÷ 12 = 25% |

高毛利服务的收入占比从 20% 升到 37.5%。要判断是否上调全年预测，还要对照原来的分季模型，核实四季度检修订单能验收多少、费用有何变化。[查看完整底稿和成稿](skills/cn-industry-research/references/quarter-example.md)

</details>

## 免安装使用

**普通聊天模型**可以使用[单文件精简版](prompts/行研报告撰写-skill.md)。把它作为附件上传，或将全文粘贴到新对话，再发送下面的任务。发送前请确认当前环境可以处理你提供的材料。

```text
请按我提供的《行研报告撰写-skill》研究【对象】，回答【核心问题】。
资料截止【日期】，读者是【受众】，请交付【体裁和篇幅】。
先读【已有材料】。如缺关键证据，告诉我最需要哪张表、为什么。
外查前先确认来源和范围。成稿写清结论、测算和可能改变判断的条件。
```

<details>
<summary>只能发一条消息，没有办法上传文件？</summary>

```text
请以中文行业研究员的视角，给【读者】写【对象】的【报告类型】。
核心问题是【问题】。只用下面的材料，说明最有力的证据和反例。
区分披露事实、公司指引和自行测算。复算关键数字并标明来源。
证据不够时告诉我缺哪张表，不要编数据。正文先写判断，再写依据和风险。
【在这里粘贴获准使用的材料】
```

精简版和这条短提示词都可独立使用。完整版另含可按需读取的研究方法、样稿、Excel 模板和本地脚本。

</details>

## 按任务选样稿

以下案例均为虚构。每篇都保留了研究员如何追问、如何测算以及最后交给读者的文字。

| 想回答的问题 | 打开样稿 | 对照方法 |
| --- | --- | --- |
| 毛利率回升，全年盈利预测还能兑现吗？ | [冷机三季报](skills/cn-industry-research/references/quarter-example.md) | [季报与年报点评](skills/cn-industry-research/references/company-note.md) |
| 公司单季盈利，一次性许可贡献了多少？ | [软件公司重大事项点评](skills/cn-industry-research/references/announcement-example.md) | [盈利预测与估值](skills/cn-industry-research/references/valuation.md) |
| 收费规则变了，谁承担新增成本？ | [平台配送费快评](skills/cn-industry-research/references/event-example.md) | [政策与事件快评](skills/cn-industry-research/references/event.md) |
| 出口增加，为什么两家公司的盈利出现分化？ | [工业泵年度展望](skills/cn-industry-research/references/strategy-example.md) | [行业深度与年度策略](skills/cn-industry-research/references/strategy.md) |
| 扩产计划会带来多少实际融资需求？ | [检重设备行业分享](skills/cn-industry-research/references/ib-example.md) | [投行专项](skills/cn-industry-research/references/ib.md) |

默认按券商研究所的视角开展研究。只有明确要求投行业务分析时，才讨论融资机会和项目承揽。也可单独查看[体裁选择](skills/cn-industry-research/references/report.md)、[经营分析](skills/cn-industry-research/references/analysis.md)和[企业核查](skills/cn-industry-research/references/corporate-checks.md)。

## 常用提示词

把下面的行业、问题和交付要求换成你的课题即可。其他 Agent 请将 `$cn-industry-research` 换成对应的技能调用方式。

### 行业深度 · 先定研究问题

```text
请用 $cn-industry-research 和我研究商用设备行业。
核心问题是老设备更新能否抵消新开门店减少带来的需求缺口。
先读我提供的年报和访谈摘要，列出最有力的反例，
算出需求持平所需的换新率。数据不足时，先告诉我最缺哪张表。
本轮只交提纲和测算方法，外查前先和我确认。
```

### 公司点评 · 直接交稿

```text
请用 $cn-industry-research，只根据所附半年报、三季报和上季预测，
给研究组写一页晨会点评。还原三季度单季数据，区分主业和一次性损益。
如果维持全年预测，四季度要赚多少？写清决定预测能否兑现的条件。
```

### 审稿 · 找出会改变结论的错误

```text
请用 $cn-industry-research 复核所附报告和底表，先不要重写全文。
重点检查累计数和单季数、同比和环比、百分比和百分点有没有混用。
按对结论的影响排序，给出原文位置、复算过程和可直接替换的句子。
```

## 资料模板与复核

**从已有材料开始。** 可以只交附件，也可以和 Agent 商定允许查询的来源、期间、指标及费用。研究中的分歧和补件请求留在对话里，交给读者的成稿保留证据、关键假设和风险。

| 需要做什么 | 直接取用 |
| --- | --- |
| 明确研究问题，决定先补哪张表 | [首轮沟通单](skills/cn-industry-research/assets/request.md) · [资料协商](skills/cn-industry-research/references/intake.md) |
| 分配取数任务，追踪来源和数据口径 | [下载 Excel 资料需求表](https://raw.githubusercontent.com/SeanCao2007/cn-industry-research/main/skills/cn-industry-research/assets/data-request.xlsx) · [底稿字段](skills/cn-industry-research/assets/working-papers.md) |
| 核对图表与正文中的关键数字 | [数字复核](skills/cn-industry-research/references/numbers.md) · [虚构测算底稿](skills/cn-industry-research/assets/numbers-example.json) |
| 交稿前检查结论、来源和文字 | [编辑准则](skills/cn-industry-research/references/editorial.md) · [交付清单](skills/cn-industry-research/references/review.md) |

> [!IMPORTANT]
> **内部材料请留在获准使用的环境中。** 请勿将原始研报、客户资料、访谈记录或填好的工作簿提交到公开仓库、Issue 或公开链接。这个 Skill 不附带数据库、付费终端权限或账户凭据。使用模板前请另存一份。

<details>
<summary>运行可选的数字和文字复核脚本</summary>

在仓库根目录运行以下命令。脚本只使用 Python 标准库，无需安装第三方依赖。

```sh
python3 skills/cn-industry-research/scripts/check_numbers.py \
  skills/cn-industry-research/assets/numbers-example.json
```

数字脚本核对已录入 JSON 的合计、增速、毛利、估值等关系。示例应完成 4 项比较及复算，提示 0 项。它无法自行判断材料来源是否可靠。

```sh
python3 skills/cn-industry-research/scripts/review_copy.py "报告.docx"
```

请将文件名替换为你的报告路径。文字脚本支持 DOCX、UTF-8 Markdown 和纯文本，可定位批注、重复段尾及前后矛盾的表述，供人工复核。

</details>

<details>
<summary>仓库结构、测试与打包 · v0.3.1</summary>

[技能入口](skills/cn-industry-research/SKILL.md) 所在的 `skills/cn-industry-research/` 是完整安装目录。`prompts/` 提供独立提示词，`docs/` 存放首页插图。测试、打包工具和 README 均不随技能安装。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/package_skill.py
```

打包命令会核对发布清单、相对链接与模板，生成 `dist/行研报告撰写-skill-v0.3.1.zip`。可用 `--out-dir` 指定输出目录。已有同名但内容不同的文件时，工具会停止，避免覆盖。

[独立使用测试](tests/scenarios.md) · [公司点评试用记录](tests/v0.3.0.md) · [协作试用记录](tests/v0.2.0.md) · [投行专项回归](tests/banking.md)

</details>

[返回安装](#安装)　·　[打开技能入口](skills/cn-industry-research/SKILL.md)

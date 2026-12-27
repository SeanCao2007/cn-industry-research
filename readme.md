# 券商行业研究 Skill

**v0.2.0**　与用户一起提出研究问题、商定资料来源、核对测算和撰写中文行业研究报告。默认以券商研究所行业研究员的视角工作。只有明确委托时才讨论投行承揽。

[进入 Skill](skills/cn-industry-research/SKILL.md)　[查看稿件类型](skills/cn-industry-research/references/report.md)　[打开资料需求表](skills/cn-industry-research/assets/data-request.xlsx)

## 使用

解压后把完整的 `cn-industry-research/` 目录放入 Agent 所用技能目录。使用仓库源码时，只复制 [skills/cn-industry-research/](skills/cn-industry-research/)。确保 `SKILL.md` 位于该文件夹第一层。以 Codex 为例，目标为 `$CODEX_HOME/skills/cn-industry-research/`，未设置时通常为 `~/.codex/skills/cn-industry-research/`。其他能读文件的 Agent 也可以直接读入口并按相对链接取用资料。

从 v0.1.0 升级时，新调用名为 `$cn-industry-research`。如装过 `cn-ib-industry-research`，将旧版备份至技能搜索目录之外，避免两个版本同时响应普通行研。安装包不会自动修改已有安装或项目。

> 用 $cn-industry-research 和我一起做国内商用设备行业研究。市场在讨论换新能否抵消新店减少。我有两份年报和渠道访谈，先判断哪张底表最重要，哪些材料还需要我协调。

> 用 $cn-industry-research，只看附件，给研究例会写一页调价快评。说清这次变化对不同厂商的毛利影响，什么情况会改变你的判断。

## 协作

1. 先读已有材料，找可能推翻主张的证据。Agent 主动索取现成、团队整理或已购数据，提出可选分工。不需要用户先填表。
2. 先确定自行取数的来源、对象、时点、指标和权限。可直接回复“终端底表我提供，免费公告按你说的查，工商信息我给导出”。对已有明确授权不重复请示。
3. 在研究过程中讨论分歧，补证或修正判断。成稿只呈现经得起复核的结论、条件与风险。报告不附授权记录、工作批注和补件清单。
4. [投行内部分享](skills/cn-industry-research/references/ib.md)单独保留原有五章写法和[虚构示例](skills/cn-industry-research/references/ib-example.md)。仅在明确有此委托时使用。

## 资料与使用边界

- 该包提供方法和模板，不附带数据库、真实项目资料、联网工具、企查查接口或任何账户权限。能否自行取数取决于用户确认和当前 Agent 的工具。只交附件也可以使用。无需在聊天中提供密码、验证码或会话凭据。
- [首轮沟通单](skills/cn-industry-research/assets/request.md)可以直接改写。[底稿字段](skills/cn-industry-research/assets/working-papers.md)适合轻量项目。Excel 适合跨团队分工，三张表以需求编号衔接。先在项目目录另存副本，按本次课题删减预填。记录“申请查询”不会产生授权。
- [企业核查](skills/cn-industry-research/references/corporate-checks.md)说明如何记录股权沿革、穿透、处罚和司法事项。[终稿编辑准则](skills/cn-industry-research/references/editorial.md)区分研究过程中的疑问和必须保留的实质风险。
- 可选文字检查支持 UTF-8 Markdown、纯文本、DOCX。在仓库根目录运行 `python3 skills/cn-industry-research/scripts/review_copy.py "报告.docx"`。它只报告定位线索，不自动改稿，不验证事实。无 Python 环境可按[交付复核](skills/cn-industry-research/references/review.md)人工检查。

## 仓库维护

| 位置 | 用途 | 随安装包提供 |
|---|---|---|
| `skills/cn-industry-research/` | 独立运行的入口、指引、模板、界面元数据与可选检查脚本 | 是 |
| [agent.md](agent.md) | 开发约定及逐次 Git 提交规则 | 否 |
| `readme.md`、`tests/`、`tools/` | 项目说明、测试和打包工具 | 否 |

在仓库根目录使用 Python 3.9 及以上版本，无需联网或安装第三方依赖。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/package_skill.py
```

打包命令生成 `dist/cn-industry-research-v0.2.0.zip`。只打包发布清单中的文件，检查入口、相对链接、资料模板和压缩包内容。可用 `--out-dir` 指定其他输出目录。已存在的同名不同内容文件不会被覆盖。发布前另做[无背景测试](tests/scenarios.md)，用全新会话验证实际研究与沟通行为。

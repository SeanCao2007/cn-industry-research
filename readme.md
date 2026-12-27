# 中资投行行业研究 Skill

**v0.1.0**　帮助投行团队与 Agent 共同完成行业研究，重点解决资料从哪里取得、哪些判断经得起复核、哪些企业值得先接洽。适合内部行业分享、单章研究、报告更新和审稿。

[进入 Skill](skills/cn-ib-industry-research/SKILL.md)　[查看完整虚构示例](skills/cn-ib-industry-research/references/example.md)　[打开资料需求表](skills/cn-ib-industry-research/assets/data-request.xlsx)

## 怎样开始一次研究

将安装包解压，把完整的 `cn-ib-industry-research/` 文件夹放入支持 Skill 的 Agent 所用技能目录。使用仓库源码时，只复制 [skills/cn-ib-industry-research/](skills/cn-ib-industry-research/)。确保 `SKILL.md` 位于该文件夹的第一层。以 Codex 本地目录为例，目标为 `$CODEX_HOME/skills/cn-ib-industry-research/`，未设置时通常为 `~/.codex/skills/cn-ib-industry-research/`。保留已有版本，避免直接覆盖本地修改。

其他能读文件的 Agent 可以直接读 `SKILL.md`，按相对链接取用所需资料。无需原始样本或本仓库的开发记录。使用时可以这样说。

> 用 $cn-ib-industry-research 和我一起做一份工业检测设备行研，供投行部讨论下一季度应拜访哪些企业。我有几份年报和一张初步名单，研究所可能买过行业数据。先看看缺什么，给我一份你建议的分工。

已有完整材料时也可以直接限定范围。

> 用 $cn-ib-industry-research，只用我提供的材料，按附件中的信息截止日更新资本运作动态和业务机会两章。讨论项目优先级时请直接指出我原有判断中的问题。

## 合作时各自负责什么

1. **先把问题说清。** Agent 读已有材料，明确需要支持的业务判断和口径，列出关键资料缺口及替代方案。用户可以提供现成资料、协调研究所、提供已购数据的可用部分，或授权代查。无需填写整份表。
2. **逐项约定取数。** 用户决定哪些渠道可以查、查哪些对象和字段、允许什么操作及用途。可直接回复“市场底表我找研究员，公告按你列的范围查，企查查我给导出”。研究所资料、公开检索、账户使用、付费与导出分别处理。清楚的已有授权继续有效。
3. **带着证据讨论。** 研究中遇到关键口径矛盾、重大缺件或业务排序变化，Agent 给出自己的分析和可选方案，必要时向用户追问。用户可以反驳或补充。新证据应同步改变测算、正文和企业表。
4. **交能直接阅读的报告。** 工作问题在过程中处理。读者看到研究结论、依据、交易条件和对业务的影响。研究员的检索记录、补件清单与内部争论不混入成稿。

默认五章覆盖行业基本情况、行业动态与未来发展方向、竞争格局与行业主要公司、资本运作动态、投行业务机会分析。上市与未上市公司分别梳理，按业务类型排出优先级，并说明接洽议题。可按用户模板、目标和范围调整。

## 资料与使用边界

- 该包提供方法和模板，不附带数据库、真实项目资料、联网工具、企查查接口或任何账户权限。能否自行取数取决于用户确认和当前 Agent 的工具。只交附件也可以使用。无需在聊天中提供密码、验证码或会话凭据。
- [首轮沟通单](skills/cn-ib-industry-research/assets/request.md)可以直接改写。[底稿字段](skills/cn-ib-industry-research/assets/working-papers.md)适合轻量项目。Excel 适合跨团队分工，三张表以需求编号衔接。先在项目目录另存副本，按本次课题删减预填。记录“申请查询”不会产生授权。
- [企业核查](skills/cn-ib-industry-research/references/corporate-checks.md)说明如何记录股权沿革、穿透、处罚和司法事项。[终稿编辑准则](skills/cn-ib-industry-research/references/editorial.md)区分研究过程中的疑问和必须保留的实质风险。
- 可选文字检查支持 UTF-8 Markdown、纯文本、DOCX。在仓库根目录运行 `python3 skills/cn-ib-industry-research/scripts/review_copy.py "报告.docx"`。它只报告定位线索，不自动改稿，不验证事实。无 Python 环境可按[交付复核](skills/cn-ib-industry-research/references/review.md)人工检查。

## 仓库维护

| 位置 | 用途 | 随安装包提供 |
|---|---|---|
| `skills/cn-ib-industry-research/` | 独立运行的入口、指引、模板、界面元数据与可选检查脚本 | 是 |
| [agent.md](agent.md) | 开发约定及逐次 Git 提交规则 | 否 |
| `readme.md`、`tests/`、`tools/` | 项目说明、测试和打包工具 | 否 |

在仓库根目录使用 Python 3.9 及以上版本，无需联网或安装第三方依赖。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B tools/package_skill.py
```

打包命令生成 `dist/cn-ib-industry-research-v0.1.0.zip`。只打包发布清单中的文件，检查入口、相对链接、资料模板和压缩包内容。可用 `--out-dir` 指定其他输出目录。已存在的同名不同内容文件不会被覆盖。发布前另做[无背景测试](tests/scenarios.md)，用全新会话验证实际研究与沟通行为。

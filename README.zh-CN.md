# MarcomCraft（`v1.0.0`）

**一套开源、品牌中立、面向多语言营销传播（Marcom）的 Agent Skill**，遵循 [Agent Skills 开放规范](https://agentskills.io/specification)。

[English](README.md) | [简体中文](README.zh-CN.md)

---

## 为什么需要 MarcomCraft？

通用大模型在处理营销传播任务时，常出现一类高度可复现的能力缺陷：空洞的“AI 营销套话”（如“赋能”“闭环”“颠覆”“seamless”“revolutionary”）、只罗列参数却不翻译成买家价值的“自嗨式表达”、缺少证据的极限词与夸大宣传（触碰中国《广告法》、美国 FTC、英国 ASA/CAP、香港《商品说明条例》等红线）、生硬的直译翻译腔、两岸三地中文用词混杂、美英英语拼写与法规混用，以及把极客、独立幽默或奢华克制的品牌声音抹平成千篇一律的“企业客服体”。

**MarcomCraft** 将成熟的 Marcom 专业判断原则、区域语言与合规标准、自上而下的审校诊断框架以及零依赖确定性检查脚本，工程化为轻量、按需加载的 Agent Skill：

- **全链路能力覆盖**：覆盖品牌定位与卖点提炼、多渠道文案创作与改写、跨市场本地化与创译、术语治理，以及 P0–P3 分级内容审查与问题诊断。
- **品牌中立，防风格污染**：不绑定任何单一品牌口吻，显式确立“用户品牌规范与术语表 > 目标 Locale 规范 > 通用传播原则”的优先级，保护犀利技术体、幽默独立品牌、克制奢华体等差异化声音。
- **五个区域语言模块**：核心方法论与区域语言规范解耦，内置 **`en-US`**、**`en-GB`**（英国英语，命令行同时兼容 `en-UK` 别名）、**`zh-CN`**、**`zh-HK`**、**`zh-TW`** 五个独立市场模块。
- **渐进式披露（Progressive Disclosure）**：核心路由文件 `SKILL.md` 仅 **85 行**（约 1,850 tokens），目录 `description` 控制在 **349 字符**以内（兼顾 DSH 默认 500 字符截断阈值与 Agent Skills 1,024 字符规范上限）。Agent 按任务仅加载 2–4 个匹配参考文件，不读取无关语言规范。
- **确定性机械校验**：内置纯 Python 3 标准库校验器（`marcom_lint.py`），可自动识别区域引号与全半角标点、简繁混用、陆港台典型词汇串味、香港书面语/粤语混用、美英拼写双向互查、术语大小写以及中英文折扣换算错误（如 `20% off` 误译为 `2 折`）。

---

## 开发与回归验证

本项目保留开发及回归测试记录，而非独立泛化能力基准。T01–T07 曾用于指导 Skill 开发；H01–H04 曾用于发现缺陷和指导修复。因此，修复后的成绩只反映已知案例的表现，不能作为未见样本上的泛化能力证据。原始记录保留，以便复核。

| 历史测试集 | 无 Skill | 加载 Skill | 平均差值 |
| :--- | ---: | ---: | ---: |
| H01–H04（修复后回归） | 7.18 | 8.60 | +1.43 |
| T01–T07（开发测试，混合迭代） | 8.37 | 9.14 | +0.77 |

以上为单一模型家族、单次采样、模型评分结果；不同轮次的基线评分存在波动。不能据此宣称统计显著或跨模型能力提升。en-GB 尚未纳入上述成对质量测试。

历史 DSH 触发抽测：11/11 正确（7/7 正例，4/4 负例）。详见[评测报告](evals/EVAL_REPORT.md)及[原始样例和已有评审记录](evals/benchmark/)。独立留出集及多模型对照为后续工作。

---

## 支持语言与市场

| Locale | 目标市场 | 核心公开标准依据 |
| --- | --- | --- |
| **`en-US`** | 美国英语 | FTC Act §5、16 CFR Parts 233/251/255/260、CAN-SPAM、PlainLanguage.gov、WCAG 2.2、CLDR |
| **`en-GB`** | 英国英语 *（命令行支持 `en-UK` 别名）* | UK ASA / CAP Code、DMCC Act 2024、FCA Consumer Duty / BCOBS / FSMA s.21、UK GDPR & PECR、GOV.UK Style Guide、CLDR |
| **`zh-CN`** | 中国大陆简体中文 | GB/T 15834-2011、GB/T 15835-2011、W3C `clreq`、《中华人民共和国广告法》、市场监管总局 2023 执法指南、2022 价格规定 |
| **`zh-HK`** | 中国香港繁体中文 | 港式书面语与港式口语/粤文双轨分域、香港《商品说明条例》（第 362 章）、第 486 章、香港教育局字形参考、W3C `clreq` |
| **`zh-TW`** | 中国台湾繁体中文 | 台湾教育部《重订标点符号手册（修订版）》、国教院《乐词网》、《公平交易法》第 21 条、《消费者保护法》、W3C `clreq` |

---

## 安装与多 Harness 兼容性

Skill 规范目录位于 **`.agents/skills/marcom-craft/`**。

| Agent Harness | 发现 / 安装路径 | 兼容状态 |
| :--- | :--- | :--- |
| **DeepSeek Harness (DSH)** | 自动发现 `<projectRoot>/.agents/skills/marcom-craft/`（或 `~/.agents/skills/marcom-craft/`） | **已实机运行验证**（目录发现、`skill` 工具加载、按需读取参考、脚本执行及 11/11 触发准确率验证） |
| **OpenAI Codex** | `<repoRoot>/.agents/skills/marcom-craft/` 或 `~/.agents/skills/marcom-craft/` | 规范对齐（`agentskills.io`）；注意 Codex CLI `>=0.176.0` 默认隐藏描述，建议显式调用 `$marcom-craft` 或开启 `omit_skill_descriptions = false` |
| **Gemini CLI** | `.agents/skills/marcom-craft/`（优先别名）或 `.gemini/skills/marcom-craft/` | 规范对齐（官方 Skills 文档）；本环境未实机执行 |
| **Claude Code** | 复制或软链至 `.claude/skills/marcom-craft` 或 `~/.claude/skills/marcom-craft` | 规范对齐（官方 Skills 文档）；本环境未实机执行 |
| **Google Antigravity** | `.agents/skills/marcom-craft/` | 规范对齐（官方 Skills 文档）；本环境未实机执行 |

### 快速安装

按 Harness 选择安装位置。以下命令从本地克隆目录复制 Skill；如果已经克隆，可先使用 Git 更新现有副本。安装不会自动删除或覆盖已有 Skill。

**macOS / Linux：**

```bash
git clone https://github.com/FRDian/MarcomCraft.git
src="$PWD/MarcomCraft/.agents/skills/marcom-craft"
# 全局安装；项目级安装可将 dest 改为 "$PWD/.agents/skills/marcom-craft"。
# Claude Code 可使用 "$HOME/.claude/skills/marcom-craft"。
dest="$HOME/.agents/skills/marcom-craft"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Destination already exists: %s\nReview and back up your installed copy before replacing it.\n' "$dest"
else
  mkdir -p "$(dirname "$dest")" && cp -R "$src" "$dest"
fi
```

**Windows（PowerShell）：**

```powershell
git clone https://github.com/FRDian/MarcomCraft.git
$src = Join-Path $PWD 'MarcomCraft/.agents/skills/marcom-craft'
$dest = Join-Path $HOME '.agents/skills/marcom-craft'
# 项目级安装用 $PWD 替代 $HOME；Claude Code 使用 .claude/skills。
if (Test-Path -LiteralPath $dest) {
    Write-Warning "Destination exists; review and back up your installed copy before replacing it."
} else {
    New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
    Copy-Item -LiteralPath $src -Destination $dest -Recurse
}
```

更新或卸载前，请核实实际安装路径并备份本地修改。按 Harness 文档重启或重新加载 Skills。可选校验器需要 Python 3.10+，无需第三方依赖。

---

## 目录结构

```text
MarcomCraft/
├── .agents/skills/marcom-craft/           # 独立可安装的 Agent Skill 包
│   ├── SKILL.md                           # 轻量路由、优先级与核心不变量（85 行）
│   ├── references/
│   │   ├── core/                          # 4 个按任务内聚划分的核心方法论模块
│   │   │   ├── strategy-and-messaging.md
│   │   │   ├── voice-craft-and-channels.md
│   │   │   ├── localization-and-transcreation.md
│   │   │   └── governance-and-review.md
│   │   ├── locales/                       # 5 个相互隔离的 BCP 47 区域规范
│   │   │   ├── en-US.md
│   │   │   ├── en-GB.md
│   │   │   ├── zh-CN.md
│   │   │   ├── zh-HK.md
│   │   │   └── zh-TW.md
│   │   └── examples/
│   │       └── positive-and-negative-cases.md
│   ├── assets/
│   │   └── brand-profile-template.md      # 可选品牌语调与术语表 YAML 模板
│   └── scripts/
│       └── marcom_lint.py                 # 零第三方依赖的 Python 3 确定性校验器
├── docs/
│   ├── ARCHITECTURE.md                    # 架构决策记录（ADR）
│   └── SOURCES_AND_PROVENANCE.md          # 知识来源可追溯表与知识产权合规边界
├── evals/
│   ├── cases.json                         # 核心场景测试集（T01–T07）
│   ├── trigger_queries.json               # 正向触发与近邻负向防误触测试集
│   ├── runs/                              # T01–T07 基线与加载 Skill 对照输出存档
│   ├── benchmark/                         # H01–H04 盲评前后对照原稿、评语与触发记录
│   └── EVAL_REPORT.md                     # 评测与基准汇总报告
├── tests/
│   ├── validate_skill.py                  # Skill 规范、Token 预算、链接与洁净度检查
│   └── test_marcom_lint.py                # 校验器单元与 CLI 测试（16 项）
├── CHANGELOG.md
└── LICENSE                                # Apache License 2.0
```

---

## 确定性校验与测试命令

仅需 Python 3 标准库，无需额外安装任何依赖：

```bash
# 按目标 Locale 校验文案（支持 en-US | en-GB / en-UK | zh-CN | zh-HK | zh-TW）
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale en-GB --file draft.md --format text

# 香港书面语 / 粤语口语语域分离检查
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-HK --register formal --file hk_landing.md --format text

# 双语折扣换算 + 品牌术语表严格校验
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-TW --source-file source_en.md --glossary glossary.json --file draft_tw.md --strict

# 运行 Skill 规范与洁净度校验 + 单元测试
python3 tests/validate_skill.py
python3 tests/test_marcom_lint.py
```

---

## 知识产权、免责声明与开源协议

- **公开标准知识来源**：本项目所有规范规则均基于公开权威国家/国际标准、法律法规及公开专业方法论独立编写（完整溯源见 [`docs/SOURCES_AND_PROVENANCE.md`](docs/SOURCES_AND_PROVENANCE.md)）。
- **非正式法律意见**：文中关于美国 FTC、英国 ASA/CAP/DMCC/FCA、中国《广告法》、香港《商品说明条例》及台湾《公平交易法》的摘要仅用于编辑阶段前置风险筛查，不构成正式法律意见。
- **开源协议**：本项目原创内容采用 [**Apache License 2.0**](LICENSE) 协议发布；引用的外部标准与法规归原权利人所有，不纳入本项目协议。

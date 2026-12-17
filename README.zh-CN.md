# MarcomCraft 1.2.0

[English](README.md) · [简体中文](README.zh-CN.md)

MarcomCraft 是一款用于营销文案写作、本地化、创译和回校的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支持美国英语、英国英语、中国内地简体中文、香港繁体中文和台湾繁体中文。

## 从一则促销文案开始

> $marcom-craft 为中国内地用户写一封邮件的主题和一条最多 10 个汉字的广告。新用户首次购买年付方案可享八折。广告单独展示，没有补充说明。两处都要写清适用范围。

邮件主题可以写「新用户首次购买年付方案享八折」。广告可用「新客首购年付方案八折」，恰好 10 个汉字。若品牌要求保留「新用户」和「首次购买」全称，就需要增加版面或确认更短的说法。把优惠条件留在邮件正文里，单独看到广告的人仍会误解。

| 任务 | 建议提供 | 重点检查 |
| --- | --- | --- |
| 撰写与渠道改编 | 受众、说话人、版位、事实依据和语气样例 | 邮件主题、广告、分享卡片单独出现时，承诺是否仍成立 |
| 本地化与创译 | 市场、核准名称、界面截图和配图 | 读者能否找到对应操作，优惠范围和创意效果是否保留 |
| 回校 | 核准稿、修改清单和新版校样 | 是否漏改、多改或引入新承诺，注释是否仍指向正确对象 |

地区代码为 `en-US`、`en-GB`、`zh-CN`、`zh-HK` 和 `zh-TW`。香港文案可以分别指定旁白、对白与条款的语体。当任务涉及技术规格、性能参数、计量单位、型号配置、费率、折扣或价格时，Agent 会自动加载跨行业的[技术与商业编辑模块](.agents/skills/marcom-craft/references/core/technical-editorial.md)（适用于工业制造、汽车、化工涂料、生命科学、SaaS、金融、零售及消费电子），纯创意与品牌故事任务则不会加载无关技术规范。若需应用特定品牌的排版与标点偏好（如标题句号、引号体系、破折号间距、括号形式或紧凑单位间距），请通过[品牌配置模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)显式提供。

## 安装

若 Agent 能发现项目内的 `.agents/skills/`，直接打开仓库即可。也可以把整个 `marcom-craft` 文件夹复制到 Agent 的技能目录，再重新加载。以下命令适合首次克隆和安装，遇到已有安装会保留原目录。

**macOS / Linux (Bash)**

```bash
git clone https://github.com/FRDian/MarcomCraft.git
src="$PWD/MarcomCraft/.agents/skills/marcom-craft"
# 全局安装。项目级安装可将 dest 改为 "$PWD/.agents/skills/marcom-craft"。
# Claude Code 可使用 "$HOME/.claude/skills/marcom-craft"。
dest="$HOME/.agents/skills/marcom-craft"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Destination already exists: %s\nReview and back up your installed copy before replacing it.\n' "$dest"
else
  mkdir -p "$(dirname "$dest")" && cp -R "$src" "$dest"
fi
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/FRDian/MarcomCraft.git
$src = Join-Path $PWD 'MarcomCraft/.agents/skills/marcom-craft'
$dest = Join-Path $HOME '.agents/skills/marcom-craft'
# 项目级安装用 $PWD 替代 $HOME。Claude Code 使用 .claude/skills。
if (Test-Path -LiteralPath $dest) {
    Write-Warning "Destination exists; review and back up your installed copy before replacing it."
} else {
    New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
    Copy-Item -LiteralPath $src -Destination $dest -Recurse
}
```

## 检查一版校样

可选检查脚本只需要 Python 3.10 或更高版本。下面以英国英语文案为例。把一个版位的可见文案存为 `draft.txt`，将核准的名称和条件存为 `proof.json`，在仓库根目录运行命令。

```json
{
  "do_not_translate": ["Color Dock"],
  "required_terms": ["Color Dock"],
  "proof_lines": ["Annual plans only."]
}
```

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale en-GB --file draft.txt --glossary proof.json --strict --format text
```

`do_not_translate` 在名称出现时保护拼写，`required_terms` 检查漏字漏项，`proof_lines` 要求每条核准文字去除首尾空白后独占一行且只出现一次。更多配置见[项目模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)。核对英文优惠的中文译稿时，可选用相应中文地区代码并加上 `--source-file offer.txt`。多件商品的折扣仍须逐一核对归属。

若需在脚本层直接应用品牌排版规范（如台湾文案采用西式弯引号、英国文案采用 Oxford `-ize`），可传入 `--brand-profile profile.json`、`--ruleset standard|strict` 或 `--disable-rule <RULE_ID>`（仅限非保护类风格规则；商业准确性、折扣/优惠、日期、合规筛查、术语锁及回校规则不可关闭，也不会被 `do_not_translate` 屏蔽）。多商品或附带资格条件的促销文案，可传入 `--offers offers.json` 对商品与折扣对应关系、限定词（`up_to`）、适用资格与方案范围进行确定性校验。

## 验证与扩展

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

测试覆盖文件结构和部分可机械识别的错误。主张是否属实、排版是否合适，都需要结合实际成品复核。[v1.0.0 历史评测](evals/EVAL_REPORT.md)仅对应 1.0.0 版，v1.1.0 与重构版 1.2.0 候选版本的对照评测见[跨行业评测报告](evals/v1.1.0_cross_industry/REPORT.md)。扩展语言与审校方法见[架构说明](docs/ARCHITECTURE.md)和[编辑参考](docs/SOURCES_AND_PROVENANCE.md)。

[Apache 2.0 许可证](LICENSE)

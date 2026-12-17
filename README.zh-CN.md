# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md)

**让 AI 想得出好标题，也看得出哪几个字不能删。**

MarcomCraft 是一款帮你写广告、做创译、校对印前稿的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支持美式英语、英式英语、中国内地简体中文、香港繁体中文和台湾繁体中文。

比如，上海小剧场“迟灯”要在地铁站投一块灯箱。周三晚上，怎么让一个刚加完班、正准备回家的人临时起意去看场戏？

| 初稿 | 地铁灯箱 |
| --- | --- |
| 在忙碌的都市生活中，享受一段沉浸式戏剧时光。 | **下了班，给自己加场戏。**<br>每周三晚十点开演，全场 25 分钟。一个人来，现场就能买票。 |

标题把“加班”换成“加场戏”。再往下读一行，路人就知道赶不赶得上、要不要约人、来不来得及买票。

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[试写一条](#试写一条) · [其他安装方式](#安装) · [检查校样](#检查一版校样)

## 试写一条

把这段发给你的 Agent，换成自己的产品和版位就能用。

```text
$marcom-craft 帮上海小剧场“迟灯”写一张地铁灯箱广告，给周三晚上
刚加完班、一个人等车回家的人看。希望他看完就想顺路来看场戏。
每周三晚十点开演，演出 25 分钟，单人票现场可买。
灯箱上已有剧场名称和地址。只写一句标题和一行补充信息。
```

手里有初稿，可以标出最喜欢和最想删的各一句。要核对印前改稿，就把核准稿、修改清单和新校样一起交给它。

## 看看它会怎么写、怎么改

### 同一件产品，换个买家就换个开头

这台[机械节拍器](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C01.md)也能定时。写给赶稿的人，得先回答一个问题。手机就能定时，为什么还要在桌上摆一台？

> **只想定个时，怎么又回起消息了？**<br>
> 拧上发条，给自己 25 分钟。手机就留在包里。

换成练琴的人，值得先说的就成了那个能关掉节拍声的拨杆。

> **想听清自己的琴声？把节拍调成静音。**<br>
> 拨一下侧杆，跟着黄铜摆锤练。从 40 到 208 BPM，快慢由你。

### 广告只给 10 个字，哪几个不能删？

新用户首次购买年付方案可享八折。广告有品牌标志，单独展示，没有小字补充。

| 广告 | 谁会以为自己能享受优惠？ |
| --- | --- |
| 年付方案八折 | 正准备续费的老用户也会这么想。 |
| **新客首购年付方案八折** | 正好 10 个字，交代清楚谁能买、哪次买、买什么、打几折。 |

如果还必须写截止日期，10 个字放不下，就换一句不承诺折扣的标题，或给活动条件多留一行。

### 同一张歌单，地铁海报、对白和帮助页各有写法

音乐应用支持下载歌单、离线播放。换个市场和说话的人，这项功能就有了不同的说法。

| 版位 | 示例 |
| --- | --- |
| 美国地铁海报 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英国车站海报 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中国内地推送 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片对白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台湾帮助页 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一支香港广告，人物对白可以用口语粤语，优惠条款用正式书面语。品牌另有惯用译名、标点或口吻，可以通过[品牌配置模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)告诉它。

### 回校时，知道哪里该改，哪里该停笔

[英国音箱传单](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)的标题 **Small box. Proper room.** 已经核准，原样保留。出错的是上方横幅。排版后只剩“全线七五折”，漏掉了“须在 2027 年 6 月 30 日前用符合条件的旧音箱换购”。

[充电桩宣传页](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C07.md)写着“20 分钟充入 100 kWh”。算下来平均功率得达到 300 kW，这台设备的持续输出功率上限却只有 120 kW。改稿先撤下这句承诺，把算式留给工程团队核实。

## 安装

如果 Agent 能识别项目内的 `.agents/skills/`，直接打开仓库就能用。也可以运行开头的 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 命令，或将整个 [marcom-craft 文件夹](.agents/skills/marcom-craft/)复制到 Agent 的技能目录，再重新加载。撰稿和改稿无需安装 Python。

<details>
<summary>在 macOS、Linux 或 Windows 上手动安装</summary>

在准备存放新仓库的目录中运行。若技能目录已存在，下面的命令会保留原来的安装。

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

</details>

## 检查一版校样

赶着付印，可以让 Agent 只列出印厂还要改的地方。如果品名或条款必须一字不差，可用随附的脚本逐个版位检查。脚本只依赖 Python 3.10 及以上版本的标准库。

<details>
<summary>检查核准品名和必须单独成行的条款</summary>

下面以英国英语文案为例。把一个版位的可见文案存为 `draft.txt`，将核准的名称和条件存为 `proof.json`，在仓库根目录运行命令。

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

`do_not_translate` 在名称出现时保护拼写，`required_terms` 检查漏字漏项，`proof_lines` 要求每条核准文字去除首尾空白后独占一行且只出现一次。更多配置见[项目模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)。

用 `--brand-profile` 应用品牌风格，`--ruleset strict` 可将地区词汇警告提升为错误。只有非保护类风格规则可以关闭，受保护的检查对锁定术语仍然生效。

</details>

## 核对优惠

“Buy 3, save 20%”译成了“买两件享八折”。折扣算对了，购买门槛却从三件降到了两件。

让 Agent 分别读核准条款和顾客实际看到的文案，核对谁能享受哪项优惠、要买多少、续费时支付多少。简单文案无需准备 JSON。

<details>
<summary>为复杂优惠逐项比对原文与译文</summary>

- 英文源稿可用 `--source-file` 初查折扣数值和限定词。传入 `--offers` 列表可检查商品名附近的数字与指定用语。
- 复杂促销可按[配对事实示例](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts)分别记录两份文本的原句和事实，源稿与成稿均可用支持的任一语言。把示例 JSON 保存为 `facts.json`，再将 `Buy 3, save 20%.` 和 `买两件享八折。` 分别存入 `source.txt` 和 `draft.txt`，保留句末标点。运行后应看到 `minimum_quantity` 不一致的报错。

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

脚本核对所引原句是否存在、已录入的事实是否一致。编辑仍需确认提取准确、条件完整。从 1.3.1 起，仅凭“免费”等字样无法确定优惠对象时，检查结果可为 `REVIEW`。仅有复核项时，`--strict` 仍返回 0。自动化流程应同时读取 JSON 中的 `summary.needs_review`。

</details>

## 验证与扩展

[创意与编辑评测](evals/v1.3.0_creative_and_editorial/REPORT.md)公开了任务、两版原稿和评语。与 1.2.0 相比，1.3.0 候选版在 7 个新任务中的创意判断得分都更高，其中 3 个任务的事实准确性得分却更低。撰稿和评分用的是同一模型，每组对照每版各取一个样本。发布前请结合最终版面核实文案中的承诺。

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[早期评测](evals/EVAL_REPORT.md) · [跨行业案例](evals/v1.1.0_cross_industry/REPORT.md) · [编辑参考](docs/SOURCES_AND_PROVENANCE.md) · [扩展语言](docs/ARCHITECTURE.md#adding-a-locale) · [贡献指南](CONTRIBUTING.md)

[1.3.1 更新记录](CHANGELOG.md) · [Apache 2.0 许可证](LICENSE)

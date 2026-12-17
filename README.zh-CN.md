# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**让 AI 想得出好标题，也看得出哪几个字不能删。** 一款写广告、做创译、校对文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支持美式英语、英式英语及中国内地、香港和台湾的中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml)

比如，上海小剧场“迟灯”要在地铁站投一块灯箱。周三晚上，怎么让一个刚加完班、正准备回家的人临时起意去看场戏？

| 初稿 | 地铁灯箱 |
| --- | --- |
| 在忙碌的都市生活中，享受一段沉浸式戏剧时光。 | **下了班，给自己加场戏。**<br>每周三晚十点开演，全场 25 分钟。一个人来，现场就能买票。 |

标题把“加班”换成“加场戏”。再往下读一行，路人就知道赶不赶得上、要不要约人、来不来得及买票。

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[Claude Code](#claude-code) · [Codex](#codex) · [Cursor](#cursor) · [Gemini CLI](#gemini-cli) · [更多安装方式](#安装)

**不用终端也想试试？** 把[写作指引](.agents/skills/marcom-craft/SKILL.md)和[口吻指南](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md)粘贴到聊天框，再贴上下面的需求，去掉开头的 `$marcom-craft`。要使用地区指南和检查脚本，请安装[完整技能](.agents/skills/marcom-craft/)。

## 试一试

告诉 Agent 谁会看到这句话、在哪里看到、看完希望他做什么。先拿上面的剧场试试。

```text
$marcom-craft 帮上海小剧场“迟灯”写一张地铁灯箱广告，给周三晚上
刚加完班、一个人等车回家的人看。希望他看完就想顺路来看场戏。
每周三晚十点开演，演出 25 分钟，单人票现场可买。
灯箱上已有剧场名称和地址。只写一句标题和一行补充信息。
```

## 改了什么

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

## 写出自己的品牌口吻

找一篇同一渠道发过的文案，圈出一句“就算整篇重写，我也想留下这句”。让 Agent 从样稿里学口吻，价格、日期和承诺只看这次的资料。

```text
$marcom-craft 用我们品牌的口吻改写，保留核准的产品名。
只参考口吻的样稿：[粘贴旧文案]
这次可用的事实：[粘贴已确认的条款]
待改文案：[粘贴初稿]
```

## 怎么用

| 想要什么 | 可以这样说 |
| --- | --- |
| 直接出稿 | 写一句标题和一行正文，只给文案。 |
| 跨市场创译 | 改成香港版。对白用口语粤语，条款用正式书面语。 |
| 改稿并解释 | 重写开头，再说说你挑了哪个产品细节，为什么。 |
| 印前校对 | 对照核准稿、修改清单和新校样，只列还要改的地方。 |

在 Codex 中输入 `$marcom-craft`。其他工具如有技能菜单，可从中选择 `marcom-craft`。常用的核准名称和排版偏好可以存进[品牌配置模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)。

## 安装

按使用的工具任选一条 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 命令。下面的命令会为所有项目安装技能。只想在当前项目用，去掉 `--global`。

### Claude Code

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent claude-code
```

### Codex

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent codex
```

### Cursor

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent cursor
```

### Gemini CLI

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent gemini-cli
```

### 其他工具与手动安装

如果工具能读取 `.agents/skills/`，直接打开仓库即可。也可以[下载 ZIP](https://github.com/FRDian/MarcomCraft/archive/refs/heads/main.zip)，解压后把整个 [`.agents/skills/marcom-craft` 文件夹](.agents/skills/marcom-craft/)复制到[对应的技能目录](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，保留 `SKILL.md`、`references/`、`assets/` 和 `scripts/`，再重新加载技能。

## 它怎么判断

MarcomCraft 会把文案放回读者看到的位置。价格表上方的标题可以借用表里的信息，零售商把标题单独裁成横幅后，读者就看不到那些条件了。[技能](.agents/skills/marcom-craft/SKILL.md)会根据任务选用以下五份指南。

### 改稿前的五个问题

1. [读者为什么要在意？](.agents/skills/marcom-craft/references/core/strategy-and-messaging.md)
2. [这句话像这个品牌说的吗，放在这里合适吗？](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md)
3. [当地读者知道下一步该点哪里吗？](.agents/skills/marcom-craft/references/core/localization-and-transcreation.md)
4. [这些数字说的是同一型号、同一条件吗？](.agents/skills/marcom-craft/references/core/technical-editorial.md)
5. [定稿后动过哪里，还有什么漏改了？](.agents/skills/marcom-craft/references/core/governance-and-review.md)

## 完整案例

英国音箱传单只要求改三处。加上以旧换新优惠，价格调到 £299，门店换成 Covent Garden。零售商还会把页顶横幅裁下来单独投放。

<details>
<summary>对照印厂校样和修订稿</summary>

**印厂校样**

```text
Top promo banner: Save 25% on every Sound Loom until 30/06/2027
Headline: Small box. Proper room.
Body: SoundLoom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹ Now £299.
Price line: £279 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Legal line: © 2027 Loom Acoustics Ltd.
```

**修订稿**

```text
Top promo banner: Save 25% on Sound Loom when you trade in an eligible wired or Bluetooth speaker by 30 June 2027.
Headline: Small box. Proper room.
Body: Sound Loom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹
Price line: £299 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Footnote: ¹Tested at 50% volume with ANC on. Actual battery life varies by content and settings.
Legal line: © 2027 Loom Acoustics Ltd.
```

标题和门店行都没动。修订稿补回换购条件、品名里的空格和续航脚注，解决了同页出现两个价格的问题。哪些旧音箱能换购，还要在投放前确认。见[校对说明](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)。

</details>

## 可选检查

撰稿和改稿无需 Python。若需反复检查同一批规则，可在仓库根目录用 Python 3.10 或更高版本运行以下示例，无需安装第三方包。

<details>
<summary>检查一版校样</summary>

把版面上可见的文案存为 `draft.txt`，将下面的配置存为 `proof.json`。先把 `Color Dock` 和 `Annual plans only.` 分两行写入文案并运行检查。删去第二行再运行一次，就能看到漏掉条款的提示。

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

`do_not_translate` 保护拼写，`required_terms` 检查名称有无遗漏。去掉首尾空白后，`proof_lines` 中的每条文字都要独占一行，且只出现一次。[更多配置](.agents/skills/marcom-craft/assets/brand-profile-template.md)

</details>

“Buy 3, save 20%”译成了“买两件享八折”。折扣算对了，购买门槛却从三件降到了两件。

<details>
<summary>核对优惠</summary>

把[配对事实示例](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts)中的 JSON 保存为 `facts.json`。将 `Buy 3, save 20%.` 和 `买两件享八折。` 分别存入 `source.txt` 和 `draft.txt`，保留句末标点。运行后应看到 `minimum_quantity` 不一致的报错。

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

脚本核对所引原句和两边分别录入的事实。含义是否准确、条件是否完整，仍需编辑确认。仅有 `REVIEW` 时，`--strict` 仍返回 0。自动化流程请同时读取 JSON 中的 `summary.needs_review`。

</details>

## 评测与局限

在[与 1.2.0 的对照评测](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候选版在 7 个新任务上的创意判断得分都更高，其中 3 个任务的事实准确性得分却更低。撰稿和评分用的是同一模型，每组对照每版各取一个样本。评测未涵盖 1.3.1 的优惠核对改动。

发布前，请让相关负责人核实新增主张、当地要求和最终版面。

### 验证与扩展

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[早期评测](evals/EVAL_REPORT.md) · [跨行业案例](evals/v1.1.0_cross_industry/REPORT.md) · [扩展语言](docs/ARCHITECTURE.md#adding-a-locale) · [贡献指南](CONTRIBUTING.md)

## 资料来源

[编辑参考索引](docs/SOURCES_AND_PROVENANCE.md)按模块列出产品定位、广告写作、计量标准和各地语言习惯的资料来源。

## 版本历史

[更新记录](CHANGELOG.md)

## 许可证

[Apache 2.0](LICENSE)

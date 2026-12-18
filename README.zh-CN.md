# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**让 AI 想得出好标题，也看得出哪几个字不能删。** 一款写广告、做创译、校对文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支持美式英语、英式英语及中国内地、香港和台湾的中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml) [![skills.sh installs](https://skills.sh/b/frdian/marcomcraft)](https://www.skills.sh/frdian/marcomcraft/marcom-craft)

## 安装

**推荐使用 Vercel 的 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 安装**

```bash
npx skills add FRDian/MarcomCraft -g -y
```

`-g` 表示全局安装，所有项目都能用。`-y` 跳过 Skills CLI 的确认提示，方便 Agent 自动安装。

如需无人值守安装，可运行 `npx --yes skills add FRDian/MarcomCraft -g -y`。其中 `--yes` 还能跳过 `npx` 下载 CLI 时的确认提示。

只在当前项目使用时，去掉 `-g`。如需[指定工具](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，可在命令末尾加上相应参数，例如 `--agent codex`。

手动安装时，将整个[技能目录](.agents/skills/marcom-craft/)复制到对应工具的技能目录，再重新加载。

## 能做什么

- **创意文案：** 找到有辨识度的传播角度，撰写标题，并适配不同渠道。
- **本地化与创译：** 针对 `en-US`、`en-GB`、`zh-CN`、`zh-HK` 和 `zh-TW` 调整口吻、用词与语体。
- **编辑与校对：** 核对产品主张、技术参数、优惠条件，保留已核准的文案。

## 三个例子

### 创意文案

比如，上海小剧场“迟灯”要在地铁站投一块灯箱。周三晚上，怎么让一个刚加完班、正准备回家的人临时起意去看场戏？

| 初稿 | 地铁灯箱 |
| --- | --- |
| 在忙碌的都市生活中，享受一段沉浸式戏剧时光。 | **下了班，给自己加场戏。**<br>每周三晚十点开演，全场 25 分钟。一个人来，现场就能买票。 |

标题把“加班”换成“加场戏”。再往下读一行，路人就知道赶不赶得上、要不要约人、来不来得及买票。

### 保留完整优惠条件

新用户首次购买年付方案可享八折。广告有品牌标志，单独展示，没有小字补充。

| 广告 | 谁会以为自己能享受优惠？ |
| --- | --- |
| 年付方案八折 | 正准备续费的老用户也会这么想。 |
| **新客首购年付方案八折** | 正好 10 个字，交代清楚谁能买、哪次买、买什么、打几折。 |

如果还必须写截止日期，10 个字放不下，就换一句不承诺折扣的标题，或给活动条件多留一行。

### 按市场和渠道调整表达

音乐应用支持下载歌单、离线播放。换个市场和说话的人，这项功能就有了不同的说法。

| 版位 | 示例 |
| --- | --- |
| 美国地铁海报 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英国车站海报 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中国内地推送 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片对白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台湾帮助页 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一支香港广告，人物对白可以用口语粤语，优惠条款用正式书面语。品牌另有惯用译名、标点或口吻，可以通过[品牌配置模板](.agents/skills/marcom-craft/assets/brand-profile-template.md)告诉它。

## 试一试

```text
$marcom-craft 帮上海小剧场“迟灯”写一张地铁灯箱广告，给周三晚上
刚加完班、一个人等车回家的人看。希望他看完就想顺路来看场戏。
每周三晚十点开演，演出 25 分钟，单人票现场可买。
灯箱上已有剧场名称和地址。只写一句标题和一行补充信息。
```

在 Codex 中输入 `$marcom-craft`；其他工具可选择或点名该技能。日常品牌工作可提供已发布的口吻样稿和[品牌配置](.agents/skills/marcom-craft/assets/brand-profile-template.md)，本次活动的事实与条款应单独提供。

## 相关文档

[更多案例（英文）](docs/EXAMPLES.md) · [辅助检查工具（英文）](docs/LINTER.md) · [技能架构](docs/ARCHITECTURE.md) · [参考资料](docs/SOURCES_AND_PROVENANCE.md) · [更新记录](CHANGELOG.md)

## 评测与局限

在[与 1.2.0 的对照评测](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候选版在 7 个新任务上的创意判断得分都更高，其中 3 个任务的事实准确性得分却更低。撰稿和评分用的是同一模型，每组对照每版各取一个样本。评测未涵盖 1.3.1 的优惠核对改动。

发布前，请让相关负责人核实新增主张、当地要求和最终版面。

### 验证与扩展

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[早期评测](evals/EVAL_REPORT.md) · [跨行业案例](evals/v1.1.0_cross_industry/REPORT.md) · [扩展语言](docs/ARCHITECTURE.md#adding-a-locale) · [贡献指南](CONTRIBUTING.md)

## 许可证

[Apache 2.0](LICENSE)

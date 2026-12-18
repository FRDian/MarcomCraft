# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**寫廣告，讓人記住一句。校稿，連「低至」兩個字也不能漏。** MarcomCraft 是撰寫、創譯及校對廣告文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支援英式及美式英語、香港及台灣繁體中文和中國內地簡體中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml) [![skills.sh installs](https://skills.sh/b/frdian/marcomcraft)](https://www.skills.sh/frdian/marcomcraft/marcom-craft)

## 安裝

**建議使用 Vercel 的 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 安裝**

```bash
npx skills add FRDian/MarcomCraft -g -y
```

`-g` 會為所有項目安裝 MarcomCraft。`-y` 會略過 Skills CLI 的確認提示，方便 Agent 自動安裝。

如要全程自動安裝，可執行 `npx --yes skills add FRDian/MarcomCraft -g -y`。加上 `--yes`，亦可略過 `npx` 下載 CLI 時的確認提示。

如只供目前的項目使用，刪去 `-g` 即可。如要[指定工具](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，可在指令末尾加上相應參數，例如 `--agent codex`。

如手動安裝，請把整個[技能資料夾](.agents/skills/marcom-craft/)複製到相關工具的技能目錄，再重新載入。

## 主要功能

- **創意文案：** 找出有辨識度的傳播角度，撰寫標題，配合不同渠道。
- **本地化與創譯：** 為 `en-US`、`en-GB`、`zh-CN`、`zh-HK` 和 `zh-TW` 調整語氣、用詞及語體。
- **編輯與校對：** 核對產品聲稱、技術規格及優惠條款，保留已核准的文案。

## 三個例子

### 創意文案

香港小劇場「遲燈」想在港鐵站賣廣告。星期三晚上，怎樣讓剛放工的人看一眼燈箱，就想順道去看一齣戲？

| 初稿 | 港鐵燈箱 |
| --- | --- |
| 在繁忙都市中，享受一趟沉浸式劇場之旅。 | **今晚要加班？十點先開場。**<br>逢星期三晚十時開演，全長 25 分鐘。即場可買單人票。 |

正想說「邊趕得切呀」，就看到「十點先開場」。至於演多久、一個人去能否即場買票，下一行就有答案。

### 保留完整優惠條款

新客戶首次選購年費計劃可享八折。廣告已有品牌標誌，沒有其他位置列明條款。

| 廣告 | 誰會以為自己有折扣？ |
| --- | --- |
| 年費計劃八折 | 打算續約的現有客戶也可能以為自己有份。 |
| **新客首購年費計劃八折** | 剛好 10 個字，交代了對象、首次購買、適用計劃及折扣。 |

如必須同時列明截止日期，可要求多留一行，或改用不提折扣的標題。

### 配合市場及渠道

音樂程式可讓人下載歌單，離線收聽。乘客在月台看到的廣告，跟兩個朋友在車上的對話，說法自然不同。

| 廣告位置或用途 | 文案例子 |
| --- | --- |
| 美國地鐵海報 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英國車站海報 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中國內地推送通知 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片對白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台灣說明頁 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一段香港廣告，人物對白可用廣東話，優惠條款則用清晰的書面語。

## 試一試

```text
$marcom-craft 替香港小劇場「遲燈」寫一幅港鐵燈箱廣告。
讀者剛加完班，正獨自等車回家。想令他今晚就入場看戲。
逢星期三晚十時開演，全長 25 分鐘，即場可買單人票。
燈箱已有劇場名稱及地址。標題用口語廣東話，場次資料用一行書面語。
```

在 Codex 輸入 `$marcom-craft`；其他工具可選取或指名這項技能。日常品牌工作可提供已刊登的語氣參考及[品牌設定](.agents/skills/marcom-craft/assets/brand-profile-template.md)，並另行提供今次活動的資料及條款。

## 相關文件

[更多例子（英文）](docs/EXAMPLES.md) · [輔助校對工具（英文）](docs/LINTER.md) · [技能架構](docs/ARCHITECTURE.md) · [參考資料](docs/SOURCES_AND_PROVENANCE.md) · [更新紀錄](CHANGELOG.md)

## 評測與限制

在[與 1.2.0 的對照評測](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候選版本在 7 項新任務的創意判斷得分均較高，其中 3 項的事實準確度得分則較低。撰稿及評分由同一模型負責，每項任務只比較兩份文案，每個版本各一份。評測未涵蓋 1.3.1 的優惠核對改動。

刊登前，請由相關負責人核實新增的產品聲稱、當地規定及付印版面。

### 驗證與擴展

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[過往評測](evals/EVAL_REPORT.md) · [跨行業個案](evals/v1.1.0_cross_industry/REPORT.md) · [新增地區語言](docs/ARCHITECTURE.md#adding-a-locale) · [參與貢獻](CONTRIBUTING.md)

## 授權條款

[Apache 2.0](LICENSE)

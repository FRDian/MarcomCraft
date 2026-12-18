# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**幫你寫出讓人記得的標題，也幫你找出漏掉的優惠條件。** MarcomCraft 是用來撰寫、在地化和校對行銷文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支援美式與英式英語、台灣與香港繁體中文，以及中國大陸簡體中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml) [![skills.sh installs](https://skills.sh/b/frdian/marcomcraft)](https://www.skills.sh/frdian/marcomcraft/marcom-craft)

## 安裝

**建議使用 Vercel 的 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 安裝**

```bash
npx skills add FRDian/MarcomCraft -g -y
```

`-g` 會讓所有專案都能使用 MarcomCraft。`-y` 會略過 Skills CLI 的確認提示，方便 Agent 自動安裝。

若要讓 Agent 全程自動安裝，可執行 `npx --yes skills add FRDian/MarcomCraft -g -y`。加上 `--yes`，也能略過 `npx` 下載 CLI 時的確認提示。

若只想安裝在目前的專案，請移除 `-g`。若要[指定工具](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，可在指令最後加上對應的參數，例如 `--agent codex`。

若要手動安裝，將整個[技能資料夾](.agents/skills/marcom-craft/)複製到工具的技能目錄，再重新載入。

## 主要功能

- **創意文案：** 找到有辨識度的溝通角度，撰寫標題並配合不同版位。
- **在地化與創譯：** 針對 `en-US`、`en-GB`、`zh-CN`、`zh-HK` 和 `zh-TW` 調整語氣、用詞與語體。
- **編輯與校對：** 核對產品宣稱、技術規格及優惠條件，保留已核定的文案。

## 三個範例

### 創意文案

台北的小劇場「遲燈」想在捷運站打廣告。星期三晚上，怎麼讓一個剛加完班、準備搭車回家的人，臨時起意去看戲？

| 初稿 | 捷運燈箱 |
| --- | --- |
| 在忙碌的都會生活中，享受一段沉浸式劇場時光。 | **下班了，還趕得上一齣戲。**<br>每週三晚上十點開演，全長 25 分鐘。一個人來，現場就能買票。 |

等車的人最想知道，現在去還來得及嗎？標題先回答這個問題，再用一行字說清楚幾點開演、演多久、怎麼買票。

### 保留完整優惠條件

新用戶第一次購買年繳方案可享八折。這則廣告會單獨刊登，已有品牌標誌，沒有其他地方可以補充說明。

| 廣告 | 誰會以為自己能享有折扣？ |
| --- | --- |
| 年繳方案八折 | 準備續訂的老用戶也可能這麼想。 |
| **新客首購年繳方案八折** | 剛好 10 個字，交代清楚誰符合資格、第幾次買、買哪個方案、打幾折。 |

如果還得列出活動截止日，10 個字放不下，就請設計師多留一行，或換個不提折扣的標題。

### 配合市場與版位

這款音樂 App 能下載播放清單，離線也能聽。趕著搭車時，乘客只需要一句提醒。打開說明頁時，他想知道怎麼做。

| 版位 | 文案範例 |
| --- | --- |
| 美國地鐵海報 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英國車站海報 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中國大陸推播通知 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片對白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台灣說明頁 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一支香港廣告裡，角色可以用廣東話聊天，優惠條款則用正式的書面語。

## 動手試試

```text
$marcom-craft 幫台北的小劇場「遲燈」寫捷運燈箱廣告。
讀者剛加完班，一個人在月台等車。希望他看了就想順路去看戲。
每週三晚上十點開演，全長 25 分鐘，現場可買單人票。
燈箱上已有劇場名稱和地址。請給我一句標題，再用一行字補充場次和購票資訊。
```

在 Codex 輸入 `$marcom-craft`；其他工具可選取或指定這項技能。日常品牌工作可提供已發布的語氣範本和[品牌設定](.agents/skills/marcom-craft/assets/brand-profile-template.md)，並另外提供這次活動的事實與條件。

## 相關文件

[更多範例（英文）](docs/EXAMPLES.md) · [輔助校對工具（英文）](docs/LINTER.md) · [技能架構](docs/ARCHITECTURE.md) · [參考資料](docs/SOURCES_AND_PROVENANCE.md) · [更新紀錄](CHANGELOG.md)

## 評測與限制

在[與 1.2.0 的比較測試](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候選版在 7 項新任務的創意判斷得分都較高，其中 3 項的事實準確度得分卻較低。同一個模型負責撰稿和評分，每項任務只比較兩份文案，每個版本各一份。這次評測未涵蓋 1.3.1 的優惠核對功能調整。

刊登前，請負責人確認新增的產品宣稱、當地規定和最終版面。

### 驗證與擴充

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[歷次評測](evals/EVAL_REPORT.md) · [跨產業案例](evals/v1.1.0_cross_industry/REPORT.md) · [新增語系](docs/ARCHITECTURE.md#adding-a-locale) · [貢獻指南](CONTRIBUTING.md)

## 授權條款

[Apache 2.0](LICENSE)

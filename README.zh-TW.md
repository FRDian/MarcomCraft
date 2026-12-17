# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**幫你寫出讓人記得的標題，也幫你找出漏掉的優惠條件。** MarcomCraft 是用來撰寫、在地化和校對行銷文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支援美式與英式英語、台灣與香港繁體中文，以及中國大陸簡體中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml)

台北的小劇場「遲燈」想在捷運站打廣告。星期三晚上，怎麼讓一個剛加完班、準備搭車回家的人，臨時起意去看戲？

| 初稿 | 捷運燈箱 |
| --- | --- |
| 在忙碌的都會生活中，享受一段沉浸式劇場時光。 | **下班了，還趕得上一齣戲。**<br>每週三晚上十點開演，全長 25 分鐘。一個人來，現場就能買票。 |

等車的人最想知道，現在去還來得及嗎？標題先回答這個問題，再用一行字說清楚幾點開演、演多久、怎麼買票。

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[Claude Code](#claude-code) · [Codex](#codex) · [Cursor](#cursor) · [Gemini CLI](#gemini-cli) · [其他安裝方式](#安裝)

**不用終端機也能試寫嗎？** 可以。把[寫作指引](.agents/skills/marcom-craft/SKILL.md)和[台灣用語指南](.agents/skills/marcom-craft/references/locales/zh-TW.md)貼到對話框，再貼上下面的需求，拿掉開頭的 `$marcom-craft`。若要使用所有參考資料和檢查工具，請安裝[完整技能](.agents/skills/marcom-craft/)。

## 動手試試

跟 Agent 說說誰會在哪裡看到廣告，以及你希望讀者接著做什麼。先拿剛才的燈箱試試。

```text
$marcom-craft 幫台北的小劇場「遲燈」寫捷運燈箱廣告。
讀者剛加完班，一個人在月台等車。希望他看了就想順路去看戲。
每週三晚上十點開演，全長 25 分鐘，現場可買單人票。
燈箱上已有劇場名稱和地址。請給我一句標題，再用一行字補充場次和購票資訊。
```

## 改了什麼

### 同一台節拍器，換個人讀，開頭就不一樣

這台[機械節拍器](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C01.md)也能計時。對正在趕稿的人來說，手機就能計時，桌上為什麼還要多擺一台？

> **只是想設個計時器，怎麼又開始回訊息了？**<br>
> 上好發條，留 25 分鐘給自己。手機就放在包包裡。

換成練琴的人，先讓他試試看側邊的撥桿。

> **想聽清楚自己的琴聲？把節拍器切成靜音。**<br>
> 輕輕一撥，跟著黃銅擺錘練習。從 40 到 208 BPM，快慢由你。

### 廣告只能放 10 個字，哪些字不能刪？

新用戶第一次購買年繳方案可享八折。這則廣告會單獨刊登，已有品牌標誌，沒有其他地方可以補充說明。

| 廣告 | 誰會以為自己能享有折扣？ |
| --- | --- |
| 年繳方案八折 | 準備續訂的老用戶也可能這麼想。 |
| **新客首購年繳方案八折** | 剛好 10 個字，交代清楚誰符合資格、第幾次買、買哪個方案、打幾折。 |

如果還得列出活動截止日，10 個字放不下，就請設計師多留一行，或換個不提折扣的標題。

### 同一份播放清單，捷運海報、對白和說明頁各有寫法

這款音樂 App 能下載播放清單，離線也能聽。趕著搭車時，乘客只需要一句提醒。打開說明頁時，他想知道怎麼做。

| 版位 | 文案範例 |
| --- | --- |
| 美國地鐵海報 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英國車站海報 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中國大陸推播通知 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片對白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台灣說明頁 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一支香港廣告裡，角色可以用廣東話聊天，優惠條款則用正式的書面語。

### 校對時，哪些地方該保留？

[英國喇叭廣告單](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)的標題 **Small box. Proper room.** 已經定稿，原句保留。出錯的是上方橫幅。排版後只剩「全系列 75 折」，漏了「須在 2027 年 6 月 30 日前（含當日）持符合資格的舊喇叭換購」。

[充電樁產品頁](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C07.md)寫著「20 分鐘充入 100 kWh」。這得靠平均 300 kW 的功率才能辦到，這款充電樁的持續輸出功率上限卻只有 120 kW。先撤下這句，把算式交給工程團隊確認。

## 讓文案讀起來像你的品牌

找一篇之前在這個版位刊登過的文案，標出最能代表品牌的一句話。舊稿用來抓語氣，價格、日期和優惠條件都以這次的資料為準。

```text
$marcom-craft 請用我們品牌的語氣改寫，保留已核定的產品名稱。
語氣參考：[貼上舊文案]
這次的活動資訊：[貼上已確認的條款]
要修改的文案：[貼上初稿]
```

## 使用方式

| 想拿到什麼 | 可以這樣問 |
| --- | --- |
| 直接拿到文案 | 寫一句標題和一行內文，只給我文案。 |
| 在地化 | 改寫成台灣版。操作步驟請沿用畫面上的按鈕名稱。 |
| 改稿和說明 | 重寫第一段，再告訴我你選了哪個產品特色，為什麼。 |
| 印前校對 | 比對定稿、修改清單和最新校樣，只列出還要改的地方。 |

在 Codex 輸入 `$marcom-craft`。其他工具若有技能選單，請選取 `marcom-craft`。可以用[品牌設定範本](.agents/skills/marcom-craft/assets/brand-profile-template.md)記下常用的正式名稱和排版偏好。

## 安裝

依照你使用的工具，選一行 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 指令。以下指令會讓所有專案都能使用這項技能。若只想裝在目前的專案，請移除 `--global`。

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

### 其他工具與手動安裝

如果工具能讀取 `.agents/skills/`，直接開啟這個專案即可。也可以[下載 ZIP 檔](https://github.com/FRDian/MarcomCraft/archive/refs/heads/main.zip)，解壓縮後將整個 [`.agents/skills/marcom-craft` 資料夾](.agents/skills/marcom-craft/)複製到[對應的技能目錄](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，保留 `SKILL.md`、`references/`、`assets/` 和 `scripts/`，再重新載入技能。

## 它怎麼判斷

MarcomCraft 會從讀者實際看到的版面來判斷。標題下方原本有價目表，通路商把標題單獨裁成橫幅後，顧客就看不到表裡的條件了。[技能](.agents/skills/marcom-craft/SKILL.md)會依需求選用以下五份指南。

### 改稿前的五個問題

1. [這個賣點跟讀者有什麼關係？](.agents/skills/marcom-craft/references/core/strategy-and-messaging.md)
2. [這句話符合品牌語氣和版位嗎？](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md)
3. [在地讀者知道下一步該按哪裡嗎？](.agents/skills/marcom-craft/references/core/localization-and-transcreation.md)
4. [這些數字來自同一款產品、同一組測試條件嗎？](.agents/skills/marcom-craft/references/core/technical-editorial.md)
5. [定稿後改了哪些地方，還漏了什麼？](.agents/skills/marcom-craft/references/core/governance-and-review.md)

## 完整範例

英國喇叭廣告單只要求改三處。加上舊換新優惠，售價改為 £299，門市改成 Covent Garden。通路商還會擷取上方的橫幅，單獨刊登。

<details>
<summary>對照印刷廠校樣和修正版</summary>

**印刷廠校樣**

```text
Top promo banner: Save 25% on every Sound Loom until 30/06/2027
Headline: Small box. Proper room.
Body: SoundLoom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹ Now £299.
Price line: £279 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Legal line: © 2027 Loom Acoustics Ltd.
```

**修正版**

```text
Top promo banner: Save 25% on Sound Loom when you trade in an eligible wired or Bluetooth speaker by 30 June 2027.
Headline: Small box. Proper room.
Body: Sound Loom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹
Price line: £299 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Footnote: ¹Tested at 50% volume with ANC on. Actual battery life varies by content and settings.
Legal line: © 2027 Loom Acoustics Ltd.
```

標題和門市資訊都保留了。修正版補回舊換新條件、品名裡的空格和續航力註腳，也解決了同一頁出現兩種售價的問題。哪些舊喇叭符合資格，刊登前還得確認。詳見[校對紀錄](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)。

</details>

## 輔助校對工具

寫稿和改稿不需要 Python。若有固定項目要反覆檢查，可在專案根目錄用 Python 3.10 以上版本執行以下範例，無須另外安裝套件。

<details>
<summary>檢查校樣</summary>

將版面上的文案存成 `draft.txt`，以下設定存成 `proof.json`。先把 `Color Dock` 和 `Annual plans only.` 分兩行寫進文案並執行檢查。刪掉第二行再試一次，就能看到漏掉條款的提示。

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

`do_not_translate` 保留指定拼法，`required_terms` 檢查是否漏掉名稱。忽略行首和行尾的空白後，`proof_lines` 裡的每段文字都要單獨占一行，且只能出現一次。[更多設定](.agents/skills/marcom-craft/assets/brand-profile-template.md)

</details>

「Buy 3, save 20%」翻成簡體中文「买两件享八折」。折扣算對了，最低購買數量卻從三件變成兩件。

<details>
<summary>核對優惠條件</summary>

將[逐項比對範例](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts)的 JSON 存成 `facts.json`。把 `Buy 3, save 20%.` 和 `买两件享八折。` 分別存成 `source.txt` 和 `draft.txt`，保留句末標點。執行後應會看到 `minimum_quantity` 不一致的錯誤訊息。

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

程式會核對引文和兩邊分別填入的資料。意思是否正確、條件是否完整，仍需編輯確認。若只有 `REVIEW`，即使加上 `--strict`，程式仍會回傳 0。請一併查看 JSON 中的 `summary.needs_review`。

</details>

## 評測與限制

在[與 1.2.0 的比較測試](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候選版在 7 項新任務的創意判斷得分都較高，其中 3 項的事實準確度得分卻較低。同一個模型負責撰稿和評分，每項任務只比較兩份文案，每個版本各一份。這次評測未涵蓋 1.3.1 的優惠核對功能調整。

刊登前，請負責人確認新增的產品宣稱、當地規定和最終版面。

### 驗證與擴充

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[歷次評測](evals/EVAL_REPORT.md) · [跨產業案例](evals/v1.1.0_cross_industry/REPORT.md) · [新增語系](docs/ARCHITECTURE.md#adding-a-locale) · [貢獻指南](CONTRIBUTING.md)

## 參考資料

[編輯參考索引](docs/SOURCES_AND_PROVENANCE.md)依主題整理產品定位、廣告寫作、度量衡標準和各地用語的資料來源。

## 版本紀錄

[更新紀錄](CHANGELOG.md)

## 授權條款

[Apache 2.0](LICENSE)

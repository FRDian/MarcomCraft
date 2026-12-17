# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**寫廣告，讓人記住一句。校稿，連「低至」兩個字也不能漏。** MarcomCraft 是撰寫、創譯及校對廣告文案的 [Agent Skill](.agents/skills/marcom-craft/SKILL.md)，支援英式及美式英語、香港及台灣繁體中文和中國內地簡體中文。

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml)

香港小劇場「遲燈」想在港鐵站賣廣告。星期三晚上，怎樣讓剛放工的人看一眼燈箱，就想順道去看一齣戲？

| 初稿 | 港鐵燈箱 |
| --- | --- |
| 在繁忙都市中，享受一趟沉浸式劇場之旅。 | **今晚要加班？十點先開場。**<br>逢星期三晚十時開演，全長 25 分鐘。即場可買單人票。 |

正想說「邊趕得切呀」，就看到「十點先開場」。至於演多久、一個人去能否即場買票，下一行就有答案。

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[Claude Code](#claude-code) · [Codex](#codex) · [Cursor](#cursor) · [Gemini CLI](#gemini-cli) · [其他安裝方法](#安裝)

**不想用終端機？** 把[撰稿指引](.agents/skills/marcom-craft/SKILL.md)和[香港用語指南](.agents/skills/marcom-craft/references/locales/zh-HK.md)貼到對話框，再貼上以下要求，略去開首的 `$marcom-craft`。如要使用全部參考資料及檢查工具，請安裝[完整技能](.agents/skills/marcom-craft/)。

## 試一試

告訴 Agent 廣告登在哪裏、誰會看到、看完想他做甚麼。可以先試試這幅燈箱。

```text
$marcom-craft 替香港小劇場「遲燈」寫一幅港鐵燈箱廣告。
讀者剛加完班，正獨自等車回家。想令他今晚就入場看戲。
逢星期三晚十時開演，全長 25 分鐘，即場可買單人票。
燈箱已有劇場名稱及地址。標題用口語廣東話，場次資料用一行書面語。
```

## 改了甚麼

### 同一個節拍器，寫給誰看？

這個[機械節拍器](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C01.md)也可用來計時。趕稿的人本來就有手提電話，為何還要多買一個計時器？

> **明明只係想較個鐘，點解又覆咗一輪短訊？**<br>
> 上好發條，畀自己 25 分鐘。電話擺喺袋入面就得。

到琴行選購節拍器的人，可能更想先試試機側的撥桿。

> **想聽清楚自己的琴聲？把節拍聲關掉。**<br>
> 撥一下，跟着黃銅擺錘練習。由 40 至 208 BPM，快慢隨你。

### 燈箱只放得下 10 個字，哪些字要留？

新客戶首次選購年費計劃可享八折。廣告已有品牌標誌，沒有其他位置列明條款。

| 廣告 | 誰會以為自己有折扣？ |
| --- | --- |
| 年費計劃八折 | 打算續約的現有客戶也可能以為自己有份。 |
| **新客首購年費計劃八折** | 剛好 10 個字，交代了對象、首次購買、適用計劃及折扣。 |

如必須同時列明截止日期，可要求多留一行，或改用不提折扣的標題。

### 同一張歌單，車站海報、短片對白和說明頁各有寫法

音樂程式可讓人下載歌單，離線收聽。乘客在月台看到的廣告，跟兩個朋友在車上的對話，說法自然不同。

| 廣告位置或用途 | 文案例子 |
| --- | --- |
| 美國地鐵海報 · `en-US` | Take your playlist underground. Download it before you ride. |
| 英國車站海報 · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| 中國內地推送通知 · `zh-CN` | 趁有信号，先把歌单下载好。 |
| 香港短片對白 · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| 台灣說明頁 · `zh-TW` | 先下載播放清單，離線時也能播放。 |

同一段香港廣告，人物對白可用廣東話，優惠條款則用清晰的書面語。

### 校對清樣，哪些地方不用改？

[英國揚聲器單張](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)的標題 **Small box. Proper room.** 已獲批，照原稿保留。要改的是頁頂橫額。排版後變了「全線 75 折」，漏了「須於 2027 年 6 月 30 日或之前以合資格舊揚聲器換購」。

[充電器宣傳單張](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C07.md)聲稱「20 分鐘可充入 100 kWh」，即平均功率要達到 300 kW。這款充電器的持續輸出功率上限只有 120 kW。先刪去這句，把計算過程交給工程人員核實。

## 寫出品牌一貫的口吻

選一篇在同一渠道刊登過的文案，指出哪一句最有品牌的味道。行文節奏可參考舊稿，價錢、日期和優惠條款一律以今次的資料為準。

```text
$marcom-craft 請沿用品牌口吻改寫，保留已核准的產品名稱。
舊稿只供參考語氣：[貼上舊稿]
今次的資料：[貼上已確認的條款]
要修改的文案：[貼上初稿]
```

## 用法

| 需要甚麼 | 可以這樣說 |
| --- | --- |
| 撰寫新稿 | 寫一句標題和一行內文，只交文案。 |
| 創譯香港版 | 對白用口語廣東話，優惠條款用正式書面語。 |
| 改稿並交代理由 | 重寫開首，簡述為何選這項產品特色做賣點。 |
| 付印前校對 | 對照核准稿、改稿指示和最新清樣，只列出尚待修改之處。 |

在 Codex 輸入 `$marcom-craft`。其他工具如設有技能選單，可選取 `marcom-craft`。經常用到的核准名稱及排版慣例可填入[品牌設定範本](.agents/skills/marcom-craft/assets/brand-profile-template.md)。

## 安裝

按所用工具選一項 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 指令。以下安裝方式適用於所有項目。如只供目前的項目使用，刪去 `--global`。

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

### 其他工具及手動安裝

如工具能讀取 `.agents/skills/`，直接開啟本項目即可。亦可[下載 ZIP 檔案](https://github.com/FRDian/MarcomCraft/archive/refs/heads/main.zip)，解壓縮後將整個 [`.agents/skills/marcom-craft` 資料夾](.agents/skills/marcom-craft/)複製到[相應的技能目錄](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)，保留 `SKILL.md`、`references/`、`assets/` 和 `scripts/`，再重新載入技能。

## 怎樣取捨

MarcomCraft 會按讀者實際看到的版面校稿。標題旁邊本來有價目表，零售商一旦把標題裁出來做橫額，顧客就看不到表內的條款。[技能](.agents/skills/marcom-craft/SKILL.md)會按需要選用以下五份指南。

### 改稿前的五個問題

1. [這個賣點跟讀者有甚麼關係？](.agents/skills/marcom-craft/references/core/strategy-and-messaging.md)
2. [這句像品牌平日的口吻嗎？放在這裏合適嗎？](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md)
3. [本地讀者看完，知道下一步要按哪裏嗎？](.agents/skills/marcom-craft/references/core/localization-and-transcreation.md)
4. [數字是否來自同一型號及測試條件？](.agents/skills/marcom-craft/references/core/technical-editorial.md)
5. [批核後改過甚麼，還漏了哪些修改？](.agents/skills/marcom-craft/references/core/governance-and-review.md)

## 完整例子

英國揚聲器單張只要求改三處。加入以舊換新優惠，售價改為 £299，分店改為 Covent Garden。零售商還會把頁頂橫額裁出來獨立刊登。

<details>
<summary>對照印刷廠清樣及修訂稿</summary>

**印刷廠清樣**

```text
Top promo banner: Save 25% on every Sound Loom until 30/06/2027
Headline: Small box. Proper room.
Body: SoundLoom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹ Now £299.
Price line: £279 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Legal line: © 2027 Loom Acoustics Ltd.
```

**修訂稿**

```text
Top promo banner: Save 25% on Sound Loom when you trade in an eligible wired or Bluetooth speaker by 30 June 2027.
Headline: Small box. Proper room.
Body: Sound Loom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹
Price line: £299 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Footnote: ¹Tested at 50% volume with ANC on. Actual battery life varies by content and settings.
Legal line: © 2027 Loom Acoustics Ltd.
```

標題及分店資料原樣保留。修訂稿補回換購條件、產品名稱中的空格和電池使用時間的註腳，亦修正了同一頁兩個售價互相矛盾的問題。哪些舊揚聲器符合資格，仍須在刊登前確認。詳見[校對紀錄](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md)。

</details>

## 輔助校對工具

撰稿和改稿毋須安裝 Python。如要重複核對同一套要求，可在項目根目錄以 Python 3.10 或以上版本執行以下例子，毋須另裝套件。

<details>
<summary>核對清樣</summary>

把版面上的文案儲存為 `draft.txt`，以下設定儲存為 `proof.json`。先將 `Color Dock` 和 `Annual plans only.` 分兩行寫入文案並執行檢查。刪去第二行再試一次，程式便會指出遺漏的條款。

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

`do_not_translate` 保留指定拼法，`required_terms` 檢查有否漏掉名稱。撇除行首及行末空白後，`proof_lines` 內每項文字須獨立成行，並且只出現一次。[更多設定](.agents/skills/marcom-craft/assets/brand-profile-template.md)

</details>

「Buy 3, save 20%」譯成簡體中文「买两件享八折」。折扣沒算錯，最低購買數量卻由三件變成兩件。

<details>
<summary>核對優惠</summary>

把[逐項比對例子](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts)中的 JSON 儲存為 `facts.json`。將 `Buy 3, save 20%.` 及 `买两件享八折。` 分別儲存為 `source.txt` 及 `draft.txt`，保留句末標點。執行後應會顯示 `minimum_quantity` 不符。

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

程式會核對引文，以及從原稿和譯稿分別摘錄的資料。意思是否準確、條件是否齊全，仍須由編輯確認。如只有 `REVIEW`，即使加上 `--strict`，程式仍會傳回 0。請同時查看 JSON 的 `summary.needs_review`。

</details>

## 評測與限制

在[與 1.2.0 的對照評測](evals/v1.3.0_creative_and_editorial/REPORT.md)中，1.3.0 候選版本在 7 項新任務的創意判斷得分均較高，其中 3 項的事實準確度得分則較低。撰稿及評分由同一模型負責，每項任務只比較兩份文案，每個版本各一份。評測未涵蓋 1.3.1 的優惠核對改動。

刊登前，請由相關負責人核實新增的產品聲稱、當地規定及付印版面。

### 驗證與擴展

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[過往評測](evals/EVAL_REPORT.md) · [跨行業個案](evals/v1.1.0_cross_industry/REPORT.md) · [新增地區語言](docs/ARCHITECTURE.md#adding-a-locale) · [參與貢獻](CONTRIBUTING.md)

## 參考資料

[編輯參考索引](docs/SOURCES_AND_PROVENANCE.md)按範疇列出產品定位、廣告撰寫、計量標準及各地用語的參考資料。

## 版本紀錄

[更新紀錄](CHANGELOG.md)

## 授權條款

[Apache 2.0](LICENSE)

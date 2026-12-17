#!/usr/bin/env python3
"""Unit & CLI regression tests for MarcomCraft deterministic linter (marcom_lint.py)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINTER_PATH = ROOT / ".agents" / "skills" / "marcom-craft" / "scripts" / "marcom_lint.py"

spec = importlib.util.spec_from_file_location("marcom_lint", LINTER_PATH)
assert spec and spec.loader
marcom_lint = importlib.util.module_from_spec(spec)
sys.modules["marcom_lint"] = marcom_lint
spec.loader.exec_module(marcom_lint)


class TestMarcomLint(unittest.TestCase):
    def rule_ids(self, findings):
        return {f.rule_id for f in findings}

    def assertReview(self, findings):
        self.assertTrue(findings)
        self.assertEqual({f.severity for f in findings}, {"REVIEW"}, findings)

    # --- Script character set invariant ---
    def test_simp_and_trad_sets_are_strictly_disjoint_and_allow_shared_chars(self):
        self.assertEqual(marcom_lint.SIMP_ONLY_STRICT & marcom_lint.TRAD_ONLY_STRICT, set())
        # Mathematical codec check: no TRAD_ONLY char may exist in GB2312; no SIMP_ONLY char in Big5 Level-1
        for ch in marcom_lint.TRAD_ONLY_STRICT:
            with self.assertRaises(UnicodeEncodeError, msg=f"'{ch}' exists in GB2312!"):
                ch.encode("gb2312")
        for ch in marcom_lint.SIMP_ONLY_STRICT:
            try:
                b = ch.encode("big5")
                self.assertFalse(0xA4 <= b[0] <= 0xC6, f"'{ch}' is a common Big5 Level-1 Traditional char!")
            except UnicodeEncodeError:
                pass
        self.assertNotIn("辨", marcom_lint.SIMP_ONLY_STRICT)
        self.assertNotIn("辨", marcom_lint.TRAD_ONLY_STRICT)
        self.assertNotIn("屏", marcom_lint.SIMP_ONLY_STRICT)

        # Regression for L-01: 分辨率 in zh-CN, 辨識/屏蔽/屏東/屏障 in zh-TW & zh-HK, plus 抢购礼包 in zh-TW
        self.assertEqual(marcom_lint.lint_text("支持 4K 超高分辨率显示，画面清晰细腻。", "zh-CN"), [])
        self.assertEqual(marcom_lint.lint_text("機身內建 AI 主體辨識與雙麥克風電磁屏蔽設計，屏東門市同步登場。", "zh-TW"), [])
        self.assertEqual(marcom_lint.lint_text("支援人臉辨識及雙咪高峰電磁屏蔽設計。受條款及細則約束。", "zh-HK"), [])
        self.assertIn("SCRIPT-MIX-001", self.rule_ids(marcom_lint.lint_text("立即抢购超值礼包，专享双倍礼遇。", "zh-TW")))

    # --- zh-CN ---
    def test_zh_cn_clean_copy_passes(self):
        text = "整机重量 38 克，采用亲肤透气针织面料，首发限时价 ¥999（官方建议零售价 ¥1299）。第一季度陆续发货，北京—上海高铁直达。"
        findings = marcom_lint.lint_text(text, "zh-CN")
        errors = [f for f in findings if f.severity == "ERROR"]
        self.assertEqual(errors, [])
        self.assertNotIn("LEGAL-CN-001", self.rule_ids(findings))
        self.assertNotIn("PUNC-DASH-001", self.rule_ids(findings))

    def test_zh_cn_catches_corner_quotes_tw_lexicon_and_ad_law(self):
        text = "「新品上市」采用国家级黑科技，默认支持列印伺服器，100%有效根治失眠!"
        findings = marcom_lint.lint_text(text, "zh-CN")
        ids = self.rule_ids(findings)
        self.assertIn("PUNC-QUOTE-002", ids)
        self.assertIn("LEX-CN-001", ids)
        self.assertIn("LEGAL-CN-001", ids)
        self.assertIn("PUNC-HALF-001", ids)

    def test_zh_cn_percentage_range_and_discount_direction(self):
        text = "立省 20-30%，全场高达 7 折！"
        ids = self.rule_ids(marcom_lint.lint_text(text, "zh-CN"))
        self.assertIn("NUM-PCT-001", ids)
        self.assertIn("NUM-DISC-DIR-001", ids)

    # --- zh-TW ---
    def test_zh_tw_clean_copy_passes(self):
        text = "「即時畫布」支援 4K 影片線上預覽，無須下載任何軟體，訂閱 Team 年繳方案享 8 折優惠（適用相關條款）。"
        findings = marcom_lint.lint_text(text, "zh-TW")
        errors = [f for f in findings if f.severity == "ERROR"]
        self.assertEqual(errors, [])

    def test_zh_tw_catches_curved_quotes_and_mainland_hk_drift(self):
        text = "“新品登場”默認支援視頻在線預覽，流動裝置免打印，讓專案快速落地。"
        findings = marcom_lint.lint_text(text, "zh-TW")
        ids = self.rule_ids(findings)
        self.assertIn("PUNC-QUOTE-001", ids)
        self.assertIn("LEX-TW-001", ids)
        self.assertIn("LEX-TW-002", ids)

    # --- zh-HK ---
    def test_zh_hk_formal_vs_colloquial_register(self):
        formal_clean = "「HarbourPay」支援 12 種貨幣免外幣兌換附加費，每個曆月海外簽賬滿 HK$3,000 享高達 3% 現金回贈。受條款及細則約束。"
        self.assertEqual([f for f in marcom_lint.lint_text(formal_clean, "zh-HK", register_mode="formal") if f.severity == "ERROR"], [])

        formal_leak = "呢張卡嘅現金回贈唔使等，即時搞掂，仲有超多着數！受條款及細則約束。"
        self.assertIn("REG-HK-001", self.rule_ids(marcom_lint.lint_text(formal_leak, "zh-HK", register_mode="formal")))

        colloq_findings = marcom_lint.lint_text(formal_leak, "zh-HK", register_mode="colloquial")
        self.assertNotIn("REG-HK-001", self.rule_ids(colloq_findings))

        # Embedded spoken Cantonese dialogue inside quotes in formal zh-HK downgrades to REVIEW (zero ERRORs)
        layered_dialogue = "朋友問：「點解咁快？」我話：「一撳就掂！」HarbourPay 助你輕鬆理財。受條款及細則約束。"
        layered_findings = marcom_lint.lint_text(layered_dialogue, "zh-HK", register_mode="formal")
        self.assertEqual([f for f in layered_findings if f.severity == "ERROR"], [])
        review_tokens = [f.matched_text for f in layered_findings if f.rule_id == "REG-HK-001" and f.severity == "REVIEW"]
        self.assertIn("點解", review_tokens)
        self.assertIn("一撳", review_tokens)

    def test_zh_hk_catches_tw_lexicon_and_missing_tnc(self):
        text = "立即用行動裝置申請，享迎新優惠及 3% 現金回饋！"
        ids = self.rule_ids(marcom_lint.lint_text(text, "zh-HK", register_mode="formal"))
        self.assertIn("LEX-HK-001", ids)
        self.assertIn("LEGAL-HK-001", ids)

    # --- Cross-word substring & bilingual quote regression tests ---
    def test_no_cross_word_substring_false_positives(self):
        # 現在線上 / 在線上 / 潛在線索 / 體內存在 / 落地窗 in zh-TW
        tw_text = "現在線上申請即可直接在線上協作，掌握潛在線索；天然成分在體內存在更久，搭配大片落地窗採光與 “Best Design 2026” 殊榮。"
        self.assertEqual(marcom_lint.lint_text(tw_text, "zh-TW"), [])

        # 办公分享 / 办公分区 / 唯一 ID / 白皮书.pdf in zh-CN
        cn_text = "全新办公分区支持远程办公分享，自动生成唯一 ID，点击下载《2026技术白皮书.pdf》。"
        self.assertEqual(marcom_lint.lint_text(cn_text, "zh-CN"), [])

        # 顯著數據 / 少數位置 / 辦公分店 / 免費試用 in zh-HK formal
        hk_text = "憑藉顯著數據優勢，尖沙咀辦公分店僅餘少數位置，立即開始 14 日免費試用。"
        self.assertEqual(marcom_lint.lint_text(hk_text, "zh-HK", register_mode="formal"), [])

    # --- URL masking regression test (L-02) ---
    def test_url_masking_does_not_swallow_following_chinese_text(self):
        tw_md_link = "請見[官方網站](https://example.com)了解“視頻”與默認打印功能。"
        ids = self.rule_ids(marcom_lint.lint_text(tw_md_link, "zh-TW"))
        self.assertIn("PUNC-QUOTE-001", ids)
        self.assertIn("LEX-TW-001", ids)

        cn_bare_url = "访问 https://example.com，立即体验「国家级」产品!"
        cn_ids = self.rule_ids(marcom_lint.lint_text(cn_bare_url, "zh-CN"))
        self.assertIn("PUNC-QUOTE-002", cn_ids)
        self.assertIn("LEGAL-CN-001", cn_ids)
        self.assertIn("PUNC-HALF-001", cn_ids)

    # --- en-US ---
    def test_en_us_clean_copy_passes(self):
        text = "KestrelTrace maps CPU, memory, and cross-AZ spend in 4/8/16 GB RAM nodes at <1.2% median CPU overhead (April 5, 2026)."
        self.assertEqual(marcom_lint.lint_text(text, "en-US"), [])

    def test_en_us_catches_uk_spelling_ftc_wcag_and_slop(self):
        text = (
            "In today's rapidly evolving landscape, we revolutionizes HVAC to optimise your colour. "
            "World's first 100% green carbon-negative tool guaranteed to cut bills starting 25/04/2026. "
            "Click the green button on the right or click here."
        )
        ids = self.rule_ids(marcom_lint.lint_text(text, "en-US"))
        self.assertIn("SPELL-EN-001", ids)
        self.assertIn("DATE-EN-001", ids)
        self.assertIn("A11Y-EN-001", ids)
        self.assertIn("A11Y-EN-002", ids)
        self.assertIn("LEGAL-US-001", ids)
        self.assertIn("STYLE-SLOP-001", ids)

    # --- en-GB / en-UK alias ---
    def test_en_gb_clean_and_us_drift_and_alias(self):
        clean_gb = "Colour-coded Goal Pots earn 4.15% AER (variable), £3.99/month inc. VAT, cancelled at any time (5 April 2026)."
        self.assertEqual(marcom_lint.lint_text(clean_gb, "en-GB"), [])
        self.assertEqual(marcom_lint.lint_text(clean_gb, "en-UK"), [])

        us_drift = "Optimize your favorite color catalog and cancel canceled trips at the center."
        ids = self.rule_ids(marcom_lint.lint_text(us_drift, "en-GB"))
        self.assertIn("SPELL-GB-001", ids)

    # --- Bilingual discount math & glossary ---
    def test_bilingual_discount_math_decimals_hanzi_and_foldables(self):
        # Standard & Save up to + Hanzi numerals
        self.assertIn(
            "NUM-DISC-001",
            self.rule_ids(marcom_lint.lint_text("年繳方案享二折優惠。", "zh-TW", source_text="Save up to 20% on annual plans.")),
        )
        self.assertNotIn(
            "NUM-DISC-001",
            self.rule_ids(marcom_lint.lint_text("年繳方案享最低 75 折優惠。", "zh-TW", source_text="Save up to 25% through May 15.")),
        )
        # Decimal percentage (12.5% off = 8.75 折) + non-discount 3 折叠手机
        dec_src = "Get 12.5% off flagship foldable phones."
        self.assertEqual(
            marcom_lint.lint_text("购 3 折叠旗舰手机享 8.75 折优惠。", "zh-CN", source_text=dec_src),
            [],
        )

    def test_hanzi_discount_second_digit(self):
        self.assertNotIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("全場八八折。", "zh-TW", source_text="12% off")))
        self.assertIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("全場八八折。", "zh-TW", source_text="20% off")))

    def test_full_discount_and_decimal_mismatch(self):
        self.assertNotIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("全場零折。", "zh-TW", source_text="100% off")))
        self.assertIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("全場一折。", "zh-TW", source_text="100% off")))
        self.assertIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("全場8.7折。", "zh-TW", source_text="12.5% off")))

    def test_distinct_discounts_require_offer_mapping_review(self):
        findings = marcom_lint.lint_text("鞋類七折，包袋八折。", "zh-TW", source_text="Shoes: 20% off. Bags: 30% off.")
        self.assertTrue(any(f.rule_id == "NUM-DISC-MAP-001" and f.severity == "REVIEW" for f in findings))
        self.assertNotIn("NUM-DISC-001", self.rule_ids(findings))

    def test_glossary_word_boundaries_nested_schema_and_masking(self):
        nested_glossary = {
            "brand_name": "KestrelTrace",
            "glossary": {
                "do_not_translate": ["KestrelTrace", "Pro", "AI"],
                "forbidden_variants": ["智能同步"],
            },
        }
        # URLs, emails, and English substrings ('profile', 'production') must NOT trigger GLOSS-CASE-001
        clean = "Visit https://kestreltrace.io or ai@kestreltrace.io to profile production workloads with KestrelTrace Pro and AI."
        self.assertEqual(marcom_lint.lint_text(clean, "en-US", glossary=nested_glossary), [])

        bad = "kestreltrace pro 支援 智能同步 與 `colour` 程式碼設定。 <!-- optimise -->"
        ids = self.rule_ids(marcom_lint.lint_text(bad, "zh-TW", glossary=nested_glossary))
        self.assertIn("GLOSS-CASE-001", ids)
        self.assertIn("GLOSS-FORB-001", ids)

    # --- required_terms & proof_lines dedicated regressions ---
    def test_required_terms_presence_case_masking_and_dnt_interaction(self):
        glossary = {
            "do_not_translate": ["Color Dock"],
            "required_terms": ["Color Dock", "Annual plans"],
        }
        # Present visibly in en-GB: passes both required_terms and UK spelling protection via DNT
        clean = "The Color Dock ships with Annual plans for UK teams."
        self.assertEqual(marcom_lint.lint_text(clean, "en-GB", glossary=glossary), [])

        # Missing or wrong case triggers GLOSS-MISSING-001
        wrong_case = "The color dock ships with annual plans for UK teams."
        findings = marcom_lint.lint_text(wrong_case, "en-GB", glossary=glossary)
        missing = [f.matched_text for f in findings if f.rule_id == "GLOSS-MISSING-001"]
        self.assertEqual(missing, ["Color Dock", "Annual plans"])
        self.assertIn("GLOSS-CASE-001", self.rule_ids(findings))
        # Wrong-cased DNT must not also emit contradictory UK SPELL-GB-001
        self.assertNotIn("SPELL-GB-001", self.rule_ids(findings))

        # Term hidden only inside URL, inline code or HTML comment must NOT satisfy required_terms
        hidden = "Visit https://example.com/Color-Dock or `Color Dock` <!-- Annual plans --> today."
        hidden_missing = [
            f.matched_text
            for f in marcom_lint.lint_text(hidden, "en-GB", glossary=glossary)
            if f.rule_id == "GLOSS-MISSING-001"
        ]
        self.assertEqual(hidden_missing, ["Color Dock", "Annual plans"])

    def test_required_terms_numeric_currency_and_forbidden_variant_boundaries(self):
        # Decimal / currency boundary bypass regressions (C2)
        num_glossary = {"required_terms": ["5%", "15 kW", "$19.00"]}
        bad_nums = "Save 2.5% today on 0.15 kW units at HK$19.00 per month."
        missing = [
            f.matched_text
            for f in marcom_lint.lint_text(bad_nums, "en-US", glossary=num_glossary)
            if f.rule_id == "GLOSS-MISSING-001"
        ]
        self.assertEqual(missing, ["5%", "15 kW", "$19.00"])

        good_nums = "Save 5% today on 15 kW units at $19.00 per month."
        self.assertEqual(marcom_lint.lint_text(good_nums, "en-US", glossary=num_glossary), [])

        # Forbidden variants must enforce word boundaries and be case-insensitive
        forb_glossary = {"forbidden_variants": ["Colour Dock", "Pro", "app"]}
        self.assertEqual(
            marcom_lint.lint_text("Production approach works cleanly.", "en-US", glossary=forb_glossary),
            [],
        )
        forb_hits = [
            f.matched_text
            for f in marcom_lint.lint_text("The colour dock ships now.", "en-US", glossary=forb_glossary)
            if f.rule_id == "GLOSS-FORB-001"
        ]
        self.assertEqual(forb_hits, ["colour dock"])

    def test_proof_lines_exact_once_duplicates_whitespace_and_markers(self):
        glossary = {
            "glossary": {
                "proof_lines": [
                    "Up to 15 kW continuous¹",
                    "¹ Rated at 23 °C ambient.",
                    "© 2027 Sitka Works",
                    "Terms at https://example.com/terms",
                ],
            }
        }
        # Exact single occurrence per line with outer whitespace, CRLF, inline HTML comment, tags, and visible URL passes
        good = (
            "  <p>Up to 15 kW continuous¹</p>  \r\n"
            "¹ Rated at 23 °C ambient.\r\n"
            "\t© 2027 Sitka Works <!-- approved -->\r\n"
            "Terms at https://example.com/terms\r\n"
        )
        self.assertEqual(marcom_lint.lint_text(good, "en-US", glossary=glossary), [])

        # Altered footnote marker fails PROOF-LINE-001
        bad_marker = (
            "Up to 15 kW continuous²\n"
            "¹ Rated at 23 °C ambient.\n"
            "© 2027 Sitka Works\n"
            "Terms at https://example.com/terms\n"
        )
        marker_findings = [
            f for f in marcom_lint.lint_text(bad_marker, "en-US", glossary=glossary)
            if f.rule_id == "PROOF-LINE-001"
        ]
        self.assertEqual(len(marker_findings), 1)
        self.assertEqual(marker_findings[0].matched_text, "Up to 15 kW continuous¹")
        self.assertEqual(marker_findings[0].line, 1)

        # Duplicate approved line fails PROOF-LINE-001 and points to the duplicate occurrence
        dup = (
            "Up to 15 kW continuous¹\n"
            "¹ Rated at 23 °C ambient.\n"
            "© 2027 Sitka Works\n"
            "  © 2027 Sitka Works\n"
            "Terms at https://example.com/terms\n"
        )
        dup_findings = [
            f for f in marcom_lint.lint_text(dup, "en-US", glossary=glossary)
            if f.rule_id == "PROOF-LINE-001"
        ]
        self.assertEqual(len(dup_findings), 1)
        self.assertEqual(dup_findings[0].matched_text, "© 2027 Sitka Works")
        self.assertEqual(dup_findings[0].line, 4)
        self.assertEqual(dup_findings[0].col, 3)

        # Proof line hidden inside HTML comment must NOT pass
        commented = (
            "Up to 15 kW continuous¹\n"
            "<!-- ¹ Rated at 23 °C ambient. -->\n"
            "© 2027 Sitka Works\n"
            "Terms at https://example.com/terms\n"
        )
        comment_ids = [
            f.matched_text
            for f in marcom_lint.lint_text(commented, "en-US", glossary=glossary)
            if f.rule_id == "PROOF-LINE-001"
        ]
        self.assertEqual(comment_ids, ["¹ Rated at 23 °C ambient."])

    def test_invalid_required_terms_and_proof_lines_schema_rejected(self):
        bad_glossaries = [
            {"required_terms": [""]},
            {"required_terms": ["  leading space"]},
            {"required_terms": ["line1\nline2"]},
            {"proof_lines": ["   "]},
            {"proof_lines": ["trailing space "]},
            {"proof_lines": ["line1\nline2"]},
            {"proof_lines": "not-a-list"},
            {"forbidden_variants": ["   "]},
            {"glossary": {"do_not_translate": ["Pulse"]}, "proof_lines": ["© 2027 Sitka Works"]},
            {"glossary": {"proof_line": ["© 2027 Sitka Works"]}},
            {"proof_line": ["© 2027 Sitka Works"]},
        ]
        for bad in bad_glossaries:
            with self.assertRaises(ValueError, msg=f"Expected ValueError for {bad!r}"):
                marcom_lint.lint_text("Sample text.", "en-US", glossary=bad)

        # CLI exits with code 2 on malformed proof_lines JSON without traceback
        with tempfile.TemporaryDirectory() as tmp:
            gpath = Path(tmp) / "bad_glossary.json"
            gpath.write_text(json.dumps({"proof_lines": ["line1\nline2"]}), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(LINTER_PATH), "--locale", "en-US", "--glossary", str(gpath)],
                input="Sample text.",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 2)
            self.assertNotIn("Traceback", res.stderr)

    # --- Cross-industry technical copy regressions ---
    def test_cross_industry_technical_specs_no_false_positives(self):
        # Industrial, chemical/coatings, automotive, life sciences, finance, SaaS copy
        en_industrial = (
            "Available in 5/10/20 kW continuous ratings, 1/5/20 L containers, and 4/8/16 bar manifolds. "
            "Also offered in 5/10/20 mg tablets, 5/10/20 μm films, 10/20/30 dB pads, and 4/8/16-port switches. "
            "Flow meter output reaches 420 N·m at 1,500 rpm; Representative 5.9% APR (variable)."
        )
        self.assertEqual(marcom_lint.lint_text(en_industrial, "en-GB"), [])
        self.assertEqual(marcom_lint.lint_text(en_industrial, "en-US"), [])

        # Chinese technical non-discount compounds (折旧 / 折弯 / 折射 / 折页 / 折线 / 折屏) + lignin/keratin + corporate banking
        cn_tech = "3 折旧周期测算、2 折弯工艺、3 折页手册、2 折线图、3 折屏测试、木质素与角质素配方，对公分账清晰，购机享 8 折优惠。"
        self.assertEqual(marcom_lint.lint_text(cn_tech, "zh-CN", source_text="20% off industrial kit."), [])

        # English discount range (15%–25% off -> 7.5 折 to 8.5 折)
        range_findings = marcom_lint.lint_text("全场享 7.5 折至 8.5 折优惠。", "zh-CN", source_text="15%–25% off all items.")
        self.assertNotIn("NUM-DISC-001", self.rule_ids(range_findings))

        # HK finance/engineering/biotech compounds + 以實際條款為準
        hk_fin_ind = "行內存款利率保留兩個小數位，對公分行同步受理，雙閉環控制維持管內存液 23 °C，以實際條款為準。"
        self.assertEqual(marcom_lint.lint_text(hk_fin_ind, "zh-HK", register_mode="formal"), [])

        # TW biotech/engineering/chemical compounds
        tw_bio_ind = "細胞內存在活性成分，可激活免疫反應；搭配木質素配方與閉環回收製程。"
        self.assertEqual(marcom_lint.lint_text(tw_bio_ind, "zh-TW"), [])

    def test_en_gb_oxford_ize_title_case_date_and_math_angle_brackets(self):
        # Oxford -ize in en-GB is WARN (not hard ERROR); unambiguous US spellings remain ERROR
        ox = marcom_lint.lint_text("Optimize your organization's workflow.", "en-GB")
        self.assertTrue(all(f.severity == "WARNING" and f.rule_id == "SPELL-GB-001" for f in ox))

        # Title Case headline must still hard-ERROR on unambiguous US spelling in en-GB
        tc = marcom_lint.lint_text("Choose Your Color Palette", "en-GB")
        self.assertTrue(any(f.rule_id == "SPELL-GB-001" and f.severity == "ERROR" for f in tc))

        # Ambiguous date 05/04/2026 in en-GB asks for confirmation with BOTH candidate interpretations
        dt = marcom_lint.lint_text("Launch on 05/04/2026.", "en-GB")
        date_f = [f for f in dt if f.rule_id == "DATE-EN-001"]
        self.assertEqual(len(date_f), 1)
        self.assertEqual(date_f[0].severity, "REVIEW")
        self.assertIn("5 April 2026", date_f[0].suggested_fix)
        self.assertIn("4 May 2026", date_f[0].suggested_fix)

        # Math angle brackets must not mask subsequent spelling errors
        math_txt = "Where R<T and colour>grey in US copy."
        self.assertIn("SPELL-EN-001", self.rule_ids(marcom_lint.lint_text(math_txt, "en-US")))

    # --- P0 Regression: Date parsing & formatting without hardcoded dates ---
    def test_date_suggestions_match_actual_date_and_handle_ambiguity_and_invalid_dates(self):
        # Unambiguous US date 12/25/2027 must suggest December 25, 2027 (never hardcoded April 5, 2026)
        us_unambig = [f for f in marcom_lint.lint_text("Sale ends 12/25/2027.", "en-US") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(len(us_unambig), 1)
        self.assertEqual(us_unambig[0].severity, "WARNING")
        self.assertIn("December 25, 2027", us_unambig[0].suggested_fix)
        self.assertNotIn("April 5, 2026", us_unambig[0].suggested_fix)

        # Unambiguous UK date 21/08/2028 must suggest 21 August 2028
        gb_unambig = [f for f in marcom_lint.lint_text("Opens 21/08/2028.", "en-GB") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(len(gb_unambig), 1)
        self.assertEqual(gb_unambig[0].severity, "WARNING")
        self.assertIn("21 August 2028", gb_unambig[0].suggested_fix)
        self.assertNotIn("5 April 2026", gb_unambig[0].suggested_fix)

        # Same-number month/day 05/05/2026 is unambiguous
        same_md = [f for f in marcom_lint.lint_text("Ship date: 05/05/2026.", "en-US") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(same_md[0].severity, "WARNING")
        self.assertIn("May 5, 2026", same_md[0].suggested_fix)

        # Ambiguous date 05/04/2026 in en-US lists May 4 first and April 5 second and requires REVIEW
        us_ambig = [f for f in marcom_lint.lint_text("Launch 05/04/2026.", "en-US") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(us_ambig[0].severity, "REVIEW")
        self.assertIn("May 4, 2026", us_ambig[0].suggested_fix)
        self.assertIn("April 5, 2026", us_ambig[0].suggested_fix)

        # Two-digit year requires REVIEW and does not fabricate a century
        short_yr = [f for f in marcom_lint.lint_text("Launch 25/12/27.", "en-GB") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(short_yr[0].severity, "REVIEW")
        self.assertIn("25 December YYYY", short_yr[0].suggested_fix)

        # Leap year valid vs invalid calendar dates
        leap_ok = [f for f in marcom_lint.lint_text("Event on 29/02/2028.", "en-GB") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(leap_ok[0].severity, "WARNING")
        self.assertIn("29 February 2028", leap_ok[0].suggested_fix)

        invalid_dt = [f for f in marcom_lint.lint_text("Event on 31/02/2026 and 29/02/2026.", "en-GB") if f.rule_id == "DATE-EN-001"]
        self.assertEqual(len(invalid_dt), 2)
        self.assertTrue(all(f.severity == "ERROR" for f in invalid_dt))

    # --- P0 Regression: Bilingual discount completeness, inverted savings %, qualifiers & ranges ---
    def test_bilingual_discount_omission_inverted_pct_qualifier_and_range_endpoints(self):
        # 1. Source has discount, target omits it completely -> NUM-DISC-MISS-001 ERROR
        omitted = marcom_lint.lint_text("年付方案现已全面上线。", "zh-CN", source_text="Save 20% on annual plans.")
        self.assertTrue(any(f.rule_id == "NUM-DISC-MISS-001" and f.severity == "ERROR" for f in omitted))

        # 2. Source is 20% off, target writes 省 80% (inverted savings %) -> NUM-DISC-001 ERROR
        inv_pct = marcom_lint.lint_text("年付方案立省 80%。", "zh-CN", source_text="20% off annual plans.")
        inv_hits = [f for f in inv_pct if f.rule_id == "NUM-DISC-001"]
        self.assertEqual(len(inv_hits), 1)
        self.assertEqual(inv_hits[0].severity, "ERROR")
        self.assertIn("Inverted savings percentage", inv_hits[0].message)

        # Correct Chinese savings percentage (省 20% for 20% off) passes with zero discount errors
        ok_pct = marcom_lint.lint_text("年付方案立省 20%。", "zh-CN", source_text="20% off annual plans.")
        self.assertEqual(ok_pct, [])

        # Idiomatic 50% discount expressions (半价 / 对折 / half price / half off) + idiom/physical-fold guards
        self.assertEqual(marcom_lint.lint_text("新客首月半价体验。", "zh-CN", source_text="50% off your first month."), [])
        self.assertEqual(marcom_lint.lint_text("新客首月对折体验。", "zh-CN", source_text="Half off your first month."), [])
        self.assertIn("NUM-DISC-001", self.rule_ids(marcom_lint.lint_text("新客首月半价体验。", "zh-CN", source_text="20% off your first month.")))
        # Physical folding (可对折收纳) and idioms (一波三折 / 七折八扣) must NOT false-positive as discounts
        self.assertEqual(
            marcom_lint.lint_text("冲锋衣可对折收纳进随身两折卡包，哪怕旅途一波三折，限时依然享八折优惠。", "zh-CN", source_text="20% off jackets."),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text("創業路上就算一波三折，年繳方案依然不打七折八扣，實享八折。", "zh-TW", source_text="20% off annual plans."),
            [],
        )

        # Non-price savings (省电 20%) must NOT satisfy a missing price discount
        non_price = marcom_lint.lint_text("全新空调省电 20%。", "zh-CN", source_text="20% off annual plans.")
        self.assertIn("NUM-DISC-MISS-001", self.rule_ids(non_price))

        # 3. Source says 'Save up to 20%', target drops ceiling qualifier -> NUM-DISC-QUAL-001 ERROR
        dropped_up_to = marcom_lint.lint_text("年付方案享 8 折优惠。", "zh-CN", source_text="Save up to 20% on annual plans.")
        self.assertTrue(any(f.rule_id == "NUM-DISC-QUAL-001" and f.severity == "ERROR" for f in dropped_up_to))

        # Preserving ceiling qualifier via 低至 / 8 折起 / 最高立省 passes
        self.assertEqual(marcom_lint.lint_text("年付方案低至 8 折。", "zh-CN", source_text="Save up to 20% on annual plans."), [])
        self.assertEqual(marcom_lint.lint_text("年付方案 8 折起。", "zh-CN", source_text="Save up to 20% on annual plans."), [])
        self.assertEqual(marcom_lint.lint_text("年付方案最高立省 20%。", "zh-CN", source_text="Save up to 20% on annual plans."), [])

        # 4. Source range 15%–25% off with omitted endpoint -> NUM-DISC-RANGE-001 ERROR
        missing_ep = marcom_lint.lint_text("全场享 7.5 折优惠。", "zh-CN", source_text="15%–25% off all items.")
        self.assertTrue(any(f.rule_id == "NUM-DISC-RANGE-001" and f.severity == "ERROR" for f in missing_ep))

        # Both endpoints present -> passes cleanly without NUM-DISC-RANGE-001 or NUM-DISC-MAP-001
        full_range = marcom_lint.lint_text("全场享 7.5 折至 8.5 折优惠。", "zh-CN", source_text="15%–25% off all items.")
        self.assertEqual(full_range, [])

    # --- P0 Regression: Structured Offer Schema (--offers) deterministic validation ---
    def test_structured_offer_schema_product_mapping_qualifiers_and_conditions(self):
        offers = [
            {"product": "产品 A", "discount_type": "percentage_off", "discount_value": 20},
            {"product": "产品 B", "discount_type": "percentage_off", "discount_value": 30},
        ]
        # Swapped discounts inline -> OFFER-MAP-001 on both products
        swapped_inline = marcom_lint.lint_text("产品 A 享 7 折优惠，产品 B 享 8 折优惠。", "zh-CN", offers=offers)
        map_errs = [f for f in swapped_inline if f.rule_id == "OFFER-MAP-001" and f.severity == "ERROR"]
        self.assertEqual(len(map_errs), 2)

        # Swapped discounts in multi-line card layout -> OFFER-MAP-001 on both products
        swapped_cards = marcom_lint.lint_text("产品 A\n7 折\n\n产品 B\n8 折", "zh-CN", offers=offers)
        card_errs = [f for f in swapped_cards if f.rule_id == "OFFER-MAP-001" and f.severity == "ERROR"]
        self.assertEqual(len(card_errs), 2)

        # Correctly aligned products pass cleanly (including earlier non-discount headline mention!)
        aligned = marcom_lint.lint_text(
            "全新推出产品 A 与产品 B。\n产品 A 享 8 折优惠。\n产品 B 享 7 折优惠。",
            "zh-CN",
            offers=offers,
        )
        self.assertEqual(aligned, [])

        # English structured offer with qualifier, eligibility, plan & conditions
        en_offer = {
            "offers": [
                {
                    "product": "Product A",
                    "discount_type": "percentage_off",
                    "discount_value": 20,
                    "qualifier": "up_to",
                    "eligibility": "new customers",
                    "plan": "annual",
                    "conditions": ["first billing cycle"],
                }
            ]
        }
        bad_en = marcom_lint.lint_text("Product A is 20% off for everyone.", "en-US", offers=en_offer)
        bad_ids = self.rule_ids(bad_en)
        self.assertIn("OFFER-QUAL-001", bad_ids)
        self.assertIn("OFFER-ELIG-001", bad_ids)
        self.assertIn("OFFER-PLAN-001", bad_ids)
        self.assertIn("OFFER-COND-001", bad_ids)

        good_en = marcom_lint.lint_text(
            "New customers save up to 20% on Product A annual plans for the first billing cycle.",
            "en-US",
            offers=en_offer,
        )
        self.assertEqual(good_en, [])

        # Compressed creative ad copy: singular 'New customer' + 'half price' / 'half off'
        half_offer = [{"product": "Starter", "discount_type": "percentage_off", "discount_value": 50, "eligibility": "new customers", "plan": "annual"}]
        self.assertEqual(
            marcom_lint.lint_text("New customer offer: Starter annual plan at half price.", "en-GB", offers=half_offer),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text("New customers: half off Starter annual plans.", "en-US", offers=half_offer),
            [],
        )

        # Amount-off offer check & missing product check
        amt_offers = [
            {"product": "Pro Kit", "discount_type": "amount_off", "discount_value": 50, "currency": "£", "qualifier": "up_to"},
            {"product": "Studio Dock", "discount_type": "fixed_price", "discount_value": 199, "currency": "£"},
        ]
        amt_bad = marcom_lint.lint_text("Pro Kit: £50 off.", "en-GB", offers=amt_offers)
        self.assertIn("OFFER-QUAL-001", self.rule_ids(amt_bad))
        self.assertIn("OFFER-PROD-001", self.rule_ids(amt_bad))

        amt_good = marcom_lint.lint_text("Pro Kit: save up to £50. Studio Dock is £199.", "en-GB", offers=amt_offers)
        self.assertEqual(amt_good, [])

        # Invalid / unknown offer keys rejected
        for bad_offer in (
            [{"discount_type": "percentage_off", "discount_value": 20, "unknown_field": True}],
            [{"discount_type": "bogus", "discount_value": 20}],
            [{"discount_type": "percentage_off", "discount_value": 150}],
            {"unexpected": []},
        ):
            with self.assertRaises(ValueError):
                marcom_lint.lint_text("Sample text.", "en-US", offers=bad_offer)

        # Overlapping SKU prefix names ('Pro' vs 'Pro Max') use longest-match-first without collision
        sku_offers = [
            {"product": "Pro", "discount_type": "percentage_off", "discount_value": 20},
            {"product": "Pro Max", "discount_type": "percentage_off", "discount_value": 30},
        ]
        self.assertEqual(
            marcom_lint.lint_text("Pro Max is 30% off. Pro is 20% off.", "en-US", offers=sku_offers),
            [],
        )
        sku_swapped = marcom_lint.lint_text("Pro Max is 20% off. Pro is 30% off.", "en-US", offers=sku_offers)
        self.assertEqual(len([f for f in sku_swapped if f.rule_id == "OFFER-MAP-001"]), 2)

        # Combining brand_profile.offers with explicit --offers keeps offer indices disjoint
        merged_findings = marcom_lint.lint_text(
            "Pro Max is 30% off. Pro is 20% off.",
            "en-US",
            brand_profile={"offers": [{"product": "Pro", "discount_type": "percentage_off", "discount_value": 20}]},
            offers=[{"product": "Pro Max", "discount_type": "percentage_off", "discount_value": 30}],
        )
        self.assertEqual(merged_findings, [])

    # --- P1 Regression: Brand Profile house_style, --ruleset & guarded --disable-rule ---
    def test_brand_profile_house_style_overrides_and_protected_rule_guards(self):
        # Taiwan brand explicitly adopting Western curved quotation marks in Brand Profile
        tw_profile = {
            "brand_name": "Acme TW",
            "house_style": {"quotation_marks": "curved", "dash_style": "spaced_em"},
        }
        tw_copy = "“即時畫布” — 協助團隊即時協作。"
        self.assertIn("PUNC-QUOTE-001", self.rule_ids(marcom_lint.lint_text(tw_copy, "zh-TW")))
        self.assertEqual(marcom_lint.lint_text(tw_copy, "zh-TW", brand_profile=tw_profile), [])

        # UK brand adopting Oxford -ize verb suffix in Brand Profile
        gb_oxford_profile = {"brand_name": "Oxford Press", "house_style": {"en_gb_verb_suffix": "-ize"}}
        self.assertEqual(
            marcom_lint.lint_text("Optimize your organization's workflow.", "en-GB", brand_profile=gb_oxford_profile),
            [],
        )
        ise_drift = marcom_lint.lint_text("Optimise your organisation's workflow.", "en-GB", brand_profile=gb_oxford_profile)
        self.assertTrue(len(ise_drift) == 2 and all(f.rule_id == "SPELL-GB-001" and f.severity == "WARNING" for f in ise_drift))

        # Non-protected style rule can be disabled via disabled_rules
        self.assertEqual(
            marcom_lint.lint_text("“即時畫布”已上線。", "zh-TW", disabled_rules=["PUNC-QUOTE-001"]),
            [],
        )

        # Protected commercial / legal / proof / glossary / date rules CANNOT be disabled
        for protected_rid in (
            "NUM-DISC-001", "NUM-DISC-DIR-001", "OFFER-MAP-001", "LEGAL-US-001",
            "LEGAL-CN-001", "PROOF-LINE-001", "GLOSS-MISSING-001", "DATE-EN-001",
        ):
            with self.assertRaises(ValueError, msg=f"Protected rule {protected_rid} must not be disableable"):
                marcom_lint.lint_text("Sample.", "en-US", disabled_rules=[protected_rid])
            with self.assertRaises(ValueError, msg=f"Protected rule {protected_rid} must not be disableable in profile"):
                marcom_lint.lint_text("Sample.", "en-US", brand_profile={"disabled_rules": [protected_rid]})

        # Unknown rule ID or unknown house_style key rejected
        with self.assertRaises(ValueError):
            marcom_lint.lint_text("Sample.", "en-US", disabled_rules=["NOT-A-RULE-999"])
        with self.assertRaises(ValueError):
            marcom_lint.lint_text("Sample.", "en-US", brand_profile={"house_style": {"quote_style": "curved"}})

    # --- P1 Regression: 4-tier severity layering & --ruleset strict ---
    def test_layered_severities_and_strict_ruleset_and_tw_engineering_feedback(self):
        # Regional lexicon is WARNING in standard ruleset, promoted to ERROR in strict ruleset
        tw_lex = marcom_lint.lint_text("本軟件提供線上協助。", "zh-TW", ruleset="standard")
        self.assertTrue(any(f.rule_id == "LEX-TW-001" and f.severity == "WARNING" for f in tw_lex))
        self.assertEqual([f for f in tw_lex if f.severity == "ERROR"], [])

        tw_lex_strict = marcom_lint.lint_text("本軟件提供線上協助。", "zh-TW", ruleset="strict")
        self.assertTrue(any(f.rule_id == "LEX-TW-001" and f.severity == "ERROR" for f in tw_lex_strict))

        # Engineering control term '反饋控制' / '負反饋迴路' does not false-positive in zh-TW
        self.assertEqual(marcom_lint.lint_text("系統採用負反饋迴路與反饋控制機制穩定輸出。", "zh-TW"), [])

        # Expression / buzzwords are SUGGESTION in standard ruleset; legal / evidence checks are REVIEW
        cn_layered = marcom_lint.lint_text("通过赋能与抓手打造国家级产品。", "zh-CN", ruleset="standard")
        by_id = {f.rule_id: f.severity for f in cn_layered}
        self.assertEqual(by_id["STYLE-SLOP-001"], "SUGGESTION")
        self.assertEqual(by_id["LEGAL-CN-001"], "REVIEW")

    # --- P1 Regression: Rule-scoped DNT/glossary exemptions & strict unknown-key rejection ---
    def test_dnt_never_masks_commercial_or_legal_checks_and_strict_unknown_glossary_keys(self):
        # DNT protects brand spelling (Color Dock) but MUST NOT hide FTC/CAP/Ad-Law claims!
        en_glossary = {"do_not_translate": ["Color Dock", "100% Green Engine"]}
        en_findings = marcom_lint.lint_text("Color Dock uses the 100% Green Engine.", "en-GB", glossary=en_glossary)
        en_ids = self.rule_ids(en_findings)
        self.assertNotIn("SPELL-GB-001", en_ids)
        self.assertIn("LEGAL-GB-001", en_ids)

        cn_glossary = {"do_not_translate": ["国家级智算平台"]}
        cn_findings = marcom_lint.lint_text("体验国家级智算平台，立省 80%。", "zh-CN", glossary=cn_glossary, source_text="20% off")
        cn_ids = self.rule_ids(cn_findings)
        self.assertIn("LEGAL-CN-001", cn_ids)
        self.assertIn("NUM-DISC-001", cn_ids)

        # Rule-scoped exemptions exempt ONLY the named non-protected rule on the named term
        scoped_glossary = {"rule_exemptions": {"LEX-TW-001": ["激光干涉儀"]}}
        tw_scoped = marcom_lint.lint_text("採用激光干涉儀與軟件，全台第一精度。", "zh-TW", glossary=scoped_glossary)
        tw_lex_hits = [f.matched_text for f in tw_scoped if f.rule_id == "LEX-TW-001"]
        self.assertEqual(tw_lex_hits, ["軟件"])
        self.assertIn("LEGAL-TW-001", self.rule_ids(tw_scoped))

        # Rule exemptions on protected rules are rejected
        with self.assertRaises(ValueError):
            marcom_lint.lint_text("100% green.", "en-US", glossary={"rule_exemptions": {"LEGAL-US-001": ["100% green"]}})

        # ALL unknown top-level glossary keys are rejected (not only a small typo allowlist)
        for bad_g in (
            {"requiredTerms": ["Color Dock"]},
            {"do_not_translat": ["Color Dock"]},
            {"custom_unknown_key": ["foo"]},
            {"glossary": {"do_not_translate": ["Pulse"]}, "unknown_wrapper_key": 123},
        ):
            with self.assertRaises(ValueError, msg=f"Unknown glossary key must be rejected: {bad_g!r}"):
                marcom_lint.lint_text("Sample text.", "en-US", glossary=bad_g)

    # --- CLI exit codes & error handling ---
    def test_cli_exit_codes_and_stdin(self):
        # Clean stdin -> exit 0
        res_ok = subprocess.run(
            [sys.executable, "-B", str(LINTER_PATH), "--locale", "en-US", "--format", "json", "--strict"],
            input="Clean American color copy.",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(res_ok.returncode, 0)
        self.assertTrue(json.loads(res_ok.stdout)["summary"]["pass"])

        # Strict error -> exit 1
        res_err = subprocess.run(
            [sys.executable, "-B", str(LINTER_PATH), "--locale", "en-US", "--format", "text", "--strict"],
            input="British colour copy.",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(res_err.returncode, 1)
        self.assertIn("[FAIL]", res_err.stdout)

        # Missing file -> exit 2 (no Python traceback)
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does_not_exist.md"
            res_missing = subprocess.run(
                [sys.executable, "-B", str(LINTER_PATH), "--locale", "en-US", "--file", str(missing)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_missing.returncode, 2)
            self.assertNotIn("Traceback", res_missing.stderr)

    def test_cli_brand_profile_offers_ruleset_and_disable_rule_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            profile_path = tdir / "profile.json"
            offers_path = tdir / "offers.json"
            profile_path.write_text(
                json.dumps({"brand_name": "TW Brand", "house_style": {"quotation_marks": "curved"}}),
                encoding="utf-8",
            )
            offers_path.write_text(
                json.dumps([
                    {"product": "產品 A", "discount_type": "percentage_off", "discount_value": 20},
                    {"product": "產品 B", "discount_type": "percentage_off", "discount_value": 30},
                ]),
                encoding="utf-8",
            )

            # Brand profile allows curved quotes; swapped offers fail --strict with exit 1
            res_swap = subprocess.run(
                [
                    sys.executable, "-B", str(LINTER_PATH),
                    "--locale", "zh-TW", "--brand-profile", str(profile_path),
                    "--offers", str(offers_path), "--format", "json", "--strict",
                ],
                input="“限時活動”產品 A 享 7 折，產品 B 享 8 折。",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_swap.returncode, 1)
            data = json.loads(res_swap.stdout)
            self.assertEqual(data["summary"]["errors"], 2)
            self.assertTrue(all(f["rule_id"] == "OFFER-MAP-001" for f in data["findings"]))

            # Attempting to disable protected rule via CLI exits with code 2
            res_prot = subprocess.run(
                [
                    sys.executable, "-B", str(LINTER_PATH),
                    "--locale", "en-US", "--disable-rule", "NUM-DISC-001",
                ],
                input="Clean text.",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_prot.returncode, 2)
            self.assertIn("protected", res_prot.stderr.lower())

            # --ruleset strict promotes regional lexicon warning to ERROR (exit 1 under --strict)
            res_strict_rs = subprocess.run(
                [
                    sys.executable, "-B", str(LINTER_PATH),
                    "--locale", "zh-TW", "--ruleset", "strict", "--strict",
                ],
                input="本軟件已更新。",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_strict_rs.returncode, 1)

    # --- Adversarial Fuzz Regressions (F-01 through F-25) ---
    def test_adversarial_discounts_multibuy_non_price_savings_and_compounds(self):
        # F-02: 'half off-road' / 'half off-shoulder' / 'in half off the bat' are NOT price discounts
        self.assertReview(
            marcom_lint.lint_text("半越野，半都市——纯电出发。", "zh-CN", source_text="Half off-road, half city — 100% electric."),
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "The half off-shoulder midi dress is 20% off today.",
                "en-US",
                offers=[{"product": "midi dress", "discount_type": "percentage_off", "discount_value": 20}],
            ),
            [],
        )

        # F-03: Multi-buy (第二件半价 / Buy one, get the second half price) vs unconditional 50% off & 半价票
        self.assertReview(
            marcom_lint.lint_text("同款两件享第二件半价。", "zh-CN", source_text="Buy 2, save 25%."),
        )
        self.assertEqual(
            marcom_lint.lint_text("成人预订享八折优惠，同行儿童可购半价票。", "zh-CN", source_text="Book now for 20% off adult stays."),
            [],
        )
        # Text alone cannot establish equivalence between a conditional and an unconditional benefit.
        self.assertIn(
            "OFFER-REVIEW-001",
            self.rule_ids(marcom_lint.lint_text("全场五折优惠。", "zh-CN", source_text="Buy one, get the second half price.")),
        )
        self.assertIn(
            "OFFER-REVIEW-001",
            self.rule_ids(marcom_lint.lint_text("全场享第二件半价。", "zh-CN", source_text="50% off everything sitewide.")),
        )

        # F-04: Physical/financial 折 compounds (三折手机, 反复对折, 50 折抵, 10 折返跑) & stacked 折上八折
        self.assertEqual(
            marcom_lint.lint_text("选购全新三折手机享八折优惠。", "zh-CN", source_text="20% off the new tri-fold phone."),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text("铰链经受 20 万次反复对折依然平整，首发享 8.5 折。", "zh-CN", source_text="15% off at launch after 200,000 fold tests."),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text("消費滿千享紅利 50 折抵，全館再享 8 折優惠。", "zh-TW", source_text="20% off sitewide, plus 50 points redemption."),
            [],
        )
        self.assertReview(
            marcom_lint.lint_text("全场七折，会员再享折上八折。", "zh-CN", source_text="Save up to 44% on member days."),
        )

        # F-05: Non-price efficiency claims ('save 40% energy', '节省 40% 能耗') are NOT price discounts
        self.assertReview(
            marcom_lint.lint_text("EcoWash 助您最高节水 30%、省电 40%。", "zh-CN", source_text="EcoWash helps you save up to 40% energy and 30% water."),
        )
        self.assertReview(
            marcom_lint.lint_text(
                "Save 40% setup time with Pro — now 20% off.",
                "en-US",
                offers=[{"product": "Pro", "discount_type": "percentage_off", "discount_value": 20}],
            ),
        )
        self.assertReview(
            marcom_lint.lint_text("全新架构节省 40% 能耗，首发订阅享 8 折优惠。", "zh-CN", source_text="New architecture cuts energy use by 40%. Get 20% off subscriptions."),
        )

        # F-18, F-19 & F-25: 最高 X 折 direction error, en-GB --source-file, HTML comment masking in source, and 100% off -> free/免费
        self.assertIn("NUM-DISC-DIR-001", self.rule_ids(marcom_lint.lint_text("全場最高 7 折優惠！", "zh-TW")))
        self.assertIn(
            "NUM-DISC-001",
            self.rule_ids(marcom_lint.lint_text("Colour Dock is 50% off today.", "en-GB", source_text="Save up to 20% on Color Dock.")),
        )
        self.assertEqual(
            marcom_lint.lint_text("订阅年度方案立享 8 折优惠。", "zh-CN", source_text="<!-- Old promo: 30% off -->\nGet 20% off annual plans."),
            [],
        )
        self.assertReview(
            marcom_lint.lint_text("新客首月免费体验。", "zh-CN", source_text="100% off your first month."),
        )
        with self.assertRaises(ValueError):
            marcom_lint.lint_text("Sample.", "en-US", offers=[{"discount_type": "percentage_off", "discount_value": [30, 15]}])

    def test_adversarial_offer_spans_thousands_commas_morphology_and_ordinals(self):
        # F-01 & F-09: Comma-grouped thousands ($1,299 / HK$9,999 / $1,299.99), suffix 元, $1 vs $1,000, and discount-before-product sentences
        self.assertEqual(
            marcom_lint.lint_text(
                "Studio Mac is $1,299 today.",
                "en-US",
                offers=[{"product": "Studio Mac", "discount_type": "fixed_price", "discount_value": 1299, "currency": "$"}],
            ),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "購買 Studio Mac 僅需 HK$9,999。受條款及細則約束。",
                "zh-HK",
                offers=[{"product": "Studio Mac", "discount_type": "fixed_price", "discount_value": 9999, "currency": "HK$"}],
            ),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "Launch price: $1,299.99.",
                "en-US",
                offers=[{"discount_type": "fixed_price", "discount_value": 1299.99, "currency": "$"}],
            ),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "购买 Pro 方案立减 100 元。",
                "zh-CN",
                offers=[{"product": "Pro", "discount_type": "amount_off", "discount_value": 100, "currency": "元"}],
            ),
            [],
        )
        self.assertIn(
            "OFFER-DISC-001",
            self.rule_ids(marcom_lint.lint_text("Get $1,000 off today.", "en-US", offers=[{"discount_type": "amount_off", "discount_value": 1, "currency": "$"}])),
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "立省 20%，尽在产品 A 年度订阅。立省 30%，尽在产品 B 年度订阅。",
                "zh-CN",
                offers=[
                    {"product": "产品 A", "discount_type": "percentage_off", "discount_value": 20},
                    {"product": "产品 B", "discount_type": "percentage_off", "discount_value": 30},
                ],
            ),
            [],
        )
        # F-18: '即日起' must not satisfy starting_at floor check
        self.assertIn(
            "OFFER-QUAL-001",
            self.rule_ids(
                marcom_lint.lint_text(
                    "即日起購買 Pro 方案僅需 NT$999。",
                    "zh-TW",
                    offers=[{"product": "Pro", "discount_type": "fixed_price", "discount_value": 999, "currency": "NT$", "qualifier": "starting_at"}],
                )
            ),
        )

        # F-10: English morphology (-ies/-y, -es, irregulars, short VIPs) & 1st/first ordinal parity on compressed 38-char ad
        self.assertEqual(
            marcom_lint.lint_text(
                "Family offer: 20% off Pro.",
                "en-US",
                offers=[{"product": "Pro", "discount_type": "percentage_off", "discount_value": 20, "eligibility": "families"}],
            ),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text(
                "New customers: 20% off 1st annual plan",
                "en-GB",
                offers=[{
                    "discount_type": "percentage_off",
                    "discount_value": 20,
                    "eligibility": "new customers",
                    "plan": "annual plans",
                    "conditions": ["first annual plan"],
                }],
            ),
            [],
        )

    def test_adversarial_hk_edb_quotes_dates_proof_dnt_and_cjk_boundaries(self):
        # F-06, F-07, F-08: HK EDB 户 (U+6237), 隨着數碼 / 試點樣本, multi-line dialogue quotes, English apostrophes
        hk_clean = "隨着數碼轉型加速，立即開立綜合户口，尊享新客户迎新禮遇；臨床試點樣本已完成檢測。受條款及細則約束。"
        self.assertEqual(marcom_lint.lint_text(hk_clean, "zh-HK", register_mode="formal"), [])
        # 户 (U+6237) remains flagged in zh-TW (MOE standard is 戶 U+6236)
        self.assertIn("SCRIPT-MIX-001", self.rule_ids(marcom_lint.lint_text("立即開立帳戶與新客户禮遇。", "zh-TW")))

        hk_multiline_quote = "客戶陳先生分享：「自從轉用 HarbourPay，\n海外簽賬真係唔使等，一撳就搞掂！」\n受條款及細則約束。"
        hk_mq_findings = marcom_lint.lint_text(hk_multiline_quote, "zh-HK", register_mode="formal")
        self.assertEqual([f for f in hk_mq_findings if f.severity == "ERROR"], [])

        self.assertEqual(marcom_lint.lint_text("春季 Kids’童裝系列全新上市，致敬 ‘90s 復古風潮與 L’Oréal 聯名彩妝。", "zh-TW"), [])
        self.assertIn("PUNC-QUOTE-001", self.rule_ids(marcom_lint.lint_text('"新品登場"支援 4K 預覽。', "zh-TW")))
        self.assertEqual(
            marcom_lint.lint_text("“即時畫布”正式登場。", "zh-TW", brand_profile={"house_style": {"quotation_marks": "double"}}),
            [],
        )

        # F-11: Multi-slash specs, SLAs, mortgages & ratios must NOT false-positive DATE-EN-001
        spec_slashes = "Choose 16/24/32/64 GB RAM, 15/20/30-year fixed mortgages, 20/20/20 plant food, and 24/7/52 support."
        self.assertEqual(marcom_lint.lint_text(spec_slashes, "en-US"), [])

        # F-12: PROOF-LINE-001 must NOT pass tampered inline backticks, must keep line sync across multi-line HTML tags, and handle BOM
        self.assertIn(
            "PROOF-LINE-001",
            self.rule_ids(marcom_lint.lint_text("Up to `999`15 kW continuous¹", "en-US", glossary={"proof_lines": ["Up to 15 kW continuous¹"]})),
        )
        html_dup = "<div\n  class=\"hero\">\nHeadline\n</div>\n© 2027 Sitka Works\n© 2027 Sitka Works\n"
        dup_f = [f for f in marcom_lint.lint_text(html_dup, "en-US", glossary={"proof_lines": ["© 2027 Sitka Works"]}) if f.rule_id == "PROOF-LINE-001"]
        self.assertEqual(len(dup_f), 1)
        self.assertEqual(dup_f[0].line, 6)
        self.assertEqual(marcom_lint.lint_text("\ufeff© 2027 Sitka Works\n", "en-US", glossary={"proof_lines": ["© 2027 Sitka Works"]}), [])

        # F-13, F-14, F-15, F-16, F-17, F-20: DNT hyphens, numeric comma boundary, CJK email/.pdf/pct, <style> masking, lexicon & Ad Law
        self.assertEqual(
            marcom_lint.lint_text("KestrelTrace Pro includes pro-grade analytics billed pro-rata.", "en-US", glossary={"do_not_translate": ["KestrelTrace", "Pro"]}),
            [],
        )
        self.assertIn(
            "GLOSS-MISSING-001",
            self.rule_ids(marcom_lint.lint_text("Delivers up to 1,500 W continuous output.", "en-US", glossary={"required_terms": ["500 W"]})),
        )
        self.assertEqual(
            marcom_lint.lint_text("欢迎联系ai@kestreltrace.io获取企业方案，点击下载2026技术白皮书.pdf文件与设计稿.sketch。", "zh-CN", glossary={"do_not_translate": ["AI", "KestrelTrace"]}),
            [],
        )
        self.assertIn("NUM-PCT-001", self.rule_ids(marcom_lint.lint_text("全场立省25-30%！", "zh-CN")))
        self.assertEqual(
            marcom_lint.lint_text("<style>\n  .hero { color: #111; text-align: center; }\n</style>\n<p>Choose your favourite colour palette.</p>", "en-GB"),
            [],
        )
        self.assertIn("LEGAL-CN-001", self.rule_ids(marcom_lint.lint_text("全网热卖销量第一，第一时间为您闪电发货。", "zh-CN")))
        self.assertEqual(
            marcom_lint.lint_text("運動腕錶內建倒數碼錶，春夏主打印花洋裝不刺激光滑肌膚，嚴選迪化街南北乾貨禮盒，門市配備落地式冷氣。", "zh-TW"),
            [],
        )
        self.assertEqual(
            marcom_lint.lint_text("选购真皮软体沙发与春夏系列印花连衣裙，覆盖高速路网路段。", "zh-CN"),
            [],
        )
        # Proper nouns & SI gray unit
        self.assertEqual([f for f in marcom_lint.lint_text("Watch live from Centre Court at Wimbledon.", "en-US") if f.severity == "ERROR"], [])
        self.assertEqual([f for f in marcom_lint.lint_text("Visit our chambers at Gray's Inn, London, or measure a 2 gray dose.", "en-GB") if f.severity == "ERROR"], [])

    def test_offer_scope_requires_review_without_paired_facts(self):
        # Terms alone cannot tell us what is free or how many purchases qualify.
        for source, target in [
            ("100% off Pro.", "Pro 免费送货，售价 299 元。"),
            ("Up to 100% off Pro for your first month.", "Pro 首月免费。"),
            ("100% off Pro.", "购买 Pro 送免费充电器。"),
            ("50% off everything.", "全场买一送一。"),
            ("25% off everything.", "全场第二件半价。"),
            ("Buy one, get one free.", "全场买一送一。"),
            ("Buy one, get the second at half price.", "同款享第二件半价。"),
            ("Buy 3, save 20%.", "买两件享八折。"),
            ("Buy 2, save 20%.", "买三件享八折。"),
            ("Buy 10, save 20%.", "全场八折。"),
            ("Buy 4, save 20%.", "买四件享八折。"),
            ("Buy 2, save 20%.", "买两件享八折。"),
            ("100% off the first month, then CNY 30 per month.", "首月免费，次月起每月 30 元。"),
            ("100% off the first month, then CNY 30 per month.", "首月免费。次月起每月 30 元。"),
        ]:
            with self.subTest(target=target):
                self.assertReview(marcom_lint.lint_text(target, "zh-CN", source_text=source))
        for target, value, qualifier in [
            ("Pro $299 with free shipping.", 100, "exact"),
            ("Pro is free.", [10, 100], "exact"),
            ("Pro is free.", 100, "up_to"),
            ("Order Pro today and get a free mug.", 100, "exact"),
            ("Get a free Pro today.", 100, "exact"),
            ("Pro is not free.", 100, "exact"),
            ("Shipping is free with Pro.", 100, "exact"),
            ("Pro delivery is free.", 100, "exact"),
            ("Pro is free.", 100, "exact"),
        ]:
            with self.subTest(target=target):
                offer = {"product": "Pro", "discount_type": "percentage_off",
                         "discount_value": value, "qualifier": qualifier}
                self.assertReview(marcom_lint.lint_text(target, "en-US", offers=[offer]))

    def test_pack_counts_do_not_impose_a_purchase_threshold(self):
        offer = {"product": "Pro", "discount_type": "percentage_off", "discount_value": 20}
        for text in ("Pro 三件套享八折。", "Pro 12 件套享八折。"):
            self.assertEqual(marcom_lint.lint_text(text, "zh-CN", offers=[offer]), [])
        self.assertEqual(marcom_lint.lint_text("Pro 两件套八折。", "zh-CN",
                         source_text="20% off the Pro two-piece set."), [])
        results = marcom_lint.lint_text("Pro 享六折，免费送货。", "zh-CN", source_text="20% off Pro.")
        self.assertTrue(any(f.rule_id == "NUM-DISC-001" and f.severity == "ERROR" for f in results))

    def test_paired_fields_detect_semantic_changes(self):
        for field, expected, actual, source, target in [
            ("minimum_quantity", 3, 2, "Buy 3, save 20%.", "买两件享八折。"),
            ("minimum_quantity", 10, 1, "Buy 10, save 20%.", "全场八折。"),
            ("benefit", "product", "shipping", "100% off Pro.", "Pro 免费送货。"),
            ("affirmed", True, False, "Pro is free.", "Pro is not free."),
            ("benefit", "product", "second_item", "50% off.", "第二件半价。"),
            ("discount_percent", [10, 100], 100, "10–100% off.", "免费。"),
            ("qualifier", "up_to", "exact", "Up to 100% off.", "免费。"),
            ("eligibility", "new", "all", "New customers", "所有顾客"),
        ]:
            with self.subTest(field=field):
                pair = {"id": "A", "source": {"evidence": source, field: expected},
                        "target": {"evidence": target, field: actual}}
                hits = marcom_lint.lint_text("标题\n"+target, "zh-CN", source_text=source,
                        offers={"comparisons": [pair]}, glossary={"do_not_translate": [target]})
                errors = [f for f in hits if f.rule_id == "OFFER-FACT-001"]
                self.assertEqual(len(errors), 1)
                self.assertEqual((errors[0].line, errors[0].severity), (2, "ERROR"))
                self.assertIn(field, errors[0].message)

    def test_phase_price_currency_interval_and_unknowns(self):
        source = "首月免费，次月起每月 30 元。"
        target = "First month free. Then CNY 30 per month."
        phases = [{"start_month": i, "price": price, "currency": "CNY", "interval": "month"}
                  for i, price in [(1, 0), (2, 30)]]
        pair = {"id": "A", "source": {"evidence": source, "billing_phases": phases},
                "target": {"evidence": target, "billing_phases": [p.copy() for p in phases]}}
        def run():
            return marcom_lint.lint_text(target, "en-US", source_text=source, offers={"comparisons": [pair]})
        self.assertEqual(run(), [])
        for field, actual in [("start_month", 3), ("price", 30.01), ("interval", "year"), ("currency", "USD")]:
            pair["target"]["billing_phases"][1] = dict(phases[1], **{field: actual})
            self.assertIn(f"billing_phases[2].{field}", run()[0].message)
        pair["target"]["billing_phases"][1] = dict(phases[1], price=None)
        self.assertReview(run())
        pair["target"]["billing_phases"].pop()
        self.assertIn("OFFER-FACT-001", self.rule_ids(run()))
        pair["target"]["billing_phases"] = None
        self.assertReview(run())

    def test_paired_evidence_and_coverage(self):
        a = {"id": "A", "source": {"evidence": "A 20% off", "discount_percent": 20},
             "target": {"evidence": "A 八折", "discount_percent": 20}}
        b = {"id": "B", "source": {"evidence": "B 10% off", "discount_percent": 10},
             "target": {"evidence": "B 九折", "discount_percent": 10}}
        def run(text="A 八折，B 九折。", **kw):
            return marcom_lint.lint_text(text, "zh-CN", source_text="A 20% off. B 10% off.",
                                         offers={"comparisons": [a, b]}, **kw)
        self.assertEqual(run(), [])
        self.assertIn("OFFER-EVIDENCE-001", self.rule_ids(run("A 八折。<!-- B 九折 -->")))
        b["source"]["evidence"] = "B 5% off"
        self.assertIn("OFFER-EVIDENCE-001", self.rule_ids(run()))
        b["source"]["evidence"] = "B 10% off"
        b["source"]["minimum_quantity"] = 4
        self.assertIn("OFFER-FACT-001", self.rule_ids(run()))
        b["target"]["minimum_quantity"] = None
        self.assertReview(run())
        b["source"]["minimum_quantity"] = None
        self.assertReview(run())
        a["target"]["conditions"] = ["new only"]
        self.assertIn("OFFER-FACT-001", self.rule_ids(run()))
        for rule in ("OFFER-FACT-001", "OFFER-EVIDENCE-001", "OFFER-REVIEW-001"):
            with self.assertRaises(ValueError):
                run(disabled_rules=[rule])

    def test_paired_schema_rejects_bad_data(self):
        side = {"evidence": "Ad", "affirmed": True}
        pair = {"id": "A", "source": side, "target": side}
        for invalid in [[], [pair, pair], [{"id": "A"}], [dict(pair, extra=1)]]:
            with self.assertRaises(ValueError):
                marcom_lint.lint_text("Ad", "en-US", source_text="Ad", offers={"comparisons": invalid})
        with self.assertRaises(ValueError):
            marcom_lint.lint_text("Ad", "en-US", offers={"comparisons": [pair]})
        for update in [{"evidence": ""}, {"typo": 1}, {"minimum_quantity": True},
                       {"minimum_quantity": 0}, {"affirmed": "false"}, {"discount_percent": float("nan")},
                       {"discount_percent": 101}, {"discount_percent": [50, 20]}, {"billing_phases": []},
                       {"billing_phases": [{"price": 0}]}, {"conditions": "annual"}]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                marcom_lint.lint_text("Ad", "en-US", source_text="Ad",
                    offers={"comparisons": [dict(pair, target=dict(side, **update))]})

    def test_decimal_amounts_and_incomplete_evidence(self):
        side = {"evidence": "Pro", "price": 1.20, "currency": "USD"}
        pair = {"id": "Pro", "source": side, "target": dict(side, price=1.2)}
        def run():
            return marcom_lint.lint_text("Pro", "en-US", source_text="Pro", offers={"comparisons": [pair]})
        self.assertEqual(run(), [])
        pair["target"]["price"] = 1.21
        self.assertIn("OFFER-FACT-001", self.rule_ids(run()))
        del pair["target"]["currency"]
        with self.assertRaises(ValueError):
            run()

    def test_matching_resource_percentage_needs_review(self):
        self.assertReview(marcom_lint.lint_text("节省 40% 能耗。", "zh-CN", source_text="40% off."))

    def test_comparison_cli_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, data = Path(tmp)/"source", Path(tmp)/"facts"
            src.write_text("Buy 3, save 20%.", encoding="utf-8")
            for quantity, status, review in [(3, 0, False), (None, 0, True), (2, 1, False), (-2, 2, False)]:
                pair = {"id": "A", "source": {"evidence": "Buy 3", "minimum_quantity": 3},
                        "target": {"evidence": "买三件", "minimum_quantity": quantity}}
                data.write_text(json.dumps({"comparisons": [pair]}), encoding="utf-8")
                proc = subprocess.run([sys.executable, "-B", str(LINTER_PATH), "--locale", "zh-CN",
                                       "--source-file", str(src), "--offers", str(data), "--strict"],
                                      input="买三件享八折。", text=True, capture_output=True)
                self.assertEqual(proc.returncode, status, proc.stderr)
                if status != 2:
                    self.assertEqual(json.loads(proc.stdout)["summary"]["needs_review"], review)
                self.assertNotIn("Traceback", proc.stderr)

    def test_product_savings_and_compound_marks(self):
        # 8-9: Product names containing resource nouns ('water bottles', 'memory cards') must NOT be skipped as resource conservation
        self.assertIn(
            "NUM-DISC-MISS-001",
            self.rule_ids(marcom_lint.lint_text("水瓶现已上市。", "zh-CN", source_text="Save 20% on water bottles.")),
        )
        self.assertIn(
            "NUM-DISC-MISS-001",
            self.rule_ids(marcom_lint.lint_text("存储卡现已上市。", "zh-CN", source_text="Save 20% on memory cards.")),
        )

        # 10: Distinctive trademarks in hyphenated compounds ('thunderbolt-compatible') must trigger GLOSS-CASE-001
        self.assertIn(
            "GLOSS-CASE-001",
            self.rule_ids(marcom_lint.lint_text("This dock is thunderbolt-compatible.", "en-US", glossary={"do_not_translate": ["Thunderbolt"]})),
        )

        # 11: Non-English --source-file emits advisory REVIEW rather than silent pass without notice
        non_en_src = marcom_lint.lint_text("Pro is 50% off.", "en-US", source_text="Pro 全场八折。")
        self.assertTrue(any(f.rule_id == "NUM-DISC-MAP-001" and f.severity == "REVIEW" for f in non_en_src))
        self.assertEqual([f for f in non_en_src if f.severity == "ERROR"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)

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
        self.assertTrue(any(f.rule_id == "NUM-DISC-MAP-001" and f.severity == "WARN" for f in findings))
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
        self.assertTrue(all(f.severity == "WARN" and f.rule_id == "SPELL-GB-001" for f in ox))

        # Title Case headline must still hard-ERROR on unambiguous US spelling in en-GB
        tc = marcom_lint.lint_text("Choose Your Color Palette", "en-GB")
        self.assertTrue(any(f.rule_id == "SPELL-GB-001" and f.severity == "ERROR" for f in tc))

        # en-GB date suggestion uses UK day-first format
        dt = marcom_lint.lint_text("Launch on 05/04/2026.", "en-GB")
        self.assertTrue(any(f.rule_id == "DATE-EN-001" and "5 April 2026" in f.suggested_fix for f in dt))

        # Math angle brackets must not mask subsequent spelling errors
        math_txt = "Where R<T and colour>grey in US copy."
        self.assertIn("SPELL-EN-001", self.rule_ids(marcom_lint.lint_text(math_txt, "en-US")))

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


if __name__ == "__main__":
    unittest.main(verbosity=2)

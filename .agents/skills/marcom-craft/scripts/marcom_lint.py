#!/usr/bin/env python3
"""
MarcomCraft Deterministic Linter (marcom_lint.py)
Pure Python 3 stdlib — zero external dependencies.

Performs mechanical, regional, brand-profile, glossary, and commercial offer checks
across en-US, en-GB, zh-CN, zh-HK, and zh-TW:
- Layered severity model: ERROR | WARNING | SUGGESTION | REVIEW
- Locale punctuation, quotation, and Brand Profile house-style overrides (--brand-profile)
- Configurable rulesets (--ruleset standard|strict) and guarded rule disabling (--disable-rule)
- Simplified / Traditional script contamination (strictly disjoint character sets)
- Context-guarded cross-Chinese regional lexical checks
- Hong Kong register-mixing (Track A formal vs Track B colloquial)
- US vs UK spelling consistency (en-US & en-GB, including Oxford -ize house style)
- Unambiguous date parsing & verification without hardcoded date examples
- Discount notation and exact comparison of independently extracted offer facts (--offers)
- Rule-scoped DNT/glossary exemptions (--glossary) that never mask commercial or legal reviews

Advisory by design: outputs structured JSON or concise text so the agent or
editor resolves every finding with full contextual judgment.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable


SUPPORTED_LOCALES = ("en-US", "en-GB", "zh-CN", "zh-HK", "zh-TW")
LOCALE_ALIASES = {"en-UK": "en-GB"}
SUPPORTED_RULESETS = ("standard", "strict")
SEVERITY_ORDER = {"ERROR": 0, "REVIEW": 1, "WARNING": 2, "SUGGESTION": 3}

MONTH_NAMES = (
    "",
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


@dataclass
class Finding:
    rule_id: str
    severity: str  # ERROR | WARNING | SUGGESTION | REVIEW
    line: int
    col: int
    matched_text: str
    standard_ref: str
    message: str
    suggested_fix: str = ""


@dataclass(frozen=True)
class RuleMeta:
    category: str
    default_severity: str
    strict_severity: str
    protected: bool = False  # Protected commercial/accuracy/legal/proof rules cannot be disabled or exempted


RULE_REGISTRY: dict[str, RuleMeta] = {
    # Mechanical & typography rules
    "PUNC-HALF-001": RuleMeta("mechanical", "ERROR", "ERROR"),
    "PUNC-SPACE-001": RuleMeta("style", "WARNING", "WARNING"),
    "PUNC-DASH-001": RuleMeta("style", "WARNING", "WARNING"),
    "PUNC-ELLIP-001": RuleMeta("mechanical", "ERROR", "ERROR"),
    "PUNC-QUOTE-001": RuleMeta("style", "ERROR", "ERROR"),
    "PUNC-QUOTE-002": RuleMeta("style", "ERROR", "ERROR"),
    "SCRIPT-MIX-001": RuleMeta("mechanical", "ERROR", "ERROR"),
    "REG-HK-001": RuleMeta("mechanical", "ERROR", "ERROR"),
    "PRON-ZH-001": RuleMeta("style", "REVIEW", "WARNING"),
    "NUM-SCALE-001": RuleMeta("style", "WARNING", "WARNING"),
    "NUM-PCT-001": RuleMeta("mechanical", "WARNING", "ERROR"),
    # Regional lexicon & orthography rules
    "LEX-CN-001": RuleMeta("regional_lexicon", "WARNING", "ERROR"),
    "LEX-TW-001": RuleMeta("regional_lexicon", "WARNING", "ERROR"),
    "LEX-TW-002": RuleMeta("expression", "SUGGESTION", "WARNING"),
    "LEX-HK-001": RuleMeta("regional_lexicon", "WARNING", "ERROR"),
    "ORTHO-HK-001": RuleMeta("style", "WARNING", "WARNING"),
    # English spelling, accessibility & expression
    "SPELL-EN-001": RuleMeta("spelling", "ERROR", "ERROR"),
    "SPELL-GB-001": RuleMeta("spelling", "ERROR", "ERROR"),
    "A11Y-EN-001": RuleMeta("accessibility", "REVIEW", "WARNING"),
    "A11Y-EN-002": RuleMeta("accessibility", "WARNING", "WARNING"),
    "STYLE-SLOP-001": RuleMeta("expression", "SUGGESTION", "WARNING"),
    # Protected commercial, legal, date, glossary, proof & offer rules
    "DATE-EN-001": RuleMeta("commercial_fact", "REVIEW", "REVIEW", protected=True),
    "LEGAL-CN-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "LEGAL-TW-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "LEGAL-HK-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "LEGAL-US-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "LEGAL-GB-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "GLOSS-MISSING-001": RuleMeta("glossary", "ERROR", "ERROR", protected=True),
    "PROOF-LINE-001": RuleMeta("proof", "ERROR", "ERROR", protected=True),
    "GLOSS-CASE-001": RuleMeta("glossary", "ERROR", "ERROR", protected=True),
    "GLOSS-FORB-001": RuleMeta("glossary", "ERROR", "ERROR", protected=True),
    "NUM-DISC-DIR-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "NUM-DISC-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "NUM-DISC-MISS-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "NUM-DISC-QUAL-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "NUM-DISC-RANGE-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "NUM-DISC-MAP-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "OFFER-FACT-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-EVIDENCE-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-REVIEW-001": RuleMeta("commercial_review", "REVIEW", "REVIEW", protected=True),
    "OFFER-PROD-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-DISC-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-MAP-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-QUAL-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-ELIG-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-PLAN-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
    "OFFER-COND-001": RuleMeta("commercial_fact", "ERROR", "ERROR", protected=True),
}

PROTECTED_RULES = frozenset(rid for rid, meta in RULE_REGISTRY.items() if meta.protected)

# Rules for which do_not_translate spans are automatically exempted (language/surface rules only).
# Commercial accuracy, discount/offer math, legal claim screening, dates, accessibility, and glossary
# checks ALWAYS inspect unmasked prose so locked terms can never bypass claim/offer review.
DNT_EXEMPTIBLE_RULES = frozenset({
    "SPELL-EN-001", "SPELL-GB-001",
    "SCRIPT-MIX-001",
    "LEX-CN-001", "LEX-TW-001", "LEX-TW-002", "LEX-HK-001",
    "ORTHO-HK-001", "REG-HK-001",
    "PUNC-HALF-001", "PUNC-SPACE-001", "PUNC-DASH-001", "PUNC-ELLIP-001",
    "PUNC-QUOTE-001", "PUNC-QUOTE-002",
    "PRON-ZH-001", "NUM-SCALE-001", "STYLE-SLOP-001",
})

# Strictly disjoint Simplified-only vs Traditional-only high-frequency characters.
# Verified against GB2312 (Simplified) and Big5 Level-1 (common Traditional) so dual-script
# characters (e.g. 辨, 屏, 端, 速, 惠, 激, 返) can NEVER false-positive in either direction.
SIMP_ONLY_STRICT = set(
    "这为发体国网软视认账线项优链务内质讯闭赋东们对开进过还给让从无与说时经机现业实产问长动头"
    "购礼赠专双积欢庆码户载设览显录态际证验数导价费车订额满减抢"
)

TRAD_ONLY_STRICT = set(
    "這為發體國網軟視認賬線項優鏈螢務內質訊閉賦東們對開進過還給讓從無與說時經機現業實產問長動頭"
    "購禮贈專雙積歡慶碼戶載設覽顯錄態際證驗數導價費車訂額滿減搶"
)

# Defensive invariant: zero overlap allowed between Simplified-only and Traditional-only sets.
_OVERLAP = SIMP_ONLY_STRICT & TRAD_ONLY_STRICT
if _OVERLAP:
    SIMP_ONLY_STRICT -= _OVERLAP
    TRAD_ONLY_STRICT -= _OVERLAP

# Standard Hong Kong EDB 《常用字字形表》 glyphs that coincide with Simplified codepoints (e.g. 户 U+6237 in 客户/户口)
HK_EDB_SHARED_GLYPHS = frozenset({"户"})


# Cross-locale lexical maps: term -> (suggested, note, optional_regex_override)
LEX_FORBIDDEN_IN_TW: dict[str, tuple[str, str, str | None]] = {
    "軟件": ("軟體", "Mainland/HK term; use 軟體 in zh-TW", None),
    "硬件": ("硬體", "Mainland/HK term; use 硬體 in zh-TW", None),
    "視頻": ("影片", "Mainland term; use 影片 in zh-TW", None),
    "網絡": ("網路", "Mainland/HK term; use 網路 in zh-TW", None),
    "默認": ("預設", "Mainland term; use 預設 in zh-TW", None),
    "打印": ("列印", "Mainland term; use 列印 in zh-TW", r"(?<![主拍擊烙蘇])打印(?![花泥記象度尼])"),
    "服務器": ("伺服器", "Mainland term; use 伺服器 in zh-TW", None),
    "內存": ("記憶體", "Mainland term; use 記憶體 in zh-TW", r"(?<![體倉期國店館場境室庫箱包日年週月行戶缸槽管胞池桶罐卡帳賬腔區車瓶戲台臺])內存(?![在款放儲液水料量壓額貨檔入有滿留證查])"),
    "分辨率": ("解析度", "Mainland term; use 解析度 in zh-TW", None),
    "解像度": ("解析度", "Hong Kong term; use 解析度 in zh-TW", None),
    "激光": ("雷射", "Mainland/HK term; use 雷射 in zh-TW", r"(?<!刺)激光"),
    "短信": ("簡訊", "Mainland term; use 簡訊 in zh-TW", None),
    "短訊": ("簡訊", "Hong Kong term; use 簡訊 in zh-TW", None),
    "二維碼": ("QR Code / 行動條碼", "Mainland/HK term; use QR Code in zh-TW", None),
    "激活": ("啟用", "Mainland term; use 啟用 in zh-TW", r"(?<![胞因酶免光熱])激活(?![酶免細抗膠蛋受離酵分炭碳原])"),
    "智能手機": ("智慧型手機", "Mainland/HK term; use 智慧型手機 in zh-TW", None),
    "人工智能": ("人工智慧 / AI", "Mainland/HK term; use 人工智慧 or AI in zh-TW", None),
    "博客": ("部落格", "Mainland term; use 部落格 in zh-TW", None),
    "網誌": ("部落格", "Hong Kong term; use 部落格 in zh-TW", None),
    "流動裝置": ("行動裝置", "Hong Kong term; use 行動裝置 in zh-TW", None),
    "流動應用程式": ("行動應用程式", "Hong Kong term; use 行動應用程式 in zh-TW", None),
    "質素": ("品質", "Hong Kong term; use 品質 in zh-TW", r"(?<![木角膠脂蛋鐵礦])質素"),
    "現金回贈": ("現金回饋", "Hong Kong term; use 現金回饋 in zh-TW", None),
    "返現": ("現金回饋", "Mainland term; use 現金回饋 in zh-TW", None),
    "賦能": ("協助 / 強化", "Mainland corporate buzzword; avoid in zh-TW", None),
    "抓手": ("切入點 / 關鍵", "Mainland corporate buzzword; avoid in zh-TW", None),
    "閉環": ("完整流程", "Mainland corporate buzzword; avoid in zh-TW", r"(?<![雙双])閉環(?![控制回收製程系統供應鏈循環])"),
    "乾貨": ("實用重點", "Mainland internet slang; avoid in zh-TW", r"(?<![南北年節海味香菇鮑參迪化街選購嚴選])乾貨(?![禮盒禮籃倉儲行鋪舖店街批發])"),
    "厘米": ("公分", "Mainland/HK unit; use 公分 in zh-TW", None),
    "屏幕": ("螢幕", "Mainland term; use 螢幕 in zh-TW", None),
    "鏈接": ("連結", "Mainland term; use 連結 in zh-TW", None),
    "在線": ("線上", "Mainland term; use 線上 in zh-TW", r"(?<!現)在線(?![上下條性索路圈])"),
    "反饋": ("回饋", "Mainland term; prefer 回饋 in zh-TW (engineering control terms exempted)", r"(?<![正負负])反饋(?![控制迴路回路系統機制增益])"),
    "數碼": ("數位", "Hong Kong term; use 數位 in zh-TW", r"(?<![倒亂尾參點頁字雙單倍悉])數碼(?![錶表管])"),
    "條款及細則": ("條款與細則 / 相關條款", "Hong Kong legal conjunction 及; prefer 條款與細則 in zh-TW", None),
}

LEX_FORBIDDEN_IN_HK: dict[str, tuple[str, str, str | None]] = {
    "行動裝置": ("流動裝置", "Taiwan term; use 流動裝置 in zh-HK", None),
    "行動應用程式": ("流動應用程式", "Taiwan term; use 流動應用程式 in zh-HK", None),
    "專案": ("項目", "Taiwan term; use 項目 in zh-HK", None),
    "部落格": ("網誌", "Taiwan term; use 網誌 in zh-HK", None),
    "簡訊": ("短訊", "Taiwan term; use 短訊 in zh-HK", None),
    "智慧型手機": ("智能手機", "Taiwan term; use 智能手機 in zh-HK", None),
    "CP值": ("性價比", "Taiwan expression; avoid in zh-HK", None),
    "公分": ("厘米", "Taiwan unit; use 厘米 in zh-HK", r"(?<![辦老不充主外按論對])公分"),
    "公尺": ("米", "Taiwan unit; use 米 in zh-HK", r"(?<![辦老不充主外按論])公尺"),
    "解析度": ("解像度", "Taiwan term; use 解像度 in zh-HK", None),
    "數位": ("數碼", "Taiwan term; use 數碼 in zh-HK", r"(?<![少多倒第幾小參指係總半全匯聚邀請聯同])數位(?![名廚大師專家嘉賓學者得主代表成員星級])"),
    "軟體": ("軟件", "Taiwan term; use 軟件 in zh-HK", None),
    "硬體": ("硬件", "Taiwan term; use 硬件 in zh-HK", None),
    "網路": ("網絡", "Taiwan term; use 網絡 in zh-HK", None),
    "視頻": ("影片", "Mainland term; use 影片 in zh-HK", None),
    "默認": ("預設", "Mainland term; use 預設 in zh-HK", None),
    "打印": ("列印", "Mainland term; use 列印 in zh-HK", r"(?<![主拍擊烙蘇])打印(?![花泥記象度尼])"),
    "服務器": ("伺服器", "Mainland term; use 伺服器 in zh-HK", None),
    "內存": ("記憶體", "Mainland term; use 記憶體 in zh-HK", r"(?<![體倉期國店館場境室庫箱包日年週月行戶缸槽管胞池桶罐卡帳賬腔區車瓶戲台臺])內存(?![在款放儲液水料量壓額貨檔入有滿留證查])"),
    "分辨率": ("解像度", "Mainland term; use 解像度 in zh-HK", None),
    "短信": ("短訊", "Mainland term; use 短訊 in zh-HK", None),
    "激活": ("啟用", "Mainland term; use 啟用 in zh-HK", r"(?<![胞因酶免光熱])激活(?![酶免細抗膠蛋受離酵分炭碳原])"),
    "返現": ("現金回贈", "Mainland term; use 現金回贈 in zh-HK", None),
    "現金回饋": ("現金回贈", "Taiwan term; use 現金回贈 in zh-HK", None),
    "賦能": ("支援 / 協助", "Mainland buzzword; avoid in zh-HK", None),
    "抓手": ("關鍵", "Mainland buzzword; avoid in zh-HK", None),
    "閉環": ("完整流程", "Mainland buzzword; avoid in zh-HK", r"(?<![雙双])閉環(?![控制回收製程系統供應鏈循環])"),
    "乾貨": ("實用重點", "Mainland slang; avoid in zh-HK", r"(?<![南北年節海味香菇鮑參選購精選])乾貨(?![禮盒禮籃倉儲行鋪舖店街批發])"),
    "鏈接": ("連結", "Mainland term; use 連結 in zh-HK", None),
    "在線": ("網上", "Mainland term; use 網上 in zh-HK", r"(?<!現)在線(?![上下條性索路圈])"),
    "屏幕": ("熒幕 / 螢幕", "Mainland term; use 熒幕 or 螢幕 in zh-HK", None),
    "本機記憶體": ("裝置記憶體 / 本地記憶體", "Taiwan-leaning phrasing; prefer 裝置記憶體 in zh-HK", None),
}

LEX_FORBIDDEN_IN_CN: dict[str, tuple[str, str, str | None]] = {
    "软体": ("软件", "Taiwan term; use 软件 in zh-CN", r"软体(?![家具床椅沙发機器人机器人动物動物雕塑])"),
    "硬体": ("硬件", "Taiwan term; use 硬件 in zh-CN", None),
    "网路": ("网络", "Taiwan term; use 网络 in zh-CN", r"(?<!路)网路(?![段线口桥])"),
    "伺服器": ("服务器", "HK/TW term; use 服务器 in zh-CN", None),
    "记忆体": ("内存", "HK/TW term; use 内存 in zh-CN", None),
    "列印": ("打印", "HK/TW term; use 打印 in zh-CN", r"(?<!系)列印(?![花象记])"),
    "流动装置": ("移动设备", "HK term; use 移动设备 in zh-CN", None),
    "行动装置": ("移动设备", "TW term; use 移动设备 in zh-CN", None),
    "质素": ("质量 / 品质", "HK term; use 质量 or 品质 in zh-CN", r"(?<![木角胶脂蛋铁矿])质素"),
    "部落格": ("博客", "TW term; use 博客 in zh-CN", None),
    "网志": ("博客", "HK term; use 博客 in zh-CN", None),
    "简讯": ("短信", "TW term; use 短信 in zh-CN", None),
    "短讯": ("短信", "HK term; use 短信 in zh-CN", None),
    "解像度": ("分辨率", "HK term; use 分辨率 in zh-CN", None),
    "解析度": ("分辨率", "TW term; use 分辨率 in zh-CN", None),
    "现金回赠": ("返现", "HK term; use 返现 in zh-CN", None),
    "现金回馈": ("返现", "TW term; use 返现 in zh-CN", None),
    "CP值": ("性价比", "TW expression; use 性价比 in zh-CN", None),
    "公分": ("厘米", "TW unit; use 厘米 in zh-CN", r"(?<![办辦老不充主外按论对對])公分"),
    "公尺": ("米", "TW unit; use 米 in zh-CN", r"(?<![办辦老不充主外按论])公尺"),
    "条款及细则": ("条款和条件 / 使用条款", "HK phrasing; use 使用条款 or 活动规则 in zh-CN", None),
}

HK_CANTONESE_PATTERNS: list[tuple[str, str]] = [
    ("嘅", r"嘅"),
    ("喺", r"喺"),
    ("唔使", r"唔使"),
    ("唔係", r"唔(?:係|會|好|止|單止|知|同|洗|駛|該)"),
    ("冇", r"冇"),
    ("啲", r"啲"),
    ("咗", r"咗"),
    ("仲有", r"仲有"),
    ("搞掂", r"搞掂"),
    ("勁抵", r"勁抵"),
    ("着數", r"(?<![顯原名專看隨帶憑沿連隔向握靠伴執沉編合論譯])(?:着|著)數(?![碼據字量值十百千萬億年月週日天次位個項倍])"),
    ("畀你", r"畀你"),
    ("點樣", r"(?<![試重焦節站網斑圓波單糕茶甜鐘極端起終據視亮缺優特賣論觀])點樣(?![本品式板張貌態])"),
    ("點解", r"點解"),
    ("咁", r"咁(?=[快好抵多易方便正筍平貴大細耐遠近])"),
    ("呢個", r"呢(?:個|張|款|間|次|度|啲|班)"),
    ("邊個", r"邊(?:個|度|間|款)"),
    ("一撳", r"一撳"),
]

HK_EDB_ORTHO_WARNS = [
    ("裡", "裏", "HK EDB prefers 裏 over TW 裡"),
    ("衛", "衞", "HK EDB prefers 衞 over TW 衛"),
    ("隨著", "隨着", "HK EDB prefers aspect 着 (隨着)"),
    ("看著", "看着", "HK EDB prefers aspect 着 (看着)"),
    ("帶著", "帶着", "HK EDB prefers aspect 着 (帶着)"),
    ("用得著", "用得着", "HK EDB prefers aspect 着 (用得着)"),
]

UK_SPELLINGS_IN_US = {
    "colour": "color",
    "colours": "colors",
    "optimise": "optimize",
    "optimised": "optimized",
    "optimising": "optimizing",
    "organisation": "organization",
    "organisations": "organizations",
    "centre": "center",
    "centres": "centers",
    "behaviour": "behavior",
    "behaviours": "behaviors",
    "catalogue": "catalog",
    "catalogues": "catalogs",
    "cheque": "check",
    "cheques": "checks",
    "whilst": "while",
    "programme": "program",
    "programmes": "programs",
    "favour": "favor",
    "favours": "favors",
    "favourite": "favorite",
    "favourites": "favorites",
    "realise": "realize",
    "realised": "realized",
    "analyse": "analyze",
    "customise": "customize",
    "authorised": "authorized",
    "litre": "liter",
    "litres": "liters",
    "aluminium": "aluminum",
    "enrolment": "enrollment",
    "fulfil": "fulfill",
    "defence": "defense",
    "offence": "offense",
    "travelling": "traveling",
    "cancelled": "canceled",
}

# Secondary variants accepted in US dictionaries (emit WARNING rather than hard ERROR in en-US)
US_SECONDARY_SPELLING_WARNS = frozenset({"cancelled", "travelling"})

US_SPELLINGS_IN_GB = {
    "color": "colour",
    "colors": "colours",
    "center": "centre",
    "centers": "centres",
    "behavior": "behaviour",
    "behaviors": "behaviours",
    "catalog": "catalogue",
    "catalogs": "catalogues",
    "favor": "favour",
    "favors": "favours",
    "favorite": "favourite",
    "favorites": "favourites",
    "analyze": "analyse",
    "canceled": "cancelled",
    "traveler": "traveller",
    "travelers": "travellers",
    "gray": "grey",
    "liter": "litre",
    "liters": "litres",
    "aluminum": "aluminium",
    "enrollment": "enrolment",
    "fulfill": "fulfil",
    "defense": "defence",
    "offense": "offence",
    "traveling": "travelling",
}

# Valid under Oxford (-ize) UK house style; emit advisory WARNING unless brand profile selects -ize.
OXFORD_IZE_IN_GB = {
    "optimize": "optimise",
    "optimized": "optimised",
    "optimizing": "optimising",
    "organization": "organisation",
    "organizations": "organisations",
    "realize": "realise",
    "realized": "realised",
    "customize": "customise",
    "authorized": "authorised",
}
OXFORD_ISE_IN_GB = {v: k for k, v in OXFORD_IZE_IN_GB.items()}

HTML_TAG_NAMES = (
    "a|abbr|article|aside|b|blockquote|br|button|caption|code|dd|div|dl|dt|em|"
    "figcaption|figure|footer|form|h[1-6]|head|header|hr|html|i|iframe|img|input|"
    "label|li|link|main|mark|meta|nav|ol|option|p|pre|s|script|section|select|"
    "small|span|strong|style|sub|sup|svg|table|tbody|td|textarea|tfoot|th|thead|"
    "title|tr|u|ul"
)
HTML_TAG_RE = re.compile(rf"</?(?:{HTML_TAG_NAMES})(?:\s+[^>]*?)?/?>", re.I)
HTML_BLOCK_TAG_RE = re.compile(r"<(script|style)\b[^>]*>[\s\S]*?</\1\s*>", re.I)

ALLOWED_GLOSSARY_KEYS = frozenset({
    "do_not_translate", "forbidden_variants", "required_terms", "proof_lines", "rule_exemptions",
})
ALLOWED_HOUSE_STYLE_KEYS = frozenset({
    "headline_terminal_stop",
    "quotation_marks",
    "dash_style",
    "en_gb_verb_suffix",
    "four_digit_grouping",
    "cjk_parentheses",
    "cjk_latin_spacing",
    "compact_unit_spacing",
    "footnote_marker_sequence",
    "footnote_marker_placement",
    "feature_name_delimiters",
})
ALLOWED_PROFILE_TOP_KEYS = frozenset({
    "brand_name",
    "speaker",
    "audience_and_next_action",
    "placement_and_lifetime",
    "voice_samples",
    "voice_moves_to_keep",
    "house_style",
    "glossary",
    "offers",
    "disabled_rules",
    "rule_exemptions",
    "claims",
    "terms",
    "proof",
    "locale",
    "notes",
})
ALLOWED_OFFER_KEYS = frozenset({
    "product",
    "discount_type",
    "discount_value",
    "currency",
    "qualifier",
    "eligibility",
    "plan",
    "conditions",
})
ALLOWED_OFFER_DISCOUNT_TYPES = frozenset({"percentage_off", "amount_off", "fixed_price", "zhe"})
ALLOWED_OFFER_QUALIFIERS = frozenset({"exact", "up_to", "from", "starting_at"})

QUOTATION_STYLE_ALIASES = {
    "curved": "curved",
    "western_curved": "curved",
    "western": "curved",
    "“”": "curved",
    "corner": "corner",
    "cjk_corner": "corner",
    "「」": "corner",
    "single": "single",
    "double": "double",
    "": "",
}
VERB_SUFFIX_ALIASES = {
    "-ise": "-ise",
    "ise": "-ise",
    "-ize": "-ize",
    "ize": "-ize",
    "oxford": "-ize",
    "": "",
}
DASH_STYLE_ALIASES = {
    "spaced_em": "spaced_em",
    "spaced_em_dash": "spaced_em",
    "closed_em": "closed_em",
    "spaced_en": "spaced_en",
    "double_em": "double_em",
    "": "",
}
CJK_PAREN_ALIASES = {
    "full-width": "full-width",
    "fullwidth": "full-width",
    "（）": "full-width",
    "ascii": "ascii",
    "half-width": "ascii",
    "()": "ascii",
    "": "",
}

LEGAL_CN_WATCHLIST = [
    "国家级", "最高级", "最佳", "顶级", "极品", "极致", "绝无仅有",
    "史上最", "全网最", "100%有效", "根治", "包治", "药到病除",
]
LEGAL_CN_CONDITIONAL = [
    (
        "第一",
        (
            "第一季度", "第一时间", "第一步", "第一代", "第一次", "第一年", "第一阶段",
            "第一批", "第一线", "第一视角", "第一人称", "第一眼", "第一口", "第一杯",
            "第一天", "第一周", "第一页", "第一站", "第一幕", "第一课", "第一层",
        ),
    ),
    ("唯一", ("唯一标识", "唯一ID", "唯一 ID", "唯一识别码", "唯一性")),
]

LEGAL_TW_WATCHLIST = [
    "全台第一", "業界最強", "最有效", "100%保證", "根治", "療效", "治癒",
]

LEGAL_US_WATCHLIST = [
    (r"\b100%\s+(?:green|eco-friendly|sustainable|secure|guaranteed)\b", "FTC Green Guides / §5 substantiation"),
    (r"\bcarbon[- ]negative\b", "FTC Green Guides (16 CFR 260) — verify direct lifecycle basis, not separate customer offsets"),
    (r"\bworld'?s\s+first\b", "FTC §5 — priority superlative requires exhaustive competitive substantiation"),
    (r"\bguaranteed\s+to\s+(?:cut|save|reduce|slash|eliminate)\b", "FTC §5 — express performance warranty requires robust universal proof"),
    (r"\bzero[- ]overhead\b", "Factual accuracy — verify literal 0% resource consumption"),
]

EN_SLOP_PHRASES = [
    "in today's fast-paced",
    "in today's rapidly evolving",
    "unlock the power of",
    "game-changing",
    "cutting-edge",
    "revolutionize",
    "revolutionizes",
    "delve into",
    "tapestry of",
    "elevate your",
    "seamless synergy",
    "thrilled and humbled",
]

CN_SLOP_PHRASES = [
    "赋能", "抓手", "闭环", "全链路", "颗粒度", "心智", "匠心巨献", "重磅来袭", "颠覆行业",
]

HANZI_DIGITS = {
    "零": 0, "〇": 0, "一": 1, "二": 2, "兩": 2, "两": 2, "三": 3, "四": 4,
    "五": 5, "六": 6, "七": 7, "八": 8, "九": 9,
}

ZHE_NON_DISCOUNT_SUFFIX = (
    r"(?![叠疊合算舊旧扣價价頁页線线弯彎射损損断斷屏伞傘臂肱门門角痕边邊梯抵讓让現现返兌兑機机床垫墊鍵键椅桌櫃柜式款折]"
    r"|八扣|[钱錢]包|卡包|皮[夹夾]|(?:晴雨|防[晒曬]|自[动動]|胶[囊]|膠囊|太[阳陽])[伞傘]|手[机機]|蓝?牙?键|藍?牙?鍵)"
)
ZH_ZHE_CEILING_RE = re.compile(r"(?:低至|最低|可低至|享低至)")
ZH_PCT_CEILING_RE = re.compile(r"(?:低至|最低|最高|至多|最多|高達|高达|可低至|享低至)")
EN_CEILING_RE = re.compile(r"\bup\s+to\b", re.I)
ZH_FLOOR_RE = re.compile(r"(?:低至|最低)")
EN_FLOOR_RE = re.compile(r"\b(?:from|starting\s+at|as\s+low\s+as)\b", re.I)
COMMON_LOWER_HYPHEN_PREFIX_RE = re.compile(
    r"^(?:pro-(?:rata|bono|grade|level|active|forma|tem|life|choice)"
    r"|air-(?:cooled|dried|tight|borne|conditioned|conditioning)"
    r"|one-(?:way|time|off|step|stop|click|size|sided|piece|to-one)"
    r"|cloud-(?:native|based|first|hosted)"
    r"|edge-(?:case|cases|to-edge)"
    r"|plus-(?:size|sized|one)"
    r"|max-(?:width|height|length)"
    r"|mini-(?:jack|series|van|bar))\b"
)
COMMON_LOWER_HYPHEN_SUFFIX_WORDS = frozenset({"one", "air", "pro", "free", "in", "on", "up"})


def _blank_span(chars: list[str], start: int, end: int) -> None:
    for i in range(start, end):
        if chars[i] != "\n":
            chars[i] = "\x00"


def _dnt_pattern(term: str) -> str:
    esc = re.escape(term)
    if re.match(r"^[0-9]", term):
        esc = r"(?<![A-Za-z0-9_.\u00C0-\u024F-]|(?<=\d),)" + esc
    elif re.match(r"^[A-Za-z_\u00C0-\u024F]", term):
        esc = r"(?<![A-Za-z0-9_\u00C0-\u024F])" + esc
    elif re.match(r"^[$£€¥]", term):
        esc = r"(?<![A-Za-z\u00C0-\u024F])" + esc
    if re.search(r"[0-9]$", term):
        esc = esc + r"(?![A-Za-z0-9_\u00C0-\u024F]|\.\d|,\d)"
    elif re.search(r"[A-Za-z_\u00C0-\u024F]$", term):
        esc = esc + r"(?![A-Za-z0-9_\u00C0-\u024F])"
    return esc


def _mask_terms(base_text: str, terms: Iterable[str]) -> str:
    term_list = [t for t in terms if isinstance(t, str) and t]
    if not term_list:
        return base_text
    chars = list(base_text)
    for term in term_list:
        pat = _dnt_pattern(term)
        for m in re.finditer(pat, base_text, re.I):
            _blank_span(chars, m.start(), m.end())
    return "".join(chars)


def mask_protected_spans(text: str, dnt_terms: Iterable[str] = ()) -> tuple[str, str]:
    """Replace fenced code, inline code, HTML comments/tags, URLs, and emails with \\x00
    while preserving exact line/column offsets. Returns (masked_without_dnt, masked_with_dnt).
    Note: masked_with_dnt is applied ONLY to DNT_EXEMPTIBLE_RULES, never to commercial/legal checks."""
    chars = list(text)

    # Fenced code blocks
    for m in re.finditer(r"```[\s\S]*?```", text):
        _blank_span(chars, m.start(), m.end())
    # HTML comments
    for m in re.finditer(r"<!--[\s\S]*?-->", text):
        _blank_span(chars, m.start(), m.end())
    # Inline code
    for m in re.finditer(r"`[^`\n]+`", text):
        _blank_span(chars, m.start(), m.end())
    # Embedded <script> and <style> blocks
    for m in HTML_BLOCK_TAG_RE.finditer(text):
        _blank_span(chars, m.start(), m.end())
    # ASCII URLs (never consume following CJK characters or unmatched Markdown closing parens)
    for m in re.finditer(r"https?://[A-Za-z0-9._~:/?#\[\]@!$&'*+,;=%-]+", text):
        end = m.end()
        while end > m.start() and text[end - 1] in ".,;:!?)":
            if text[end - 1] == ")" and text[m.start():end - 1].count("(") > text[m.start():end - 1].count(")"):
                break
            end -= 1
        _blank_span(chars, m.start(), end)
    # Emails (use explicit ASCII boundaries so adjacent CJK Hanzi never block matching)
    for m in re.finditer(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9_-])", text):
        _blank_span(chars, m.start(), m.end())
    # Real HTML opening/closing tags only (avoid masking math/template expressions like R<T and colour>grey)
    for m in HTML_TAG_RE.finditer(text):
        _blank_span(chars, m.start(), m.end())

    masked_without_dnt = "".join(chars)
    masked_with_dnt = _mask_terms(masked_without_dnt, dnt_terms)
    return masked_without_dnt, masked_with_dnt


def _strip_proof_invisible_spans(text: str) -> str:
    """Remove fenced code, HTML comments, script/style blocks, and HTML tags while keeping
    newlines, visible inline-code text, and visible URLs/emails intact for exact-line proof matching."""
    def keep_newlines(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    cleaned = re.sub(r"```[\s\S]*?```", keep_newlines, text)
    cleaned = re.sub(r"<!--[\s\S]*?-->", keep_newlines, cleaned)
    cleaned = HTML_BLOCK_TAG_RE.sub(keep_newlines, cleaned)
    cleaned = re.sub(r"`([^`\n]+)`", r"\1", cleaned)
    cleaned = HTML_TAG_RE.sub(keep_newlines, cleaned)
    return cleaned


def _mask_english_apostrophes(text: str) -> str:
    """Replace English contractions/possessives/decade apostrophes (L’Oréal, Kids’, ’90s) with spaces
    so CJK quotation scanners never mispair an apostrophe as a quotation mark."""
    s = re.sub(r"(?<=[A-Za-z0-9])[’'](?=[A-Za-z0-9])", " ", text)
    s = re.sub(r"(?<=[A-Za-z][sS])[’'](?=[\u4e00-\u9fff\s,.;:!?)]|$)", " ", s)
    s = re.sub(r"(?<![A-Za-z0-9])[‘’'](?=\d{2}s\b)", " ", s)
    return s


def _find_balanced_quote_spans(text: str) -> list[tuple[int, int, str, str]]:
    """Return (start, end, opener, inner_text) for balanced quote pairs within paragraphs,
    handling nested quotes and resetting cleanly on unclosed openers or blank lines."""
    clean = _mask_english_apostrophes(text)
    pairs = {"「": "」", "『": "』", "“": "”", "‘": "’"}
    closers = {v: k for k, v in pairs.items()}
    stack: list[tuple[str, int]] = []
    spans: list[tuple[int, int, str, str]] = []
    i = 0
    n = len(clean)
    while i < n:
        if clean[i:i + 2] == "\n\n":
            stack.clear()
            i += 2
            continue
        ch = clean[i]
        if ch in pairs:
            stack = [(op, pos) for op, pos in stack if op != ch]
            stack.append((ch, i))
        elif ch in closers:
            want_open = closers[ch]
            for idx in range(len(stack) - 1, -1, -1):
                if stack[idx][0] == want_open:
                    _, start_pos = stack[idx]
                    del stack[idx:]
                    spans.append((start_pos, i + 1, want_open, clean[start_pos + 1:i]))
                    break
        i += 1
    spans.sort(key=lambda x: (x[0], x[1]))
    return spans


def offset_to_line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset - last_nl
    return line, col


def _validate_rule_id(rule_id: str, context: str) -> str:
    if not isinstance(rule_id, str) or rule_id not in RULE_REGISTRY:
        raise ValueError(f"Unknown rule ID '{rule_id}' in {context}.")
    return rule_id


def _validate_disabled_rules(disabled_rules: Iterable[str] | None, context: str = "--disable-rule") -> set[str]:
    result: set[str] = set()
    if not disabled_rules:
        return result
    for raw in disabled_rules:
        if not isinstance(raw, str):
            raise ValueError(f"{context} entries must be rule ID strings.")
        for part in raw.split(","):
            rid = part.strip()
            if not rid:
                continue
            _validate_rule_id(rid, context)
            if rid in PROTECTED_RULES:
                raise ValueError(
                    f"Rule '{rid}' is a protected commercial/accuracy/legal/proof rule and cannot be disabled."
                )
            result.add(rid)
    return result


def _validate_rule_exemptions(raw: Any, context: str = "rule_exemptions") -> dict[str, list[str]]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError(f"{context} must be an object mapping rule IDs to lists of strings.")
    exemptions: dict[str, list[str]] = {}
    for rid, terms in raw.items():
        _validate_rule_id(rid, context)
        if rid in PROTECTED_RULES:
            raise ValueError(
                f"Rule '{rid}' is a protected commercial/accuracy/legal/proof rule and cannot accept exemptions."
            )
        if not isinstance(terms, list) or not all(isinstance(t, str) and t.strip() for t in terms):
            raise ValueError(f"{context}['{rid}'] must be a list of nonempty strings.")
        exemptions[rid] = list(dict.fromkeys(terms))
    return exemptions


def _extract_glossary_lists(glossary: dict | None) -> tuple[list[str], list[str], list[str], list[str], dict[str, list[str]]]:
    if glossary is None:
        return [], [], [], [], {}
    if not isinstance(glossary, dict):
        raise ValueError("Glossary JSON root must be an object.")
    if "glossary" in glossary:
        inner = glossary["glossary"]
        if not isinstance(inner, dict):
            raise ValueError("Nested glossary must be an object.")
        unknown_top = sorted(set(glossary.keys()) - ALLOWED_PROFILE_TOP_KEYS)
        if unknown_top:
            raise ValueError(
                f"Unknown top-level key(s) in glossary wrapper: {', '.join(unknown_top)}."
            )
        mixed = sorted((ALLOWED_GLOSSARY_KEYS - {"rule_exemptions"}) & set(glossary.keys()))
        if mixed:
            raise ValueError(f"Do not mix top-level and nested glossary check keys: {', '.join(mixed)}.")
        unknown_nested = sorted(set(inner.keys()) - ALLOWED_GLOSSARY_KEYS)
        if unknown_nested:
            raise ValueError(
                f"Unknown key(s) inside nested glossary: {', '.join(unknown_nested)}. "
                f"Expected subset of: {', '.join(sorted(ALLOWED_GLOSSARY_KEYS))}."
            )
        top_exemptions = _validate_rule_exemptions(glossary.get("rule_exemptions"), "rule_exemptions")
        nested_exemptions = _validate_rule_exemptions(inner.get("rule_exemptions"), "glossary.rule_exemptions")
        exemptions = _merge_exemptions(top_exemptions, nested_exemptions)
    else:
        inner = glossary
        unknown = sorted(set(inner.keys()) - ALLOWED_GLOSSARY_KEYS)
        if unknown:
            raise ValueError(
                f"Unrecognized glossary key(s): {', '.join(unknown)}. "
                f"Expected subset of: {', '.join(sorted(ALLOWED_GLOSSARY_KEYS))}."
            )
        exemptions = _validate_rule_exemptions(inner.get("rule_exemptions"), "rule_exemptions")

    def strings(key: str) -> list[str]:
        values = inner.get(key, [])
        if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
            raise ValueError(f"{key} must be a list of strings.")
        if key in ("proof_lines", "required_terms", "forbidden_variants") and any(
            not x.strip() or len(x.splitlines()) != 1 or x != x.strip() for x in values
        ):
            raise ValueError(f"{key} entries must be nonempty, trimmed single lines.")
        return list(dict.fromkeys(x for x in values if x))

    return (
        strings("do_not_translate"),
        strings("forbidden_variants"),
        strings("required_terms"),
        strings("proof_lines"),
        exemptions,
    )


def _merge_exemptions(*maps: dict[str, list[str]]) -> dict[str, list[str]]:
    merged: dict[str, list[str]] = {}
    for m in maps:
        for rid, terms in m.items():
            existing = merged.setdefault(rid, [])
            for t in terms:
                if t not in existing:
                    existing.append(t)
    return merged


def _parse_house_style(raw: Any) -> dict[str, str]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("house_style must be an object.")
    unknown = sorted(set(raw.keys()) - ALLOWED_HOUSE_STYLE_KEYS)
    if unknown:
        raise ValueError(
            f"Unknown house_style key(s): {', '.join(unknown)}. "
            f"Expected subset of: {', '.join(sorted(ALLOWED_HOUSE_STYLE_KEYS))}."
        )
    parsed: dict[str, str] = {}
    for k, v in raw.items():
        if v is None:
            continue
        if not isinstance(v, str):
            raise ValueError(f"house_style.{k} must be a string.")
        val = v.strip()
        if k == "quotation_marks":
            norm = QUOTATION_STYLE_ALIASES.get(val.lower() if val.isascii() else val)
            if norm is None:
                raise ValueError(
                    f"Invalid house_style.quotation_marks '{val}'. "
                    "Use one of: curved, corner, single, double."
                )
            parsed[k] = norm
        elif k == "en_gb_verb_suffix":
            norm = VERB_SUFFIX_ALIASES.get(val.lower())
            if norm is None:
                raise ValueError(
                    f"Invalid house_style.en_gb_verb_suffix '{val}'. Use '-ise' or '-ize'."
                )
            parsed[k] = norm
        elif k == "dash_style":
            norm = DASH_STYLE_ALIASES.get(val.lower())
            if norm is None:
                raise ValueError(
                    f"Invalid house_style.dash_style '{val}'. "
                    "Use one of: spaced_em, closed_em, spaced_en, double_em."
                )
            parsed[k] = norm
        elif k == "cjk_parentheses":
            norm = CJK_PAREN_ALIASES.get(val.lower() if val.isascii() else val)
            if norm is None:
                raise ValueError(
                    f"Invalid house_style.cjk_parentheses '{val}'. Use 'full-width' or 'ascii'."
                )
            parsed[k] = norm
        else:
            parsed[k] = val
    return parsed


def _parse_brand_profile(
    profile: dict | None,
) -> tuple[dict[str, str], set[str], dict[str, list[str]], dict | None, Any]:
    if profile is None:
        return {}, set(), {}, None, None
    if not isinstance(profile, dict):
        raise ValueError("Brand profile JSON root must be an object.")
    unknown = sorted(set(profile.keys()) - ALLOWED_PROFILE_TOP_KEYS)
    if unknown:
        raise ValueError(
            f"Unknown key(s) in brand profile: {', '.join(unknown)}. "
            f"Expected subset of: {', '.join(sorted(ALLOWED_PROFILE_TOP_KEYS))}."
        )
    house_style = _parse_house_style(profile.get("house_style"))
    disabled = _validate_disabled_rules(profile.get("disabled_rules"), "brand_profile.disabled_rules")
    exemptions = _validate_rule_exemptions(profile.get("rule_exemptions"), "brand_profile.rule_exemptions")
    embedded_glossary = profile.get("glossary")
    if embedded_glossary is not None and not isinstance(embedded_glossary, dict):
        raise ValueError("brand_profile.glossary must be an object.")
    embedded_offers = profile.get("offers")
    return house_style, disabled, exemptions, embedded_glossary, embedded_offers


def _normalize_aliases(val: Any, field_name: str) -> list[str]:
    if val is None:
        return []
    if isinstance(val, str):
        s = val.strip()
        if not s:
            raise ValueError(f"Offer field '{field_name}' must not be blank.")
        return [s]
    if isinstance(val, list) and val and all(isinstance(x, str) and x.strip() for x in val):
        return list(dict.fromkeys(x.strip() for x in val))
    raise ValueError(f"Offer field '{field_name}' must be a nonempty string or list of nonempty strings.")


def _parse_offers(raw_offers: Any) -> list[dict[str, Any]]:
    if raw_offers is None:
        return []
    if isinstance(raw_offers, dict):
        unknown_wrap = sorted(set(raw_offers.keys()) - {"offers"})
        if unknown_wrap or "offers" not in raw_offers:
            raise ValueError("Offers JSON object must contain only the 'offers' key (or be a JSON array of offers).")
        items = raw_offers["offers"]
    elif isinstance(raw_offers, list):
        items = raw_offers
    else:
        raise ValueError("Offers JSON must be a list of offer objects or an object with an 'offers' list.")
    if not isinstance(items, list):
        raise ValueError("offers must be a list of offer objects.")

    parsed: list[dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Offer #{idx} must be an object.")
        unknown = sorted(set(item.keys()) - ALLOWED_OFFER_KEYS)
        if unknown:
            raise ValueError(
                f"Unknown key(s) in offer #{idx}: {', '.join(unknown)}. "
                f"Expected subset of: {', '.join(sorted(ALLOWED_OFFER_KEYS))}."
            )
        dtype = item.get("discount_type")
        if not isinstance(dtype, str) or dtype not in ALLOWED_OFFER_DISCOUNT_TYPES:
            raise ValueError(
                f"Offer #{idx} requires discount_type in {sorted(ALLOWED_OFFER_DISCOUNT_TYPES)}."
            )
        if "discount_value" not in item:
            raise ValueError(f"Offer #{idx} is missing required field 'discount_value'.")
        dval = item["discount_value"]

        def _num(x: Any) -> float:
            if isinstance(x, bool) or not isinstance(x, (int, float, Decimal)) or not math.isfinite(float(x)):
                raise ValueError(f"Offer #{idx} discount_value must be a finite number or [low, high] range.")
            return float(x)

        if isinstance(dval, list):
            if len(dval) != 2:
                raise ValueError(f"Offer #{idx} range discount_value must have exactly 2 numbers [low, high].")
            vals = (_num(dval[0]), _num(dval[1]))
            if vals[0] == vals[1]:
                raise ValueError(f"Offer #{idx} range discount_value endpoints must differ.")
            if vals[0] > vals[1]:
                raise ValueError(f"Offer #{idx} range discount_value [low, high] requires low < high.")
            is_range = True
        else:
            vals = (_num(dval),)
            is_range = False

        for v in vals:
            if v < 0:
                raise ValueError(f"Offer #{idx} discount_value cannot be negative.")
            if dtype == "percentage_off" and v > 100:
                raise ValueError(f"Offer #{idx} percentage_off must be between 0 and 100.")
            if dtype == "zhe" and v > 10:
                raise ValueError(f"Offer #{idx} zhe value must be between 0 and 10.")

        qual = item.get("qualifier", "exact")
        if not isinstance(qual, str) or qual not in ALLOWED_OFFER_QUALIFIERS:
            raise ValueError(
                f"Offer #{idx} qualifier must be one of {sorted(ALLOWED_OFFER_QUALIFIERS)}."
            )
        currency = item.get("currency", "")
        if currency is not None and not isinstance(currency, str):
            raise ValueError(f"Offer #{idx} currency must be a string.")
        conditions = item.get("conditions", [])
        if conditions is not None:
            if not isinstance(conditions, list) or not all(isinstance(c, str) and c.strip() for c in conditions):
                raise ValueError(f"Offer #{idx} conditions must be a list of nonempty strings.")
            conditions = [c.strip() for c in conditions]
        else:
            conditions = []

        parsed.append({
            "index": idx,
            "product": _normalize_aliases(item.get("product"), "product"),
            "discount_type": dtype,
            "values": vals,
            "is_range": is_range,
            "currency": (currency or "").strip(),
            "qualifier": qual,
            "eligibility": _normalize_aliases(item.get("eligibility"), "eligibility"),
            "plan": _normalize_aliases(item.get("plan"), "plan"),
            "conditions": conditions,
        })
    return parsed


def _format_english_date(month: int, day: int, year_label: str, locale: str) -> str:
    if locale == "en-GB":
        return f"{day} {MONTH_NAMES[month]} {year_label}"
    return f"{MONTH_NAMES[month]} {day}, {year_label}"


def _valid_calendar_date(year: int, month: int, day: int) -> bool:
    try:
        datetime.date(year, month, day)
        return True
    except ValueError:
        return False


def _analyze_numeric_date(raw: str, locale: str) -> tuple[str, str, str]:
    """Return (severity, message, suggested_fix) for a numeric A/B/Y date without hardcoding dates."""
    parts = raw.split("/")
    a, b, y_str = int(parts[0]), int(parts[1]), parts[2]
    is_4digit_year = len(y_str) == 4
    check_year = int(y_str) if is_4digit_year else 2000 + int(y_str)

    mmdd_ok = _valid_calendar_date(check_year, a, b)
    ddmm_ok = _valid_calendar_date(check_year, b, a)

    if not mmdd_ok and not ddmm_ok:
        return (
            "ERROR",
            f"Invalid numeric date '{raw}' (neither MM/DD nor DD/MM is a valid calendar date).",
            "Verify the intended date and spell out the month and four-digit year.",
        )

    y_label = y_str if is_4digit_year else "YYYY"

    if (mmdd_ok != ddmm_ok) or (a == b):
        month, day = (a, b) if mmdd_ok else (b, a)
        formatted = _format_english_date(month, day, y_label, locale)
        if is_4digit_year:
            return (
                "WARNING",
                f"Numeric date '{raw}' should be spelled out for global date clarity.",
                f"Spell out as '{formatted}'.",
            )
        return (
            "REVIEW",
            f"Numeric date '{raw}' uses a two-digit year; verify the full year and spell out the month.",
            f"Confirm the four-digit year and spell out the month (e.g., {formatted}).",
        )

    # Both MM/DD and DD/MM are valid calendar dates and differ (e.g. 05/04/2026)
    ddmm_str = _format_english_date(b, a, y_label, locale)
    mmdd_str = _format_english_date(a, b, y_label, locale)
    if locale == "en-GB":
        candidates = f"'{ddmm_str}' if DD/MM, or '{mmdd_str}' if MM/DD"
    else:
        candidates = f"'{mmdd_str}' if MM/DD, or '{ddmm_str}' if DD/MM"

    if is_4digit_year:
        return (
            "REVIEW",
            f"Ambiguous numeric date '{raw}' (could mean {candidates}).",
            f"Confirm intended date before rewriting; spell out as {candidates}.",
        )
    return (
        "REVIEW",
        f"Ambiguous numeric date '{raw}' with two-digit year (could mean {candidates}).",
        f"Confirm intended date and four-digit year before rewriting; spell out as {candidates}.",
    )


# These are aligned facts supplied by the editor. Never infer missing values from the other side.
OFFER_FACTS = {
    "product", "benefit", "affirmed", "minimum_quantity", "discount_percent",
    "qualifier", "eligibility", "plan", "conditions", "billing_phases",
    "price", "currency", "amount_off",
}
PHASE_FIELDS = {"start_month", "price", "currency", "interval"}


def _fact_number(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(f"{field} must be a number.")
    number = Decimal(str(value))
    if not number.is_finite() or number < 0:
        raise ValueError(f"{field} must be finite and non-negative.")
    return number


def _fact_value(field: str, value: Any) -> Any:
    if value is None:
        return None
    if field == "affirmed":
        if type(value) is not bool:
            raise ValueError("affirmed must be true or false.")
    elif field in ("minimum_quantity", "start_month"):
        if type(value) is not int or value < 1:
            raise ValueError(f"{field} must be a positive integer.")
    elif field == "discount_percent":
        numbers = value if isinstance(value, list) else [value]
        vals = tuple(_fact_number(v, field) for v in numbers)
        if isinstance(value, list) and (len(vals) != 2 or vals[0] >= vals[1]):
            raise ValueError("discount_percent range must be [low, high] with low < high.")
        if any(v > 100 for v in vals):
            raise ValueError("discount_percent cannot exceed 100.")
        return list(vals) if isinstance(value, list) else vals[0]
    elif field in ("price", "amount_off"):
        return _fact_number(value, field)
    elif field == "conditions":
        if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
            raise ValueError("conditions must be an array of nonblank strings.")
        return sorted(set(value))
    elif not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonblank string.")
    elif field == "qualifier" and value not in ALLOWED_OFFER_QUALIFIERS:
        raise ValueError(f"Invalid offer qualifier: {value}")
    return value


def _offer_facts(record: Any, label: str) -> dict[str, Any]:
    if not isinstance(record, dict) or not set(record).issubset(OFFER_FACTS | {"evidence"}):
        raise ValueError(f"{label} must be an object with known offer fields.")
    evidence = record.get("evidence")
    if not isinstance(evidence, str) or not evidence.strip() or "\x00" in evidence or len(record) < 2:
        raise ValueError(f"{label} requires a verbatim evidence string and at least one fact.")
    if ("price" in record or "amount_off" in record) and "currency" not in record:
        raise ValueError(f"{label} needs currency for a price or amount_off.")
    facts: dict[str, Any] = {}
    for key, value in record.items():
        if key == "evidence":
            continue
        if key != "billing_phases" or value is None:
            facts[key] = _fact_value(key, value)
            continue
        if not isinstance(value, list) or not value:
            raise ValueError(f"{label}.billing_phases must be a nonempty array.")
        previous = 0
        phases = {}
        for i, phase in enumerate(value, 1):
            if not isinstance(phase, dict) or set(phase) != PHASE_FIELDS:
                raise ValueError(f"Phase {i} needs start_month, price, currency and interval.")
            for field, item in phase.items():
                phases[f"[{i}].{field}"] = _fact_value(field, item)
            start = phase["start_month"]
            if start is not None:
                if start <= previous:
                    raise ValueError("Billing phases must be in increasing start_month order.")
                previous = start
        facts[key] = phases
    return facts


def _compare_offers(data: Any, source: str, target: str, add) -> None:
    if not isinstance(data, list) or not data:
        raise ValueError("comparisons must be a nonempty list.")
    seen = set()
    for pair in data:
        if not isinstance(pair, dict) or set(pair) != {"id", "source", "target"}:
            raise ValueError("Each comparison requires exactly id, source and target.")
        name = pair["id"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Comparison id must be a unique nonblank string.")
        seen.add(name)
        left = _offer_facts(pair["source"], f"{name}.source")
        right = _offer_facts(pair["target"], f"{name}.target")
        quote = pair["target"]["evidence"]
        pos = max(0, target.find(quote))
        for side, text in (("source", source), ("target", target)):
            excerpt = pair[side]["evidence"]
            if excerpt not in text:
                add("OFFER-EVIDENCE-001", pos, excerpt, name,
                    f"{side} evidence is missing from the supplied visible text.",
                    "Re-extract from this version and placement.")

        def compare(a: dict, b: dict, prefix: str = "") -> None:
            for key in sorted(a.keys() | b.keys()):
                field = prefix + key
                if (key in a and a[key] is None) or (key in b and b[key] is None):
                    add("OFFER-REVIEW-001", pos, quote, name, f"{name}: {field} is unknown.",
                        "Resolve against the source and the actual placement.")
                elif key not in a or key not in b:
                    side = "source" if key not in a else "target"
                    add("OFFER-FACT-001", pos, quote, name, f"{name}: {field} absent from {side}.",
                        "Check for an omission or an added promise.")
                elif key == "billing_phases":
                    compare(a[key], b[key], field)
                elif a[key] != b[key]:
                    add("OFFER-FACT-001", pos, quote, name,
                        f"{name}: {field} differs. Source {a[key]}, target {b[key]}.",
                        "Check the cited wording and correct the copy or extraction.")

        compare(left, right)


@dataclass(frozen=True)
class DiscountMention:
    start: int
    end: int
    raw: str
    pct_off: float
    kind: str
    has_ceiling: bool
    has_floor: bool
    is_range: bool = False
    ambiguous: bool = False


# Match price notation only. Cues for contextual review never set a quantity,
# assert that an item is free, or combine savings across clauses.
CONTEXT_CUE = re.compile(
    r"\b(?:free|bogo|second|2nd|not|buy\s+(?:\d+|one|two|three|four))\b"
    r"|\b\d+\s+or\s+more\b|免[费費]|[买買]一送一|第[二2]|折上"
    r"|[满滿购購买買]\s*[一二两兩三四五六七八九十\d]+[件個个杯份双雙瓶盒箱套]",
    re.I,
)
EN_DISCOUNT_RE = re.compile(
    r"(?P<save>\bsave\s+)?(?P<up>\bup\s+to\s+)?(?<![\d.])"
    r"(?P<first>\d+(?:\.\d+)?)(?:%?\s*(?:[–—~-]|\bto\b)\s*(?P<last>\d+(?:\.\d+)?))?%"
    r"(?(save)|\s*off\b)"
    r"|(?:(?:\bup\s+to\s+)?\bhalf[ -](?:price|off)\b(?!-))",
    re.I,
)
ZH_DISCOUNT_RE = re.compile(
    r"(?P<verb>立省|省下|节省|節省|立减|立減|减免|減免|减价|減價|降价|降價|直降|折扣|优惠|優惠|省|减|減)"
    r"\s*(?:最高可?|高達|高达|多達|多达|至多|最多)?\s*"
    r"(?P<first>\d+(?:\.\d+)?)(?:%?\s*(?:[–—~-]|至|到)\s*(?P<last>\d+(?:\.\d+)?))?%"
)
ZH_ZHE_RE = re.compile(
    rf"(?<![\d.])(?P<num>\d(?:\.\d{{1,2}})?|\d{{2}})\s*折{ZHE_NON_DISCOUNT_SUFFIX}"
    rf"|(?<![零〇一二兩两三四五六七八九十百點点])(?<!一波)(?P<han>[零〇一二兩两三四五六七八九]{{1,2}})\s*折{ZHE_NON_DISCOUNT_SUFFIX}"
    r"|半[价價](?![票层層衰期])|[对對]折(?=体[验驗]|體驗|優[惠待]|优惠|[！!。]|$)"
)


def _discount_mentions(text: str, locale: str, base_offset: int = 0) -> list[DiscountMention]:
    """Surface amounts, shared by English source and target checks."""
    zh = locale.startswith("zh-")
    results = []
    for m in (ZH_DISCOUNT_RE if zh else EN_DISCOUNT_RE).finditer(text):
        before = text[max(0, m.start() - 12):m.start()]
        if zh:
            ceiling = bool(ZH_PCT_CEILING_RE.search(before + m.group()))
            floor = bool(ZH_FLOOR_RE.search(before))
        else:
            ceiling = bool(EN_CEILING_RE.search(m.group()))
            floor = bool(EN_FLOOR_RE.search(before))
        # A bare saving followed by a noun may describe resource use.
        # Do not decide what the noun means from a product dictionary.
        if zh:
            ambiguous = m["verb"] in ("节省", "節省")
        else:
            ambiguous = bool(m["save"] and re.match(r"\s+(?!on\b)[a-z]", text[m.end():], re.I))
        values = [m["first"] or "50"]
        if m["last"]:
            values.append(m["last"])
        for value in values:
            if 0 <= float(value) <= 100:
                results.append(DiscountMention(
                    base_offset + m.start(), base_offset + m.end(), m.group(), float(value),
                    "zh_pct_off" if zh else "en_pct_off", ceiling, floor, len(values) > 1, ambiguous,
                ))
    if zh:
        for m in ZH_ZHE_RE.finditer(text):
            if m["num"]:
                raw = m["num"]
                zhe = float(raw) / 10 if len(raw) == 2 and raw != "10" else float(raw)
            elif m["han"]:
                digits = m["han"]
                zhe = HANZI_DIGITS[digits[0]] + (HANZI_DIGITS[digits[1]] / 10 if len(digits) == 2 else 0)
            else:
                zhe = 5
            before = text[max(0, m.start() - 12):m.start()]
            starts_at = bool(re.match(r"\s*起", text[m.end():m.end() + 4]))
            results.append(DiscountMention(
                base_offset + m.start(), base_offset + m.end(), m.group(), round(100 - zhe * 10, 6),
                "zhe", starts_at or bool(ZH_ZHE_CEILING_RE.search(before)),
                starts_at or bool(ZH_FLOOR_RE.search(before)),
                ambiguous="折上" in before or "折上" in text[m.end():m.end() + 12] or before.endswith(("第二件", "第2件")),
            ))
    return sorted(results, key=lambda d: d.start)


def _format_expected_pct_hint(pcts: Iterable[float], locale: str) -> str:
    sorted_pcts = sorted(set(pcts))
    if locale.startswith("zh-"):
        parts = [f"{(100.0 - p) / 10.0:g} 折 (or 省 {p:g}%)" for p in sorted_pcts]
    else:
        parts = [f"{p:g}% off" for p in sorted_pcts]
    return ", ".join(parts)


def _find_amount_match(span_text: str, value: float, currency: str) -> re.Match[str] | None:
    # Match exact numeric value (allowing comma thousands grouping and trailing .00 if integer)
    if value == int(value):
        int_v = int(value)
        grouped = f"{int_v:,}"
        num_forms = {str(int_v), grouped, f"{int_v}.00", f"{grouped}.00"}
    else:
        num_forms = {f"{value:g}", f"{value:.2f}", f"{value:,.2f}"}
    num_alt = "|".join(re.escape(nf) for nf in sorted(num_forms, key=len, reverse=True))
    if currency:
        if currency in {"元", "圓", "蚊", "块", "塊"}:
            pat = rf"(?<![0-9.,])(?:{num_alt})\s*{re.escape(currency)}|(?<![A-Za-z0-9_]){re.escape(currency)}\s*(?:{num_alt})(?![0-9]|\.\d|,\d)"
        else:
            pat = rf"(?<![A-Za-z0-9_]){re.escape(currency)}\s*(?:{num_alt})(?![0-9]|\.\d|,\d)"
    else:
        pat = rf"(?<![0-9.,])(?:{num_alt})(?![0-9]|\.\d|,\d)"
    return re.search(pat, span_text)


def _match_amount_in_span(span_text: str, value: float, currency: str) -> bool:
    return _find_amount_match(span_text, value, currency) is not None


EN_IRREGULAR_PLURALS: dict[str, str] = {
    "children": "child", "child": "children",
    "women": "woman", "woman": "women",
    "men": "man", "man": "men",
    "people": "person", "person": "people",
}
EN_ORDINAL_SWAPS: tuple[tuple[str, str], ...] = (
    ("first", "1st"), ("1st", "first"),
    ("second", "2nd"), ("2nd", "second"),
    ("third", "3rd"), ("3rd", "third"),
)


def _contains_any_alias(text: str, aliases: list[str], allow_en_plural: bool = False) -> bool:
    candidates: list[str] = list(aliases)
    if allow_en_plural:
        seed_list = list(aliases)
        for alias in seed_list:
            for ord_a, ord_b in EN_ORDINAL_SWAPS:
                swapped = re.sub(rf"\b{ord_a}\b", ord_b, alias, flags=re.I)
                if swapped != alias and swapped not in seed_list:
                    seed_list.append(swapped)
                    candidates.append(swapped)
        for alias in list(seed_list):
            if alias.isascii() and len(alias) >= 3 and re.search(r"[A-Za-z]$", alias):
                parts = re.split(r"([\s-]+)", alias)
                last_w = parts[-1]
                lw = last_w.lower()
                alt_last: list[str] = []
                if lw in EN_IRREGULAR_PLURALS:
                    alt_last.append(EN_IRREGULAR_PLURALS[lw])
                elif lw.endswith("ies") and len(lw) >= 4:
                    alt_last.append(last_w[:-3] + "y")
                elif lw.endswith("y") and len(lw) >= 3 and lw[-2] not in "aeiou":
                    alt_last.append(last_w[:-1] + "ies")
                elif lw.endswith(("ses", "xes", "zes", "ches", "shes")) and len(lw) >= 4:
                    alt_last.append(last_w[:-2])
                elif lw.endswith(("s", "x", "z", "ch", "sh")):
                    if lw.endswith("s") and not lw.endswith(("ss", "us", "is")):
                        alt_last.append(last_w[:-1])
                    elif lw.endswith(("ss", "x", "z", "ch", "sh")):
                        alt_last.append(last_w + "es")
                else:
                    alt_last.append(last_w + "s")
                for rw in alt_last:
                    cand = "".join(parts[:-1] + [rw])
                    if cand not in candidates:
                        candidates.append(cand)
    for alias in candidates:
        pat = _dnt_pattern(alias)
        if allow_en_plural and alias.isascii():
            pat = pat.replace(r"\ ", r"[\s-]+").replace(r"\-", r"[\s-]+")
        if re.search(pat, text, re.I):
            return True
    return False


def _find_product_spans(
    masked_base: str,
    offers: list[dict[str, Any]],
    locale: str,
) -> dict[int, list[tuple[int, int]]]:
    """Compute local offer-bearing text spans for each product-scoped offer without crossing into
    another offer's product anchor."""
    # Find all product anchor occurrences across offers: (start, end, offer_index)
    anchors: list[tuple[int, int, int]] = []
    for offer in offers:
        for alias in offer["product"]:
            for m in re.finditer(_dnt_pattern(alias), masked_base, re.I):
                anchors.append((m.start(), m.end(), offer["index"]))
    anchors.sort(key=lambda x: (x[0], -(x[1] - x[0])))

    # Deduplicate overlapping anchors via longest-match-first (e.g. "Pro Max" wins over "Pro")
    dedup_anchors: list[tuple[int, int, int]] = []
    for st, en, oidx in anchors:
        if dedup_anchors and st < dedup_anchors[-1][1]:
            continue
        dedup_anchors.append((st, en, oidx))
    anchors = dedup_anchors

    # Clause boundaries: comma/semicolon/sentence/newline delimiters (preserve decimal periods like 7.5 and thousands commas like $1,299)
    clause_bounds: list[tuple[int, int]] = []
    pos = 0
    for m in re.finditer(r"(?:[，；;。！？!?|\n]+|,(?!\d)|\.(?=\s|$))+", masked_base):
        if m.start() > pos:
            clause_bounds.append((pos, m.start()))
        pos = m.end()
    if pos < len(masked_base):
        clause_bounds.append((pos, len(masked_base)))

    sent_bounds: list[tuple[int, int]] = []
    spos = 0
    for m in re.finditer(r"(?:[；;。！？!?|\n]+|\.(?=\s|$))+", masked_base):
        if m.start() > spos:
            sent_bounds.append((spos, m.start()))
        spos = m.end()
    if spos < len(masked_base):
        sent_bounds.append((spos, len(masked_base)))

    def clause_for(offset: int) -> tuple[int, int]:
        for cs, ce in clause_bounds:
            if cs <= offset < ce:
                return cs, ce
        return offset, len(masked_base)

    def sent_for(offset: int) -> tuple[int, int]:
        for ss, se in sent_bounds:
            if ss <= offset < se:
                return ss, se
        return offset, len(masked_base)

    def has_offer_signal(seg: str) -> bool:
        return bool(
            _discount_mentions(seg, locale)
            or re.search(r"(?:[$£€¥]|HK\$|NT\$|US\$)\s*\d|\d\s*[元圓蚊块塊]", seg, re.I)
        )

    result: dict[int, list[tuple[int, int]]] = {}
    for i, (p_start, p_end, oidx) in enumerate(anchors):
        cs, ce = clause_for(p_start)
        # Other-offer anchors inside the same clause
        other_in_clause = [
            (os, oe) for os, oe, oo in anchors if oo != oidx and cs <= os < ce
        ]
        if other_in_clause:
            # Partition at product start boundaries within the shared clause so each product owns its following offer
            prev_other_exists = any(oe <= p_start for os, oe in other_in_clause)
            next_other_starts = [os for os, oe in other_in_clause if os >= p_end]
            span_start = p_start if prev_other_exists else cs
            span_end = min(next_other_starts) if next_other_starts else ce
            result.setdefault(oidx, []).append((span_start, span_end))
            continue

        clause_text = masked_base[cs:ce]
        if has_offer_signal(clause_text):
            result.setdefault(oidx, []).append((cs, ce))
            continue

        # Check enclosing sentence first (e.g. "立省 20%，尽在产品 A 年度订阅。") before crossing sentence/line stops
        ss, se = sent_for(p_start)
        other_in_sent = [(os, oe) for os, oe, oo in anchors if oo != oidx and ss <= os < se]
        if not other_in_sent and has_offer_signal(masked_base[ss:se]):
            result.setdefault(oidx, []).append((ss, se))
            continue
        if other_in_sent:
            prev_sent = [oe for os, oe in other_in_sent if oe <= p_start]
            next_sent = [os for os, oe in other_in_sent if os >= p_end]
            sub_s = max(prev_sent) if prev_sent else ss
            sub_e = min(next_sent) if next_sent else se
            if has_offer_signal(masked_base[sub_s:sub_e]):
                result.setdefault(oidx, []).append((sub_s, sub_e))
                continue

        # Multi-line card / table layout: product on one line, discount on following line(s)
        # Expand forward only when no other product owns the following sentence/line
        next_other = next((os for os, _, oo in anchors[i + 1:] if oo != oidx), len(masked_base))
        if next_other < len(masked_base):
            next_other_ss, _ = sent_for(next_other)
            if next_other_ss > se:
                next_other = min(next_other, next_other_ss)
        para_break = masked_base.find("\n\n", p_end, next_other)
        span_end = para_break if para_break != -1 else next_other
        result.setdefault(oidx, []).append((cs, span_end))

    return result


def lint_text(
    text: str,
    locale: str,
    register_mode: str = "formal",
    glossary: dict | None = None,
    source_text: str | None = None,
    brand_profile: dict | None = None,
    offers: list[dict[str, Any]] | dict[str, Any] | None = None,
    ruleset: str = "standard",
    disabled_rules: Iterable[str] | None = None,
) -> list[Finding]:
    if text.startswith("\ufeff"):
        text = text[1:]
    locale = LOCALE_ALIASES.get(locale, locale)
    if locale not in SUPPORTED_LOCALES:
        raise ValueError(f"Unsupported locale '{locale}'. Supported: {', '.join(SUPPORTED_LOCALES)}")
    if ruleset not in SUPPORTED_RULESETS:
        raise ValueError(f"Unsupported ruleset '{ruleset}'. Supported: {', '.join(SUPPORTED_RULESETS)}")

    house_style, profile_disabled, profile_exemptions, embedded_glossary, embedded_offers = _parse_brand_profile(brand_profile)
    cli_disabled = _validate_disabled_rules(disabled_rules, "--disable-rule")
    all_disabled = profile_disabled | cli_disabled

    # Extract glossary lists from embedded profile glossary + explicit --glossary
    eg_dnt, eg_forb, eg_req, eg_proof, eg_ex = _extract_glossary_lists(embedded_glossary)
    g_dnt, g_forb, g_req, g_proof, g_ex = _extract_glossary_lists(glossary)
    dnt_terms = list(dict.fromkeys(eg_dnt + g_dnt))
    forbidden_variants = list(dict.fromkeys(eg_forb + g_forb))
    required = list(dict.fromkeys(eg_req + g_req))
    proof = list(dict.fromkeys(eg_proof + g_proof))
    rule_exemptions = _merge_exemptions(profile_exemptions, eg_ex, g_ex)

    paired = isinstance(offers, dict) and "comparisons" in offers
    if paired and (set(offers) != {"comparisons"} or not source_text or not source_text.strip()):
        raise ValueError("Paired --offers requires only comparisons and a nonempty --source-file.")
    parsed_offers = _parse_offers(embedded_offers) + ([] if paired else _parse_offers(offers))
    for seq_idx, off in enumerate(parsed_offers, start=1):
        off["index"] = seq_idx

    masked_base, masked_dnt = mask_protected_spans(text, dnt_terms=dnt_terms)
    rule_text_cache: dict[str, str] = {}

    def text_for_rule(rule_id: str) -> str:
        cached = rule_text_cache.get(rule_id)
        if cached is not None:
            return cached
        base = masked_dnt if rule_id in DNT_EXEMPTIBLE_RULES else masked_base
        extra = rule_exemptions.get(rule_id)
        res = _mask_terms(base, extra) if extra else base
        rule_text_cache[rule_id] = res
        return res

    def rule_enabled(rule_id: str) -> bool:
        return rule_id not in all_disabled

    def resolve_severity(rule_id: str, override: str | None = None) -> str:
        if override is not None:
            return override
        meta = RULE_REGISTRY[rule_id]
        return meta.strict_severity if ruleset == "strict" else meta.default_severity

    findings: list[Finding] = []

    def add(
        rule_id: str,
        offset: int,
        matched: str,
        ref: str,
        msg: str,
        fix: str = "",
        severity: str | None = None,
    ) -> None:
        if not rule_enabled(rule_id):
            return
        ln, col = offset_to_line_col(text, offset)
        findings.append(Finding(rule_id, resolve_severity(rule_id, severity), ln, col, matched, ref, msg, fix))

    quote_style = house_style.get("quotation_marks", "")
    dash_style = house_style.get("dash_style", "")
    gb_suffix = house_style.get("en_gb_verb_suffix", "")
    cjk_paren_style = house_style.get("cjk_parentheses", "")

    # --- 1. Chinese locales shared mechanical rules ---
    if locale.startswith("zh-"):
        # Half-width punctuation directly after Hanzi (excluding file extensions like 白皮书.pdf)
        if rule_enabled("PUNC-HALF-001"):
            rt = text_for_rule("PUNC-HALF-001")
            for m in re.finditer(r"[\u4e00-\u9fff][,\.!\?;:]", rt):
                if m.group(0)[1] == "." and re.match(r"[A-Za-z0-9]{1,10}(?![A-Za-z0-9_])", rt[m.end():]):
                    continue
                add(
                    "PUNC-HALF-001", m.start() + 1, m.group(0),
                    "GB/T 15834-2011 / TW MOE / W3C clreq",
                    f"Half-width punctuation '{m.group(0)[1]}' directly follows Hanzi.",
                    "Replace with full-width Chinese punctuation (，。！？；：).",
                )
            if cjk_paren_style == "full-width":
                for m in re.finditer(r"\([^\n()]*[\u4e00-\u9fff][^\n()]*\)", rt):
                    if m.start() > 0 and rt[m.start() - 1] == "]":
                        continue
                    add(
                        "PUNC-HALF-001", m.start(), m.group(0),
                        "Brand Profile house style (full-width CJK parentheses)",
                        "ASCII parentheses used around Chinese text under cjk_parentheses='full-width'.",
                        "Use full-width parentheses （...）.",
                        severity="WARNING",
                    )
            elif cjk_paren_style == "ascii":
                for m in re.finditer(r"（[^\n（）]*）", rt):
                    add(
                        "PUNC-HALF-001", m.start(), m.group(0),
                        "Brand Profile house style (ASCII parentheses)",
                        "Full-width parentheses used under cjk_parentheses='ascii'.",
                        "Use half-width parentheses (...).",
                        severity="WARNING",
                    )

        # Space directly before/after full-width CJK punctuation (excluding curved Western quotes “”)
        if rule_enabled("PUNC-SPACE-001"):
            rt = text_for_rule("PUNC-SPACE-001")
            for m in re.finditer(
                r"(?<=[^\n \x00])[ ]+[，。！？；：、（）「」『』《》]|[，。！？；：、（）「」『』《》][ ]+(?=[^\n \x00])",
                rt,
            ):
                snippet = m.group(0)
                start = max(0, m.start() - 1)
                end = min(len(rt), m.end() + 1)
                window = rt[start:end]
                if re.search(r"[\u4e00-\u9fff]", window) and not re.search(r"[*#|>\-]", window):
                    add(
                        "PUNC-SPACE-001", m.start(), snippet,
                        "W3C clreq",
                        "Unnecessary ASCII space adjacent to full-width Chinese punctuation.",
                        "Remove spaces immediately next to full-width Chinese punctuation.",
                    )

        # Spaced single em-dash used as parenthetical break in CJK (overridable via house_style.dash_style="spaced_em")
        if rule_enabled("PUNC-DASH-001") and dash_style != "spaced_em":
            rt = text_for_rule("PUNC-DASH-001")
            for m in re.finditer(r"[\u4e00-\u9fff][ ]+(?<!—)—(?!—)[ ]+[\u4e00-\u9fff]", rt):
                add(
                    "PUNC-DASH-001", m.start(), m.group(0),
                    "GB/T 15834-2011 / TW MOE",
                    "Spaced single em-dash ' — ' used inside Chinese prose (unspaced '—' is for ranges; '——' is for interruption/explanation).",
                    "Use double em-dash '——' (U+2014 x 2) without spaces, or '：'.",
                )

        # ASCII ellipsis next to CJK
        if rule_enabled("PUNC-ELLIP-001"):
            rt = text_for_rule("PUNC-ELLIP-001")
            for m in re.finditer(r"[\u4e00-\u9fff](?:\.\.\.|。。。)", rt):
                sev = "WARNING" if (locale == "zh-HK" and register_mode == "colloquial") else None
                add(
                    "PUNC-ELLIP-001", m.start(), m.group(0),
                    "GB/T 15834-2011 / TW MOE",
                    "Non-standard ellipsis next to Chinese characters.",
                    "Use six-dot Chinese ellipsis '……' (U+2026 x 2).",
                    severity=sev,
                )

        # Awkward English scale calque (e.g. 10百万)
        if rule_enabled("NUM-SCALE-001"):
            rt = text_for_rule("NUM-SCALE-001")
            for m in re.finditer(r"\d+\s*百[万萬]", rt):
                add(
                    "NUM-SCALE-001", m.start(), m.group(0),
                    "GB/T 15835-2011 / CLDR zh",
                    "Direct English million-scale calque ('百万').",
                    "Convert to 万/萬 or 亿/億 grouping (e.g., 10百万 -> 1,000万).",
                )

        # Pronoun consistency (你 vs 您), ignoring direct quotes and idioms like 你我 / 迷你
        if rule_enabled("PRON-ZH-001"):
            rt = text_for_rule("PRON-ZH-001")
            pron_chars = list(re.sub(r"你我|迷你", "  ", rt))
            for qs, qe, _, _ in _find_balanced_quote_spans(rt):
                for idx in range(qs, qe):
                    if pron_chars[idx] != "\n":
                        pron_chars[idx] = " "
            cleaned_pron = "".join(pron_chars)
            has_ni = re.search(r"你", cleaned_pron)
            has_nin = re.search(r"您", cleaned_pron)
            if has_ni and has_nin:
                add(
                    "PRON-ZH-001", has_nin.start(), "你 / 您",
                    "Editorial register consistency",
                    "Document mixes second-person pronouns '你' and '您'.",
                    "Verify whether this is an intentional layer shift (e.g., dialogue vs. terms) or unintentional register drift.",
                )

        # Percentage range missing first % across Chinese locales (ignore 0-100% or hyphenated model numbers)
        if rule_enabled("NUM-PCT-001"):
            rt = text_for_rule("NUM-PCT-001")
            for m in re.finditer(r"(?<![%A-Za-z0-9_.-])([1-9]\d*(?:\.\d+)?)\s*[–—~-]\s*\d+(?:\.\d+)?%", rt):
                add(
                    "NUM-PCT-001", m.start(), m.group(0),
                    "GB/T 15835-2011 / Chinese numeric clarity",
                    "Percentage range omits the first '%' sign.",
                    "Include both '%' signs (e.g., 20%–30% or 20%至30%).",
                )

        # Discount direction error: 高达/高達/最高/至多/最多 + X折 (PROTECTED commercial check — runs on masked_base)
        for m in re.finditer(
            rf"(?:高[达達]|最高|至多|最多)\s*(?:\d(?:\.\d{{1,2}})?|\d{{2}}|[零〇一二兩两三四五六七八九]{{1,2}})\s*折{ZHE_NON_DISCOUNT_SUFFIX}",
            masked_base,
        ):
            add(
                "NUM-DISC-DIR-001", m.start(), m.group(0),
                "Chinese commercial discount convention",
                "Inverted discount direction: lower 折 means deeper discount.",
                "Use '低至 X 折' (zh-HK/zh-CN) or '最低 X 折' (zh-TW).",
            )

    # --- 2. Locale-specific checks ---
    if locale == "zh-CN":
        # Corner quotes in horizontal zh-CN (overridable via house_style.quotation_marks="corner")
        if rule_enabled("PUNC-QUOTE-002"):
            rt = text_for_rule("PUNC-QUOTE-002")
            if quote_style != "corner":
                for m in re.finditer(r"[「」『』]", rt):
                    add(
                        "PUNC-QUOTE-002", m.start(), m.group(0),
                        "GB/T 15834-2011",
                        "Corner bracket quotation mark used in horizontal zh-CN prose.",
                        "Use curved quotation marks “...” and ‘...’.",
                    )
            for m in re.finditer(r'"[^"\n]*[\u4e00-\u9fff][^"\n]*"', rt):
                add(
                    "PUNC-QUOTE-002", m.start(), m.group(0)[0],
                    "GB/T 15834-2011",
                    "Straight ASCII quotation mark used around Chinese text in zh-CN prose.",
                    "Use typographic curved quotation marks “...” (or 「...」 if configured).",
                )
        # Traditional-only chars in zh-CN
        if rule_enabled("SCRIPT-MIX-001"):
            rt = text_for_rule("SCRIPT-MIX-001")
            for m in re.finditer(f"[{''.join(sorted(TRAD_ONLY_STRICT))}]", rt):
                add(
                    "SCRIPT-MIX-001", m.start(), m.group(0),
                    "GB/T 15834 / Simplified Chinese script purity",
                    f"Traditional character '{m.group(0)}' found in zh-CN text.",
                    "Convert to standard Simplified Chinese character.",
                )
        # Regional TW/HK lexicon in zh-CN
        if rule_enabled("LEX-CN-001"):
            rt = text_for_rule("LEX-CN-001")
            for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_CN.items():
                pat = pat_override or re.escape(term)
                for m in re.finditer(pat, rt):
                    add("LEX-CN-001", m.start(), term, "Mainland zh-CN lexicon", note, fix)
        # PRC Ad Law watchlist (PROTECTED — ALWAYS runs on masked_base, never masked by DNT)
        for term in LEGAL_CN_WATCHLIST:
            for m in re.finditer(re.escape(term), masked_base):
                add(
                    "LEGAL-CN-001", m.start(), term,
                    "PRC Advertising Law Art. 9 / 17",
                    f"High-risk superlative or medical claim '{term}' detected.",
                    "Remove absolute/medical phrasing or substantiate within strict statutory boundaries.",
                )
        for term, allow_list in LEGAL_CN_CONDITIONAL:
            for m in re.finditer(re.escape(term), masked_base):
                if not any(masked_base.startswith(ok, m.start()) for ok in allow_list):
                    add(
                        "LEGAL-CN-001", m.start(), term,
                        "PRC Advertising Law Art. 9(3) / SAMR 2023",
                        f"Potential absolute term '{term}' detected; verify whether factual ordinal or prohibited superlative.",
                        "Scope explicitly or replace with concrete verifiable specification.",
                    )
        # CN AI slop density
        if rule_enabled("STYLE-SLOP-001"):
            rt = text_for_rule("STYLE-SLOP-001")
            slop_hits = [p for p in CN_SLOP_PHRASES if p in rt]
            if len(slop_hits) >= 2:
                first_pos = rt.find(slop_hits[0])
                add(
                    "STYLE-SLOP-001", first_pos, ", ".join(slop_hits[:4]),
                    "MarcomCraft Anti-Slop Principle",
                    f"Cluster of hollow corporate/internet clichés ({len(slop_hits)} found).",
                    "Replace abstract buzzwords with concrete mechanisms or buyer outcomes.",
                )

    elif locale in ("zh-TW", "zh-HK"):
        # Curved or straight ASCII quotes wrapping CJK characters in zh-TW / zh-HK
        if rule_enabled("PUNC-QUOTE-001"):
            rt = text_for_rule("PUNC-QUOTE-001")
            quote_ref = "Taiwan MOE 《重訂標點符號手冊》" if locale == "zh-TW" else "Hong Kong Traditional publishing / W3C clreq"
            if quote_style not in ("curved", "double", "single"):
                clean_q = _mask_english_apostrophes(rt)
                balanced = _find_balanced_quote_spans(rt)
                curved_spans = [(qs, qe) for qs, qe, op, _ in balanced if op in ("“", "‘")]
                for qs, qe, op, inner in balanced:
                    if op in ("“", "‘") and re.search(r"[\u4e00-\u9fff]", inner):
                        add(
                            "PUNC-QUOTE-001", qs, op,
                            quote_ref,
                            f"Curved quotation mark used around Chinese text in {locale} prose.",
                            "Use corner brackets 「...」 and 『...』 (or configure house_style.quotation_marks='curved' in brand profile).",
                        )
                for m in re.finditer(r"[“”‘’]", clean_q):
                    if any(s <= m.start() < e for s, e in curved_spans):
                        continue
                    win = clean_q[max(0, m.start() - 1): min(len(clean_q), m.end() + 1)]
                    if re.search(r"[\u4e00-\u9fff]", win):
                        add(
                            "PUNC-QUOTE-001", m.start(), m.group(0),
                            quote_ref,
                            f"Curved quotation mark used adjacent to Chinese text in {locale} prose.",
                            "Use corner brackets 「...」 and 『...』 (or configure house_style.quotation_marks='curved' in brand profile).",
                        )
            for m in re.finditer(r'"[^"\n]*[\u4e00-\u9fff][^"\n]*"', rt):
                add(
                    "PUNC-QUOTE-001", m.start(), m.group(0)[0],
                    quote_ref,
                    f"Straight ASCII quotation mark used around Chinese text in {locale} prose.",
                    "Use corner brackets 「...」 and 『...』.",
                )

        # Simplified-only chars in zh-TW / zh-HK
        if rule_enabled("SCRIPT-MIX-001"):
            rt = text_for_rule("SCRIPT-MIX-001")
            script_ref = "Taiwan MOE Traditional Chinese script purity" if locale == "zh-TW" else "Hong Kong Traditional Chinese script purity"
            simp_chars = SIMP_ONLY_STRICT if locale == "zh-TW" else (SIMP_ONLY_STRICT - HK_EDB_SHARED_GLYPHS)
            for m in re.finditer(f"[{''.join(sorted(simp_chars))}]", rt):
                add(
                    "SCRIPT-MIX-001", m.start(), m.group(0),
                    script_ref,
                    f"Simplified character '{m.group(0)}' found in {locale} text.",
                    "Convert to standard Traditional Chinese character.",
                )

        if locale == "zh-TW":
            if rule_enabled("LEX-TW-001"):
                rt = text_for_rule("LEX-TW-001")
                for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_TW.items():
                    pat = pat_override or re.escape(term)
                    for m in re.finditer(pat, rt):
                        add("LEX-TW-001", m.start(), term, "NAER / zh-TW lexicon", note, fix)
            if rule_enabled("LEX-TW-002"):
                rt = text_for_rule("LEX-TW-002")
                for m in re.finditer(r"(?<![腳脚穩稳輕盈安全呱呱不])落地(?![窗燈鏡簽籤櫃架扇衣機後時式款生根音響喇叭花盆展])", rt):
                    add(
                        "LEX-TW-002", m.start(), "落地",
                        "Taiwan commercial register",
                        "'落地' as corporate jargon reads unnatural in Taiwan copy (physical uses like 落地窗 are fine).",
                        "Consider '落實', '如期推進', or '實際執行'.",
                    )
            # Taiwan Fair Trade Act watchlist (PROTECTED — runs on masked_base)
            for term in LEGAL_TW_WATCHLIST:
                for m in re.finditer(re.escape(term), masked_base):
                    add(
                        "LEGAL-TW-001", m.start(), term,
                        "Taiwan Fair Trade Act Art. 21",
                        f"High-risk superlative or efficacy claim '{term}'.",
                        "Cite objective third-party survey with date/scope or soften claim.",
                    )
        else:  # zh-HK
            if rule_enabled("LEX-HK-001"):
                rt = text_for_rule("LEX-HK-001")
                for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_HK.items():
                    pat = pat_override or re.escape(term)
                    for m in re.finditer(pat, rt):
                        add("LEX-HK-001", m.start(), term, "Hong Kong zh-HK lexicon", note, fix)
            if rule_enabled("ORTHO-HK-001"):
                rt = text_for_rule("ORTHO-HK-001")
                for tw_form, hk_form, note in HK_EDB_ORTHO_WARNS:
                    for m in re.finditer(re.escape(tw_form), rt):
                        add("ORTHO-HK-001", m.start(), tw_form, "HK EDB 《常用字字形表》", note, hk_form)
            if register_mode == "formal" and rule_enabled("REG-HK-001"):
                rt = text_for_rule("REG-HK-001")
                quoted_spans = [(qs, qe) for qs, qe, _, _ in _find_balanced_quote_spans(rt)]
                for label, pat in HK_CANTONESE_PATTERNS:
                    for m in re.finditer(pat, rt):
                        in_quote = any(qs <= m.start() and m.end() <= qe for qs, qe in quoted_spans)
                        add(
                            "REG-HK-001", m.start(), m.group(0),
                            "Hong Kong Track A Formal Written Chinese",
                            (
                                f"Colloquial Cantonese token '{m.group(0)}' inside quotation marks in formal zh-HK copy; verify it is intentional spoken dialogue or a verbatim quote."
                                if in_quote
                                else f"Colloquial Cantonese token '{m.group(0)}' found in formal zh-HK copy."
                            ),
                            (
                                "Keep if quoting spoken Cantonese dialogue; rewrite in formal written Chinese if brand narration."
                                if in_quote
                                else "Replace with standard formal Hong Kong written Chinese."
                            ),
                            severity="REVIEW" if in_quote else None,
                        )
            # Cap. 362 promotional offer check (PROTECTED — runs on masked_base)
            cleaned_promo = re.sub(r"免費(?:試用|下載|註冊|開戶|更新|升級)", lambda m: " " * len(m.group(0)), masked_base)
            has_promo = re.search(r"免費|回贈|原價|優惠", cleaned_promo)
            has_tnc = re.search(r"條款(?:及|與)?細則|受(?:有關|相關)?條款(?:及細則)?約束|以實際條款為準", masked_base)
            if has_promo and not has_tnc:
                add(
                    "LEGAL-HK-001", has_promo.start(), has_promo.group(0),
                    "HK Trade Descriptions Ordinance (Cap. 362 s.13E)",
                    "Promotional offer trigger present without '條款及細則' disclosure reference.",
                    "Check applicable conditions and the approved terms reference.",
                )

    elif locale in ("en-US", "en-GB"):
        # US <-> UK spelling leakage (REVIEW rather than ERROR if capitalized proper noun like 'Rockefeller Centre')
        if locale == "en-US":
            spell_map = UK_SPELLINGS_IN_US
            spell_rule, spell_ref, src_label, dst_label = "SPELL-EN-001", "en-US orthography", "British English", "U.S."
        else:
            spell_map = US_SPELLINGS_IN_GB
            spell_rule, spell_ref, src_label, dst_label = "SPELL-GB-001", "en-GB orthography", "U.S. English", "British"

        if rule_enabled(spell_rule):
            rt = text_for_rule(spell_rule)
            proper_noun_roots = {
                "centre", "centres", "center", "centers", "programme", "programmes",
                "organisation", "organisations", "gray", "grey", "defence", "defense",
                "harbour", "harbor", "labour", "labor",
            }
            for bad_sp, good_sp in spell_map.items():
                for m in re.finditer(rf"\b{bad_sp}\b", rt, re.I):
                    word = m.group(0)
                    # Exempt SI absorbed radiation dose unit 'gray' (e.g., '2 gray') in en-GB
                    if locale == "en-GB" and bad_sp == "gray" and word.islower() and re.search(r"\d(?:\.\d+)?\s+$", rt[max(0, m.start() - 12):m.start()]):
                        continue
                    line_start = rt.rfind("\n", 0, m.start()) + 1
                    line_end = rt.find("\n", m.end())
                    line_str = rt[line_start: len(rt) if line_end == -1 else line_end]
                    title_case_line = len(re.findall(r"\b[A-Z][a-z]+", line_str)) >= 3 and not re.search(r"\b[a-z]{4,}\b", line_str)
                    is_proper_noun_candidate = (
                        not title_case_line
                        and bad_sp in proper_noun_roots
                        and word[0].isupper()
                        and (
                            bool(re.search(r"[A-Z][a-z]+\s+$", rt[max(0, m.start() - 25):m.start()]))
                            or bool(re.match(r"(?:['’]s)?\s+[A-Z][a-z]+", rt[m.end():m.end() + 25]))
                        )
                    )
                    if is_proper_noun_candidate:
                        sev = "REVIEW"
                    elif locale == "en-US" and bad_sp in US_SECONDARY_SPELLING_WARNS:
                        sev = "WARNING"
                    else:
                        sev = None
                    add(
                        spell_rule, m.start(), word,
                        spell_ref,
                        f"{src_label} spelling '{word}' detected in {locale} copy.",
                        f"Use {dst_label} spelling '{good_sp}' (ignore if part of an official proper noun).",
                        severity=sev,
                    )
            if locale == "en-GB":
                if gb_suffix == "-ize":
                    # Brand explicitly configured Oxford -ize house style: allow -ize and flag -ise drift
                    for ise_sp, ize_sp in OXFORD_ISE_IN_GB.items():
                        for m in re.finditer(rf"\b{ise_sp}\b", rt, re.I):
                            word = m.group(0)
                            add(
                                "SPELL-GB-001", m.start(), word,
                                "Brand Profile house style (Oxford -ize)",
                                f"'-ise' spelling '{word}' conflicts with brand profile en_gb_verb_suffix='-ize'.",
                                f"Use Oxford '-ize' spelling '{ize_sp}' per Brand Profile.",
                                severity="WARNING",
                            )
                else:
                    for ize_sp, ise_sp in OXFORD_IZE_IN_GB.items():
                        for m in re.finditer(rf"\b{ize_sp}\b", rt, re.I):
                            word = m.group(0)
                            add(
                                "SPELL-GB-001", m.start(), word,
                                "en-GB orthography (-ise vs. Oxford -ize)",
                                f"'-ize' spelling '{word}' found in en-GB copy (valid under Oxford house style).",
                                f"Use '{ise_sp}' if following -ise house style, or set house_style.en_gb_verb_suffix='-ize' in Brand Profile.",
                                severity="WARNING",
                            )

        if rule_enabled("PUNC-QUOTE-001") and quote_style in ("single", "double"):
            rt_q = text_for_rule("PUNC-QUOTE-001")
            balanced_en = _find_balanced_quote_spans(rt_q)
            outer_spans: list[tuple[int, int, str]] = []
            for qs, qe, op, _ in balanced_en:
                if op in ("“", "‘") and not any(ps < qs and qe < pe for ps, pe, _ in outer_spans):
                    outer_spans.append((qs, qe, op))
            for qs, qe, op in outer_spans:
                if quote_style == "single" and op == "“":
                    add(
                        "PUNC-QUOTE-001", qs, op,
                        "Brand Profile house style (single outer quotes)",
                        "Double outer quotation mark conflicts with house_style.quotation_marks='single'.",
                        "Use single outer quotation marks ‘...’.",
                        severity="WARNING",
                    )
                elif quote_style == "double" and op == "‘":
                    add(
                        "PUNC-QUOTE-001", qs, op,
                        "Brand Profile house style (double outer quotes)",
                        "Single outer quotation mark conflicts with house_style.quotation_marks='double'.",
                        "Use double outer quotation marks “...”.",
                        severity="WARNING",
                    )

        # Numeric date clarity check (PROTECTED — runs on masked_base, computes exact candidates, never hardcodes dates)
        for m in re.finditer(r"(?<![/\w-])(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|[12]\d|3[01])/(?:\d{2}|\d{4})(?![/\d])", masked_base):
            raw_dt = m.group(0)
            dt_parts = raw_dt.split("/")
            if raw_dt == "24/7/52":
                continue
            if len(dt_parts[2]) == 2:
                d_a, d_b, d_c = int(dt_parts[0]), int(dt_parts[1]), int(dt_parts[2])
                if (d_a == d_b == d_c) or (d_a + d_b + d_c == 100 and d_a % 5 == 0 and d_b % 5 == 0):
                    continue
            if re.search(r"\b(?:ports?|pins?|channels?|tiers?|models?)\s+$", masked_base[max(0, m.start() - 16):m.start()], re.I):
                continue
            tail = masked_base[m.end():m.end() + 18]
            if re.match(
                r"[\s-]*(?:GB|TB|MB|GHz|MHz|Mbps|Gbps|vCPU|cores?|kW|MW|W|kWh|Wh|Ah|mAh|kVA|V|A|Hz|L|mL|μL|uL|kg|g|mg|μg|mcg|mm|cm|m|km|mi|μm|um|m²|m2|bar|MPa|kPa|psi|rpm|hp|Nm|N·m|dB|ppm|°C|℃|oz|gal|lb|lbs|ft|in|liters?|litres?|seats?|users?|ports?|pins?|bits?|channels?|years?|months?|weeks?|days?|hours?|NPK)\b",
                tail,
                re.I,
            ):
                continue
            date_sev, date_msg, date_fix = _analyze_numeric_date(raw_dt, locale)
            add(
                "DATE-EN-001", m.start(), m.group(0),
                "PlainLanguage.gov / global date clarity",
                date_msg,
                date_fix,
                severity=date_sev,
            )

        # Sensory-only & vague links (WCAG — runs on masked_base unless explicitly rule-exempted)
        if rule_enabled("A11Y-EN-001"):
            rt = text_for_rule("A11Y-EN-001")
            for m in re.finditer(r"\bclick\s+here\b", rt, re.I):
                add(
                    "A11Y-EN-001", m.start(), m.group(0),
                    "W3C WCAG 2.4.4 (Link Purpose)",
                    "Check whether link purpose is clear from the label and accessible context.",
                    "Use descriptive action/destination link text.",
                )
        if rule_enabled("A11Y-EN-002"):
            rt = text_for_rule("A11Y-EN-002")
            for m in re.finditer(r"\b(?:green|red|blue|yellow|orange)\s+(?:button|link|icon|tab)\s+on\s+the\s+(?:right|left|top|bottom)\b", rt, re.I):
                add(
                    "A11Y-EN-002", m.start(), m.group(0),
                    "W3C WCAG 1.3.3 / 1.4.1",
                    "Sensory-only direction fails color-blind, screen-reader, and responsive mobile users.",
                    "Reference the control by its visible label instead of color/position.",
                )

        # FTC & UK CAP Code watchlist (PROTECTED — ALWAYS runs on masked_base, never masked by DNT)
        legal_rule = "LEGAL-US-001" if locale == "en-US" else "LEGAL-GB-001"
        for pat, ref in LEGAL_US_WATCHLIST:
            for m in re.finditer(pat, masked_base, re.I):
                add(
                    legal_rule, m.start(), m.group(0),
                    ref if locale == "en-US" else "UK claim review (CAP Code section 3)",
                    f"High-risk absolute/environmental/guarantee phrasing '{m.group(0)}'.",
                    "Substantiate proximately with verified scope or reframe to concrete mechanism.",
                )

        # AI slop density
        if rule_enabled("STYLE-SLOP-001"):
            rt = text_for_rule("STYLE-SLOP-001")
            lower_masked = rt.lower()
            en_hits = [p for p in EN_SLOP_PHRASES if p in lower_masked]
            if len(en_hits) >= 2:
                pos = lower_masked.find(en_hits[0])
                add(
                    "STYLE-SLOP-001", pos, ", ".join(en_hits[:4]),
                    "MarcomCraft Anti-Slop Principle",
                    f"Cluster of generic AI marketing clichés ({len(en_hits)} detected).",
                    "Replace hollow buzzwords with concrete buyer outcomes or product mechanisms.",
                )

    # --- 3. Glossary enforcement (all locales, run against URL/code-masked text with word boundaries) ---
    if dnt_terms or forbidden_variants or required or proof:
        for term in required:
            if not re.search(_dnt_pattern(term), masked_base):
                add("GLOSS-MISSING-001", 0, term, "Approved surface",
                    "Required visible term missing or changed. Check this release and placement.")
        if proof:
            occurrences: dict[str, list[int]] = {}
            proof_text = _strip_proof_invisible_spans(text)
            raw_lines = text.split("\n")
            proof_lines_split = proof_text.split("\n")
            offset = 0
            for raw_line, clean_line in zip(raw_lines, proof_lines_split):
                stripped = clean_line.strip()
                if stripped:
                    leading = len(raw_line) - len(raw_line.lstrip(" \t"))
                    occurrences.setdefault(stripped, []).append(offset + leading)
                offset += len(raw_line) + 1
            for expected in proof:
                positions = occurrences.get(expected, [])
                if len(positions) != 1:
                    add("PROOF-LINE-001", positions[1] if positions else 0,
                        expected, "Approved return proof",
                        f"Expected one exact approved line, found {len(positions)}. Check copy, anchor and note.")
        for term in dnt_terms:
            pat = _dnt_pattern(term)
            for m in re.finditer(pat, masked_base, re.I):
                if m.group(0) != term:
                    if "-" not in term and m.group(0).islower():
                        before_ch = masked_base[m.start() - 1] if m.start() > 0 else ""
                        right_compound = masked_base[m.start():m.end() + 20]
                        if COMMON_LOWER_HYPHEN_PREFIX_RE.match(right_compound) or (
                            before_ch == "-"
                            and m.start() >= 2
                            and masked_base[m.start() - 2].islower()
                            and term.lower() in COMMON_LOWER_HYPHEN_SUFFIX_WORDS
                        ):
                            continue
                    add(
                        "GLOSS-CASE-001", m.start(), m.group(0),
                        "User Brand Glossary (DNT)",
                        f"Glossary term '{term}' appears with incorrect casing '{m.group(0)}'.",
                        term,
                    )
        for bad in forbidden_variants:
            for m in re.finditer(_dnt_pattern(bad), masked_base, re.I):
                add(
                    "GLOSS-FORB-001", m.start(), m.group(0),
                    "User Brand Glossary",
                    f"Forbidden glossary variant '{bad}' detected.",
                    "Replace with approved glossary term.",
                )

    masked_src = mask_protected_spans(source_text)[0] if source_text is not None else ""
    cue = source_cue = None
    if parsed_offers or (not paired and source_text is not None):
        cue = CONTEXT_CUE.search(masked_base)
        source_cue = CONTEXT_CUE.search(masked_src) if not paired else None
        if cue or source_cue:
            add("OFFER-REVIEW-001", cue.start() if cue else 0, (cue or source_cue).group(),
                "Offer scope", "Check what the benefit applies to, purchase requirements and billing periods.",
                "Read both texts independently. Use paired facts for complex terms.")

    # --- 4. Paired facts replace text inference only for the supplied comparison mode. ---
    if paired:
        _compare_offers(offers["comparisons"], masked_src, masked_base, add)
    elif source_text is not None:
        src = _discount_mentions(masked_src, "en-US")
        dst = _discount_mentions(masked_base, locale)
        if not src:
            add("NUM-DISC-MAP-001", 0, "--source-file", "Source scope",
                "No supported English discount detected. Discount parity was not checked.",
                "Compare manually or provide paired facts.")
        else:
            expected = {m.pct_off for m in src}
            hint = _format_expected_pct_hint(expected, locale)
            if len({m.start for m in src}) > 1 and not parsed_offers:
                add("NUM-DISC-MAP-001", 0, "--source-file", "Product attribution",
                    "Multiple source discounts require individual product and condition checks.",
                    "Compare each offer separately or provide paired facts.")
            if not dst:
                add("NUM-DISC-MISS-001", 0, ", ".join(dict.fromkeys(m.raw for m in src)),
                    "Discount notation", "No matching numeric discount was detected in the target.",
                    f"Check the intended saving ({hint}).",
                    severity="REVIEW" if cue or source_cue or all(s.ambiguous for s in src) else None)
            for m in dst:
                matches = [s for s in src if abs(s.pct_off - m.pct_off) <= 1e-6]
                if not matches:
                    inverted = m.kind == "zh_pct_off" and any(abs(100 - m.pct_off - p) <= 1e-6 for p in expected)
                    msg = "Inverted savings percentage" if inverted else "Unexpected discount value"
                    add("NUM-DISC-001", m.start, m.raw, "Discount notation",
                        f"{msg} in '{m.raw}'. Expected {hint}.", "Check saving vs paid fraction.",
                        severity="REVIEW" if m.ambiguous or all(s.ambiguous for s in src) else None)
                elif m.ambiguous or all(s.ambiguous for s in matches):
                    add("OFFER-REVIEW-001", m.start, m.raw, "Savings basis",
                        "Check that the matching percentage refers to price on both sides.")
                elif all(s.has_ceiling for s in matches) and not m.has_ceiling:
                    add("NUM-DISC-QUAL-001", m.start, m.raw, "Discount notation",
                        f"Source uses 'up to' but '{m.raw}' has no ceiling qualifier.",
                        "Check the limit on the advertised saving.")
            if dst:
                for m in src:
                    if m.is_range and not any(
                        abs(d.pct_off - m.pct_off) <= 1e-6 for d in dst
                    ):
                        add("NUM-DISC-RANGE-001", dst[0].start, m.raw, "Discount range",
                            f"Missing endpoint {m.pct_off:g}% off.", f"Check both endpoints ({hint}).")

    # --- 5. Legacy offer lists check local numbers and supplied terms. ---
    if parsed_offers:
        product_spans = _find_product_spans(masked_base, parsed_offers, locale)
        multi_product = sum(1 for o in parsed_offers if o["product"]) > 1

        for offer in parsed_offers:
            oidx = offer["index"]
            prod_aliases = offer["product"]
            prod_label = prod_aliases[0] if prod_aliases else f"Offer #{oidx}"
            dtype = offer["discount_type"]
            vals = offer["values"]
            is_range = offer["is_range"]
            qual = offer["qualifier"]
            currency = offer["currency"]

            if prod_aliases:
                spans = product_spans.get(oidx, [])
                if not spans:
                    add(
                        "OFFER-PROD-001", 0, prod_label,
                        "Structured Offer Schema",
                        f"Offer product '{prod_label}' is missing from target copy.",
                        f"Include '{prod_label}' alongside its verified offer terms.",
                    )
                    continue
            else:
                spans = [(0, len(masked_base))]

            # Evaluate offer across all local spans for this product:
            # - A non-offer mention (e.g. headline) should not trigger OFFER-DISC-001 if another mention carries the offer.
            # - Any span carrying a mismatched discount triggers OFFER-MAP-001 immediately.
            expected_pcts = (
                tuple(round(100.0 - v * 10.0, 6) for v in vals)
                if dtype == "zhe"
                else (vals if dtype == "percentage_off" else ())
            )

            best_span_start, best_span_end = spans[0]
            span_text = masked_base[best_span_start:best_span_end]

            if dtype in ("percentage_off", "zhe"):
                span_discs = [
                    (s, e, masked_base[s:e], _discount_mentions(masked_base[s:e], locale, base_offset=s))
                    for s, e in spans
                ]
                active_spans = [entry for entry in span_discs if entry[3]]
                if not active_spans:
                    add(
                        "OFFER-DISC-001", best_span_start, prod_label,
                        "Structured Offer Schema",
                        f"No numeric discount found for '{prod_label}'.",
                        f"Expected {_format_expected_pct_hint(expected_pcts, locale)}.",
                        severity="REVIEW" if any(CONTEXT_CUE.search(seg) for _, _, seg, _ in span_discs) else None,
                    )
                else:
                    all_matched_eps: set[float] = set()
                    all_matched_discs: list[DiscountMention] = []
                    any_mismatched = False
                    # Pick first discount-bearing span as anchor for eligibility/plan checks
                    best_span_start, best_span_end, span_text, _ = active_spans[0]

                    for _, _, _, local_discs in active_spans:
                        for ld in local_discs:
                            hit = next((ep for ep in expected_pcts if abs(ld.pct_off - ep) <= 1e-6), None)
                            if hit is not None:
                                if ld.ambiguous:
                                    add("OFFER-REVIEW-001", ld.start, ld.raw, prod_label,
                                        "Check whether this saving applies to the stated product price.")
                                all_matched_eps.add(hit)
                                all_matched_discs.append(ld)
                            else:
                                any_mismatched = True
                                add(
                                    "OFFER-MAP-001", ld.start, ld.raw,
                                    "Structured Offer Schema",
                                    f"Found {ld.pct_off:g}% off near '{prod_label}'.",
                                    f"Check against {_format_expected_pct_hint(expected_pcts, locale)}.",
                                    severity="REVIEW" if ld.ambiguous else None,
                                )

                    if is_range and not any_mismatched:
                        missing_eps = [ep for ep in expected_pcts if not any(abs(m - ep) <= 1e-6 for m in all_matched_eps)]
                        if missing_eps:
                            d0 = active_spans[0][3][0]
                            add(
                                "OFFER-DISC-001", d0.start, d0.raw,
                                "Structured Offer Schema",
                                f"Range offer for '{prod_label}' omits endpoint(s): {_format_expected_pct_hint(missing_eps, locale)}.",
                                f"Include all range endpoints: {_format_expected_pct_hint(expected_pcts, locale)}.",
                            )

                    # Qualifier validation on matched discount(s)
                    if all_matched_discs:
                        if qual == "up_to":
                            if not any(ld.has_ceiling for ld in all_matched_discs):
                                d0 = all_matched_discs[0]
                                add(
                                    "OFFER-QUAL-001", d0.start, d0.raw,
                                    "Structured Offer Schema",
                                    f"Offer for '{prod_label}' requires an 'up_to' ceiling qualifier, but '{d0.raw}' is presented as fixed.",
                                    "Add a ceiling qualifier ('up to' in EN; '低至'/'最低'/'最高' in ZH).",
                                )
                        elif qual in ("from", "starting_at"):
                            if not any(ld.has_floor for ld in all_matched_discs):
                                d0 = all_matched_discs[0]
                                add(
                                    "OFFER-QUAL-001", d0.start, d0.raw,
                                    "Structured Offer Schema",
                                    f"Offer for '{prod_label}' requires a '{qual}' qualifier.",
                                    "Add a floor/starting qualifier ('from'/'starting at' in EN; '起'/'低至' in ZH).",
                                )
                        elif qual == "exact" and not is_range:
                            if any(ld.has_ceiling for ld in all_matched_discs):
                                d0 = all_matched_discs[0]
                                add(
                                    "OFFER-QUAL-001", d0.start, d0.raw,
                                    "Structured Offer Schema",
                                    f"Offer for '{prod_label}' is exact, but '{d0.raw}' carries a ceiling qualifier.",
                                    "Verify whether the discount is fixed or variable ('up to').",
                                    severity="REVIEW",
                                )
            else:
                # amount_off or fixed_price: match if any span for this product contains all expected amounts
                matched_amount_span = next(
                    (
                        (s, e, masked_base[s:e])
                        for s, e in spans
                        if all(_match_amount_in_span(masked_base[s:e], v, currency) for v in vals)
                    ),
                    None,
                )
                if matched_amount_span is None:
                    expected_str = ", ".join(f"{currency}{v:g}" for v in vals)
                    add(
                        "OFFER-DISC-001", best_span_start, prod_label,
                        "Structured Offer Schema",
                        f"Expected {dtype.replace('_', ' ')} ({expected_str}) not found for '{prod_label}'.",
                        f"Include exact verified amount ({expected_str}) with '{prod_label}'.",
                    )
                else:
                    best_span_start, best_span_end, span_text = matched_amount_span
                    amt_m = _find_amount_match(span_text, vals[0], currency)
                    amt_before = span_text[max(0, amt_m.start() - 18):amt_m.start()] if amt_m else span_text
                    amt_after = span_text[amt_m.end():min(len(span_text), amt_m.end() + 8)] if amt_m else ""
                    if qual == "up_to":
                        has_c = bool(
                            ZH_PCT_CEILING_RE.search(amt_before)
                            if locale.startswith("zh-")
                            else EN_CEILING_RE.search(amt_before)
                        )
                        if not has_c:
                            add(
                                "OFFER-QUAL-001", best_span_start, prod_label,
                                "Structured Offer Schema",
                                f"Offer for '{prod_label}' requires an 'up_to' ceiling qualifier.",
                                "Add 'up to' (EN) or '最高'/'至多' (ZH).",
                            )
                    elif qual in ("from", "starting_at"):
                        has_f = bool(
                            (ZH_FLOOR_RE.search(amt_before) or re.match(r"\s*起", amt_after))
                            if locale.startswith("zh-")
                            else re.search(r"\b(?:from|starting\s+at|as\s+low\s+as)\s*$", amt_before, re.I)
                        )
                        if not has_f:
                            add(
                                "OFFER-QUAL-001", best_span_start, prod_label,
                                "Structured Offer Schema",
                                f"Offer for '{prod_label}' requires a '{qual}' qualifier.",
                                "Add 'from'/'starting at' (EN) or '起' (ZH).",
                            )

            # Eligibility check
            if offer["eligibility"]:
                in_local = _contains_any_alias(span_text, offer["eligibility"], allow_en_plural=True)
                in_doc = in_local or _contains_any_alias(masked_base, offer["eligibility"], allow_en_plural=True)
                if not in_doc:
                    add(
                        "OFFER-ELIG-001", best_span_start, offer["eligibility"][0],
                        "Structured Offer Schema",
                        f"Required eligibility cue ({' / '.join(offer['eligibility'])}) for '{prod_label}' is missing from copy.",
                        f"State eligibility explicitly ({offer['eligibility'][0]}).",
                    )
                elif multi_product and not in_local:
                    add(
                        "OFFER-ELIG-001", best_span_start, offer["eligibility"][0],
                        "Structured Offer Schema",
                        f"Eligibility cue ({offer['eligibility'][0]}) appears elsewhere in the document, not in '{prod_label}'s local clause.",
                        f"Verify that eligibility clearly applies to '{prod_label}'.",
                        severity="REVIEW",
                    )

            # Plan / tier check
            if offer["plan"]:
                in_local = _contains_any_alias(span_text, offer["plan"], allow_en_plural=True)
                in_doc = in_local or _contains_any_alias(masked_base, offer["plan"], allow_en_plural=True)
                if not in_doc:
                    add(
                        "OFFER-PLAN-001", best_span_start, offer["plan"][0],
                        "Structured Offer Schema",
                        f"Required plan/tier scope ({' / '.join(offer['plan'])}) for '{prod_label}' is missing from copy.",
                        f"Specify qualifying plan/tier ({offer['plan'][0]}).",
                    )
                elif multi_product and not in_local:
                    add(
                        "OFFER-PLAN-001", best_span_start, offer["plan"][0],
                        "Structured Offer Schema",
                        f"Plan/tier scope ({offer['plan'][0]}) appears elsewhere in the document, not in '{prod_label}'s local clause.",
                        f"Verify that plan scope clearly applies to '{prod_label}'.",
                        severity="REVIEW",
                    )

            # Additional required conditions
            for cond in offer["conditions"]:
                in_local_c = _contains_any_alias(span_text, [cond], allow_en_plural=True)
                in_doc_c = in_local_c or _contains_any_alias(masked_base, [cond], allow_en_plural=True)
                if not in_doc_c:
                    add(
                        "OFFER-COND-001", best_span_start, cond,
                        "Structured Offer Schema",
                        f"Required offer condition '{cond}' for '{prod_label}' is missing from copy.",
                        f"Include required condition: '{cond}'.",
                    )
                elif multi_product and not in_local_c:
                    add(
                        "OFFER-COND-001", best_span_start, cond,
                        "Structured Offer Schema",
                        f"Condition '{cond}' appears elsewhere in the document, not in '{prod_label}'s local clause.",
                        f"Verify that '{cond}' clearly applies to '{prod_label}'.",
                        severity="REVIEW",
                    )

    findings.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 99), f.line, f.col))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MarcomCraft deterministic locale, brand-profile & offer linter.")
    parser.add_argument("--locale", required=True, choices=SUPPORTED_LOCALES + tuple(LOCALE_ALIASES.keys()), help="Target BCP 47 locale (en-UK accepted as alias for en-GB)")
    parser.add_argument("--file", help="Path to UTF-8 text/Markdown file to lint (reads stdin if omitted)")
    parser.add_argument("--register", default="formal", choices=("formal", "colloquial"), help="Register mode (used by zh-HK)")
    parser.add_argument("--glossary", help="JSON glossary with optional do_not_translate, forbidden_variants, required_terms, proof_lines, and rule_exemptions")
    parser.add_argument("--brand-profile", help="JSON Brand Profile with optional house_style, glossary, offers, disabled_rules, and rule_exemptions")
    parser.add_argument("--offers", help="JSON Offer Schema (list or {\"offers\": [...]}) for surface checks, or a comparisons object with --source-file for paired offer facts")
    parser.add_argument("--source-file", help="English discount text for surface checks, or source evidence in any language for comparisons")
    parser.add_argument("--ruleset", default="standard", choices=SUPPORTED_RULESETS, help="Severity profile: standard (default) or strict")
    parser.add_argument("--disable-rule", action="append", default=[], help="Disable non-protected style/lexicon rule ID(s) (repeatable or comma-separated)")
    parser.add_argument("--format", default="json", choices=("json", "text"), help="Output format")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any ERROR findings exist")
    args = parser.parse_args(argv)

    try:
        if args.file:
            text = Path(args.file).read_text(encoding="utf-8-sig")
        else:
            if sys.stdin.isatty():
                print("Error: --file was omitted and stdin is an interactive terminal. Pass --file <path> or pipe UTF-8 text.", file=sys.stderr)
                return 2
            text = sys.stdin.read()

        glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8-sig")) if args.glossary else None
        brand_profile = json.loads(Path(args.brand_profile).read_text(encoding="utf-8-sig")) if args.brand_profile else None
        offers_data = json.loads(Path(args.offers).read_text(encoding="utf-8-sig"), parse_float=Decimal) if args.offers else None
        if args.offers and offers_data is None:
            raise ValueError("--offers must contain an array or object.")
        source_text = Path(args.source_file).read_text(encoding="utf-8-sig") if args.source_file else None
        findings = lint_text(
            text,
            args.locale,
            register_mode=args.register,
            glossary=glossary,
            source_text=source_text,
            brand_profile=brand_profile,
            offers=offers_data,
            ruleset=args.ruleset,
            disabled_rules=args.disable_rule,
        )
    except (OSError, OverflowError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    errors = sum(1 for f in findings if f.severity == "ERROR")
    warnings = sum(1 for f in findings if f.severity == "WARNING")
    suggestions = sum(1 for f in findings if f.severity == "SUGGESTION")
    reviews = sum(1 for f in findings if f.severity == "REVIEW")

    norm_locale = LOCALE_ALIASES.get(args.locale, args.locale)
    payload = {
        "locale": norm_locale,
        "register": args.register,
        "ruleset": args.ruleset,
        "summary": {
            "errors": errors,
            "warnings": warnings,
            "suggestions": suggestions,
            "reviews": reviews,
            "pass": errors == 0,
            "needs_review": reviews > 0,
        },
        "findings": [asdict(f) for f in findings],
    }

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        status = "FAIL" if errors else "REVIEW" if reviews else "PASS"
        print(
            f"[{status}] locale={norm_locale} register={args.register} ruleset={args.ruleset} "
            f"errors={errors} reviews={reviews} warnings={warnings} suggestions={suggestions}"
        )
        for f in findings:
            fix = f" -> {f.suggested_fix}" if f.suggested_fix else ""
            print(f"  {f.severity:10s} {f.rule_id} L{f.line}:C{f.col} '{f.matched_text}': {f.message}{fix}")

    if args.strict and errors > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

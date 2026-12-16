#!/usr/bin/env python3
"""
MarcomCraft Deterministic Linter (marcom_lint.py)
Pure Python 3 stdlib — zero external dependencies.

Performs mechanical checks across en-US, en-GB, zh-CN, zh-HK, and zh-TW:
- Locale punctuation & quotation conventions
- Simplified / Traditional script contamination (strictly disjoint character sets)
- Context-guarded cross-Chinese regional lexical leakage
- Hong Kong register-mixing (Track A formal vs Track B colloquial)
- US vs UK spelling consistency (en-US & en-GB)
- Full-width Chinese punctuation spacing hygiene
- Discount math inversion (optional bilingual --source-file check, including decimals & Hanzi)
- Advisory regulatory watchlists & AI-slop cluster warnings
- Optional proof lines, required terms & DNT casing (--glossary glossary.json)

Advisory by design: outputs structured JSON or concise text so the agent or
editor resolves every finding with full contextual judgment.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


SUPPORTED_LOCALES = ("en-US", "en-GB", "zh-CN", "zh-HK", "zh-TW")
LOCALE_ALIASES = {"en-UK": "en-GB"}


@dataclass
class Finding:
    rule_id: str
    severity: str  # ERROR | WARN
    line: int
    col: int
    matched_text: str
    standard_ref: str
    message: str
    suggested_fix: str = ""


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


# Cross-locale lexical maps: term -> (suggested, note, optional_regex_override)
LEX_FORBIDDEN_IN_TW: dict[str, tuple[str, str, str | None]] = {
    "軟件": ("軟體", "Mainland/HK term; use 軟體 in zh-TW", None),
    "硬件": ("硬體", "Mainland/HK term; use 硬體 in zh-TW", None),
    "視頻": ("影片", "Mainland term; use 影片 in zh-TW", None),
    "網絡": ("網路", "Mainland/HK term; use 網路 in zh-TW", None),
    "默認": ("預設", "Mainland term; use 預設 in zh-TW", None),
    "打印": ("列印", "Mainland term; use 列印 in zh-TW", None),
    "服務器": ("伺服器", "Mainland term; use 伺服器 in zh-TW", None),
    "內存": ("記憶體", "Mainland term; use 記憶體 in zh-TW", r"(?<![體倉期國店館場境室庫箱包日年週月行戶缸槽管胞池桶罐卡帳賬腔區車瓶])內存(?![在款放儲液水料量壓額貨])"),
    "分辨率": ("解析度", "Mainland term; use 解析度 in zh-TW", None),
    "解像度": ("解析度", "Hong Kong term; use 解析度 in zh-TW", None),
    "激光": ("雷射", "Mainland/HK term; use 雷射 in zh-TW", None),
    "短信": ("簡訊", "Mainland term; use 簡訊 in zh-TW", None),
    "短訊": ("簡訊", "Hong Kong term; use 簡訊 in zh-TW", None),
    "二維碼": ("QR Code / 行動條碼", "Mainland/HK term; use QR Code in zh-TW", None),
    "激活": ("啟用", "Mainland term; use 啟用 in zh-TW", r"激活(?![酶免細抗膠蛋受離酵分炭碳原])"),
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
    "乾貨": ("實用重點", "Mainland internet slang; avoid in zh-TW", None),
    "厘米": ("公分", "Mainland/HK unit; use 公分 in zh-TW", None),
    "屏幕": ("螢幕", "Mainland term; use 螢幕 in zh-TW", None),
    "鏈接": ("連結", "Mainland term; use 連結 in zh-TW", None),
    "在線": ("線上", "Mainland term; use 線上 in zh-TW", r"(?<!現)在線(?![上下條性索路圈])"),
    "反饋": ("回饋", "Mainland term; use 回饋 in zh-TW", None),
    "數碼": ("數位", "Hong Kong term; use 數位 in zh-TW", None),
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
    "數位": ("數碼", "Taiwan term; use 數碼 in zh-HK", r"(?<![少多倒第幾小])數位"),
    "軟體": ("軟件", "Taiwan term; use 軟件 in zh-HK", None),
    "硬體": ("硬件", "Taiwan term; use 硬件 in zh-HK", None),
    "網路": ("網絡", "Taiwan term; use 網絡 in zh-HK", None),
    "視頻": ("影片", "Mainland term; use 影片 in zh-HK", None),
    "默認": ("預設", "Mainland term; use 預設 in zh-HK", None),
    "打印": ("列印", "Mainland term; use 列印 in zh-HK", None),
    "服務器": ("伺服器", "Mainland term; use 伺服器 in zh-HK", None),
    "內存": ("記憶體", "Mainland term; use 記憶體 in zh-HK", r"(?<![體倉期國店館場境室庫箱包日年週月行戶缸槽管胞池桶罐卡帳賬腔區車瓶])內存(?![在款放儲液水料量壓額貨])"),
    "分辨率": ("解像度", "Mainland term; use 解像度 in zh-HK", None),
    "短信": ("短訊", "Mainland term; use 短訊 in zh-HK", None),
    "激活": ("啟用", "Mainland term; use 啟用 in zh-HK", r"激活(?![酶免細抗膠蛋受離酵分炭碳原])"),
    "返現": ("現金回贈", "Mainland term; use 現金回贈 in zh-HK", None),
    "現金回饋": ("現金回贈", "Taiwan term; use 現金回贈 in zh-HK", None),
    "賦能": ("支援 / 協助", "Mainland buzzword; avoid in zh-HK", None),
    "抓手": ("關鍵", "Mainland buzzword; avoid in zh-HK", None),
    "閉環": ("完整流程", "Mainland buzzword; avoid in zh-HK", r"(?<![雙双])閉環(?![控制回收製程系統供應鏈循環])"),
    "乾貨": ("實用重點", "Mainland slang; avoid in zh-HK", None),
    "鏈接": ("連結", "Mainland term; use 連結 in zh-HK", None),
    "在線": ("網上", "Mainland term; use 網上 in zh-HK", r"(?<!現)在線(?![上下條性索路圈])"),
    "屏幕": ("熒幕 / 螢幕", "Mainland term; use 熒幕 or 螢幕 in zh-HK", None),
    "本機記憶體": ("裝置記憶體 / 本地記憶體", "Taiwan-leaning phrasing; prefer 裝置記憶體 in zh-HK", None),
}

LEX_FORBIDDEN_IN_CN: dict[str, tuple[str, str, str | None]] = {
    "软体": ("软件", "Taiwan term; use 软件 in zh-CN", None),
    "硬体": ("硬件", "Taiwan term; use 硬件 in zh-CN", None),
    "网路": ("网络", "Taiwan term; use 网络 in zh-CN", None),
    "伺服器": ("服务器", "HK/TW term; use 服务器 in zh-CN", None),
    "记忆体": ("内存", "HK/TW term; use 内存 in zh-CN", None),
    "列印": ("打印", "HK/TW term; use 打印 in zh-CN", None),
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
    ("冇", r"冇"),
    ("啲", r"啲"),
    ("咗", r"咗"),
    ("仲有", r"仲有"),
    ("搞掂", r"搞掂"),
    ("勁抵", r"勁抵"),
    ("着數", r"(?<![顯原名專看])(?:着|著)數"),
    ("畀你", r"畀你"),
    ("點樣", r"點樣"),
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

# Valid under Oxford (-ize) UK house style; emit advisory WARN rather than hard ERROR in en-GB.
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

HTML_TAG_NAMES = (
    "a|abbr|article|aside|b|blockquote|br|button|caption|code|dd|div|dl|dt|em|"
    "figcaption|figure|footer|form|h[1-6]|head|header|hr|html|i|iframe|img|input|"
    "label|li|link|main|mark|meta|nav|ol|option|p|pre|s|script|section|select|"
    "small|span|strong|style|sub|sup|svg|table|tbody|td|textarea|tfoot|th|thead|"
    "title|tr|u|ul"
)
HTML_TAG_RE = re.compile(rf"</?(?:{HTML_TAG_NAMES})(?:\s+[^>\n]*)?/?>", re.I)
ALLOWED_GLOSSARY_KEYS = frozenset({"do_not_translate", "forbidden_variants", "required_terms", "proof_lines"})
GLOSSARY_TYPO_KEYS = frozenset({"proof_line", "required_term", "forbidden_variant", "dnt"})

LEGAL_CN_WATCHLIST = [
    "国家级", "最高级", "最佳", "顶级", "极品", "极致", "绝无仅有",
    "史上最", "全网最", "100%有效", "根治", "包治", "药到病除",
]
LEGAL_CN_CONDITIONAL = [
    ("第一", ("第一季度", "第一时间", "第一步", "第一代", "第一次", "第一年", "第一阶段", "第一批", "第一线", "第一视角", "第一人称")),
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


def _blank_span(chars: list[str], start: int, end: int) -> None:
    for i in range(start, end):
        if chars[i] != "\n":
            chars[i] = "\x00"


def _dnt_pattern(term: str) -> str:
    esc = re.escape(term)
    if re.match(r"^[0-9]", term):
        esc = r"(?<![A-Za-z0-9_.\u00C0-\u024F])" + esc
    elif re.match(r"^[A-Za-z_\u00C0-\u024F]", term):
        esc = r"(?<![A-Za-z0-9_\u00C0-\u024F])" + esc
    elif re.match(r"^[$£€¥]", term):
        esc = r"(?<![A-Za-z\u00C0-\u024F])" + esc
    if re.search(r"[0-9]$", term):
        esc = esc + r"(?![A-Za-z0-9_\u00C0-\u024F]|\.\d|,\d)"
    elif re.search(r"[A-Za-z_\u00C0-\u024F]$", term):
        esc = esc + r"(?![A-Za-z0-9_\u00C0-\u024F])"
    return esc


def mask_protected_spans(text: str, dnt_terms: Iterable[str] = ()) -> tuple[str, str]:
    """Replace fenced code, inline code, HTML comments/tags, URLs, and emails with \\x00
    while preserving exact line/column offsets. Returns (masked_without_dnt, masked_with_dnt)."""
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
    # ASCII URLs (never consume following CJK characters or unmatched Markdown closing parens)
    for m in re.finditer(r"https?://[A-Za-z0-9._~:/?#\[\]@!$&'*+,;=%-]+", text):
        end = m.end()
        while end > m.start() and text[end - 1] in ".,;:!?)":
            if text[end - 1] == ")" and text[m.start():end - 1].count("(") > text[m.start():end - 1].count(")"):
                break
            end -= 1
        _blank_span(chars, m.start(), end)
    # Emails
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        _blank_span(chars, m.start(), m.end())
    # Real HTML opening/closing tags only (avoid masking math/template expressions like R<T and colour>grey)
    for m in HTML_TAG_RE.finditer(text):
        _blank_span(chars, m.start(), m.end())

    masked_without_dnt = "".join(chars)

    # User DNT terms (mask case-insensitively so wrong-cased DNT triggers GLOSS-CASE-001 without conflicting SPELL-*)
    for term in dnt_terms:
        if isinstance(term, str) and term:
            pat = _dnt_pattern(term)
            for m in re.finditer(pat, masked_without_dnt, re.I):
                _blank_span(chars, m.start(), m.end())

    return masked_without_dnt, "".join(chars)


def _strip_proof_invisible_spans(text: str) -> str:
    """Remove fenced code, HTML comments, inline code, and real HTML tags while keeping
    newlines and visible URLs/emails intact for exact-line proof matching."""
    def keep_newlines(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    cleaned = re.sub(r"```[\s\S]*?```", keep_newlines, text)
    cleaned = re.sub(r"<!--[\s\S]*?-->", keep_newlines, cleaned)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    cleaned = HTML_TAG_RE.sub("", cleaned)
    return cleaned


def offset_to_line_col(text: str, offset: int) -> tuple[int, int]:
    line = text.count("\n", 0, offset) + 1
    last_nl = text.rfind("\n", 0, offset)
    col = offset - last_nl
    return line, col


def _extract_glossary_lists(glossary: dict | None) -> tuple[list[str], ...]:
    if glossary is None:
        return [], [], [], []
    if not isinstance(glossary, dict):
        raise ValueError("Glossary JSON root must be an object.")
    if "glossary" in glossary:
        inner = glossary["glossary"]
        if not isinstance(inner, dict):
            raise ValueError("Nested glossary must be an object.")
        mixed = sorted(ALLOWED_GLOSSARY_KEYS & set(glossary.keys()))
        if mixed:
            raise ValueError(f"Do not mix top-level and nested glossary check keys: {', '.join(mixed)}.")
        unknown_nested = sorted(set(inner.keys()) - ALLOWED_GLOSSARY_KEYS)
        if unknown_nested:
            raise ValueError(f"Unknown key(s) inside nested glossary: {', '.join(unknown_nested)}.")
    else:
        inner = glossary
        typos = sorted(GLOSSARY_TYPO_KEYS & set(inner.keys()))
        if typos:
            raise ValueError(f"Unrecognized glossary key(s): {', '.join(typos)}. Expected one of: {', '.join(sorted(ALLOWED_GLOSSARY_KEYS))}.")

    def strings(key: str) -> list[str]:
        values = inner.get(key, [])
        if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
            raise ValueError(f"{key} must be a list of strings.")
        if key in ("proof_lines", "required_terms", "forbidden_variants") and any(
            not x.strip() or len(x.splitlines()) != 1 or x != x.strip() for x in values
        ):
            raise ValueError(f"{key} entries must be nonempty, trimmed single lines.")
        return list(dict.fromkeys(x for x in values if x))

    return tuple(strings(key) for key in (
        "do_not_translate", "forbidden_variants", "required_terms", "proof_lines"
    ))


def lint_text(
    text: str,
    locale: str,
    register_mode: str = "formal",
    glossary: dict | None = None,
    source_text: str | None = None,
) -> list[Finding]:
    locale = LOCALE_ALIASES.get(locale, locale)
    if locale not in SUPPORTED_LOCALES:
        raise ValueError(f"Unsupported locale '{locale}'. Supported: {', '.join(SUPPORTED_LOCALES)}")

    findings: list[Finding] = []
    dnt_terms, forbidden_variants, required, proof = _extract_glossary_lists(glossary)

    masked_no_dnt, masked = mask_protected_spans(text, dnt_terms=dnt_terms)

    def add(rule_id: str, severity: str, offset: int, matched: str, ref: str, msg: str, fix: str = "") -> None:
        ln, col = offset_to_line_col(text, offset)
        findings.append(Finding(rule_id, severity, ln, col, matched, ref, msg, fix))

    # --- 1. Chinese locales shared mechanical rules ---
    if locale.startswith("zh-"):
        # Half-width punctuation directly after Hanzi (excluding file extensions like 白皮书.pdf)
        for m in re.finditer(r"[\u4e00-\u9fff][,\.!\?;:]", masked):
            if m.group(0)[1] == "." and re.match(r"[A-Za-z0-9]{1,5}\b", masked[m.end():]):
                continue
            add(
                "PUNC-HALF-001", "ERROR", m.start() + 1, m.group(0),
                "GB/T 15834-2011 / TW MOE / W3C clreq",
                f"Half-width punctuation '{m.group(0)[1]}' directly follows Hanzi.",
                "Replace with full-width Chinese punctuation (，。！？；：).",
            )

        # Space directly before/after full-width CJK punctuation (excluding curved Western quotes “”)
        for m in re.finditer(
            r"(?<=[^\n \x00])[ ]+[，。！？；：、（）「」『』《》]|[，。！？；：、（）「」『』《》][ ]+(?=[^\n \x00])",
            masked,
        ):
            snippet = m.group(0)
            start = max(0, m.start() - 1)
            end = min(len(masked), m.end() + 1)
            window = masked[start:end]
            if re.search(r"[\u4e00-\u9fff]", window) and not re.search(r"[*#|>\-]", window):
                add(
                    "PUNC-SPACE-001", "WARN", m.start(), snippet,
                    "W3C clreq",
                    "Unnecessary ASCII space adjacent to full-width Chinese punctuation.",
                    "Remove spaces immediately next to full-width Chinese punctuation.",
                )

        # Spaced single em-dash used as parenthetical break in CJK (note: unspaced 北京—上海 is valid per GB/T 15834 §4.13 / TW MOE)
        for m in re.finditer(r"[\u4e00-\u9fff][ ]+(?<!—)—(?!—)[ ]+[\u4e00-\u9fff]", masked):
            add(
                "PUNC-DASH-001", "WARN", m.start(), m.group(0),
                "GB/T 15834-2011 / TW MOE",
                "Spaced single em-dash ' — ' used inside Chinese prose (unspaced '—' is for ranges; '——' is for interruption/explanation).",
                "Use double em-dash '——' (U+2014 x 2) without spaces, or '：'.",
            )

        # ASCII ellipsis next to CJK
        for m in re.finditer(r"[\u4e00-\u9fff](?:\.\.\.|。。。)", masked):
            sev = "WARN" if (locale == "zh-HK" and register_mode == "colloquial") else "ERROR"
            add(
                "PUNC-ELLIP-001", sev, m.start(), m.group(0),
                "GB/T 15834-2011 / TW MOE",
                "Non-standard ellipsis next to Chinese characters.",
                "Use six-dot Chinese ellipsis '……' (U+2026 x 2).",
            )

        # Awkward English scale calque (e.g. 10百万)
        for m in re.finditer(r"\d+\s*百[万萬]", masked):
            add(
                "NUM-SCALE-001", "WARN", m.start(), m.group(0),
                "GB/T 15835-2011 / CLDR zh",
                "Direct English million-scale calque ('百万').",
                "Convert to 万/萬 or 亿/億 grouping (e.g., 10百万 -> 1,000万).",
            )

        # Pronoun consistency (你 vs 您), ignoring direct quotes and idioms like 你我 / 迷你
        cleaned_pron = re.sub(r"你我|迷你|“[^”\n]*”|「[^」\n]*」", lambda m: " " * len(m.group(0)), masked)
        has_ni = re.search(r"你", cleaned_pron)
        has_nin = re.search(r"您", cleaned_pron)
        if has_ni and has_nin:
            add(
                "PRON-ZH-001", "WARN", has_nin.start(), "你 / 您",
                "Editorial register consistency",
                "Document mixes second-person pronouns '你' and '您'.",
                "Verify whether this is an intentional layer shift (e.g., dialogue vs. terms) or unintentional register drift.",
            )

        # Percentage range missing first % across Chinese locales (ignore 0-100% or hyphenated model numbers)
        for m in re.finditer(r"(?<![%\w-])([1-9]\d*(?:\.\d+)?)\s*[–—~-]\s*\d+(?:\.\d+)?%", masked):
            add(
                "NUM-PCT-001", "WARN", m.start(), m.group(0),
                "GB/T 15835-2011 / Chinese numeric clarity",
                "Percentage range omits the first '%' sign.",
                "Include both '%' signs (e.g., 20%–30% or 20%至30%).",
            )

        # Discount direction error: 高达/高達 + X折
        for m in re.finditer(r"高[达達]\s*(?:\d(?:\.\d{1,2})?|\d{2}|[零〇一二兩两三四五六七八九]{1,2})\s*折(?![叠疊合算舊旧扣價价頁页線线弯彎射损損断斷屏伞傘臂门門角痕边邊梯])", masked):
            add(
                "NUM-DISC-DIR-001", "ERROR", m.start(), m.group(0),
                "Chinese commercial discount convention",
                "Inverted discount direction: lower 折 means deeper discount.",
                "Use '低至 X 折' (zh-HK/zh-CN) or '最低 X 折' (zh-TW).",
            )

    # --- 2. Locale-specific checks ---
    if locale == "zh-CN":
        # Corner quotes in horizontal zh-CN
        for m in re.finditer(r"[「」『』]", masked):
            add(
                "PUNC-QUOTE-002", "ERROR", m.start(), m.group(0),
                "GB/T 15834-2011",
                "Corner bracket quotation mark used in horizontal zh-CN prose.",
                "Use curved quotation marks “...” and ‘...’.",
            )
        # Traditional-only chars in zh-CN
        for m in re.finditer(f"[{''.join(sorted(TRAD_ONLY_STRICT))}]", masked):
            add(
                "SCRIPT-MIX-001", "ERROR", m.start(), m.group(0),
                "GB/T 15834 / Simplified Chinese script purity",
                f"Traditional character '{m.group(0)}' found in zh-CN text.",
                "Convert to standard Simplified Chinese character.",
            )
        # Forbidden TW/HK lexicon
        for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_CN.items():
            pat = pat_override or re.escape(term)
            for m in re.finditer(pat, masked):
                add("LEX-CN-001", "ERROR", m.start(), term, "Mainland zh-CN lexicon", note, fix)
        # PRC Ad Law watchlist
        for term in LEGAL_CN_WATCHLIST:
            for m in re.finditer(re.escape(term), masked):
                add(
                    "LEGAL-CN-001", "WARN", m.start(), term,
                    "PRC Advertising Law Art. 9 / 17",
                    f"High-risk superlative or medical claim '{term}' detected.",
                    "Remove absolute/medical phrasing or substantiate within strict statutory boundaries.",
                )
        for term, allow_list in LEGAL_CN_CONDITIONAL:
            for m in re.finditer(re.escape(term), masked):
                ctx = masked[max(0, m.start() - 2): min(len(masked), m.end() + 5)]
                if not any(ok in ctx for ok in allow_list):
                    add(
                        "LEGAL-CN-001", "WARN", m.start(), term,
                        "PRC Advertising Law Art. 9(3) / SAMR 2023",
                        f"Potential absolute term '{term}' detected; verify whether factual ordinal or prohibited superlative.",
                        "Scope explicitly or replace with concrete verifiable specification.",
                    )
        # CN AI slop density
        slop_hits = [p for p in CN_SLOP_PHRASES if p in masked]
        if len(slop_hits) >= 2:
            first_pos = masked.find(slop_hits[0])
            add(
                "STYLE-SLOP-001", "WARN", first_pos, ", ".join(slop_hits[:4]),
                "MarcomCraft Anti-Slop Principle",
                f"Cluster of hollow corporate/internet clichés ({len(slop_hits)} found).",
                "Replace abstract buzzwords with concrete mechanisms or buyer outcomes.",
            )

    elif locale in ("zh-TW", "zh-HK"):
        # Curved quotes wrapping CJK characters in zh-TW / zh-HK (allow pure English spans like “Best Design Tool”)
        quote_ref = "Taiwan MOE 《重訂標點符號手冊》" if locale == "zh-TW" else "Hong Kong Traditional publishing / W3C clreq"
        paired_quote_spans: list[tuple[int, int]] = []
        for m in re.finditer(r"“([^”\n]*)”|‘([^’\n]*)’", masked):
            paired_quote_spans.append((m.start(), m.end()))
            inner = m.group(1) if m.group(1) is not None else m.group(2)
            if re.search(r"[\u4e00-\u9fff]", inner or ""):
                add(
                    "PUNC-QUOTE-001", "ERROR", m.start(), m.group(0)[0],
                    quote_ref,
                    f"Curved quotation mark used around Chinese text in {locale} prose.",
                    "Use corner brackets 「...」 and 『...』.",
                )
        # Also catch stray/unpaired curved quotes adjacent to CJK
        for m in re.finditer(r"[“”‘’]", masked):
            if any(s <= m.start() < e for s, e in paired_quote_spans):
                continue
            win = masked[max(0, m.start() - 1): min(len(masked), m.end() + 1)]
            if re.search(r"[\u4e00-\u9fff]", win):
                add(
                    "PUNC-QUOTE-001", "ERROR", m.start(), m.group(0),
                    quote_ref,
                    f"Curved quotation mark used adjacent to Chinese text in {locale} prose.",
                    "Use corner brackets 「...」 and 『...』.",
                )

        # Simplified-only chars in zh-TW / zh-HK
        script_ref = "Taiwan MOE Traditional Chinese script purity" if locale == "zh-TW" else "Hong Kong Traditional Chinese script purity"
        for m in re.finditer(f"[{''.join(sorted(SIMP_ONLY_STRICT))}]", masked):
            add(
                "SCRIPT-MIX-001", "ERROR", m.start(), m.group(0),
                script_ref,
                f"Simplified character '{m.group(0)}' found in {locale} text.",
                "Convert to standard Traditional Chinese character.",
            )

        if locale == "zh-TW":
            for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_TW.items():
                pat = pat_override or re.escape(term)
                for m in re.finditer(pat, masked):
                    add("LEX-TW-001", "ERROR", m.start(), term, "NAER / zh-TW lexicon", note, fix)
            # Mainland corporate buzzword '落地' advisory (excluding physical compounds like 落地窗/航班落地)
            for m in re.finditer(r"落地(?![窗燈鏡簽籤櫃架扇衣機後時])", masked):
                add(
                    "LEX-TW-002", "WARN", m.start(), "落地",
                    "Taiwan commercial register",
                    "'落地' as corporate jargon reads unnatural in Taiwan copy (physical uses like 落地窗 are fine).",
                    "Consider '落實', '如期推進', or '實際執行'.",
                )
            for term in LEGAL_TW_WATCHLIST:
                for m in re.finditer(re.escape(term), masked):
                    add(
                        "LEGAL-TW-001", "WARN", m.start(), term,
                        "Taiwan Fair Trade Act Art. 21",
                        f"High-risk superlative or efficacy claim '{term}'.",
                        "Cite objective third-party survey with date/scope or soften claim.",
                    )
        else:  # zh-HK
            for term, (fix, note, pat_override) in LEX_FORBIDDEN_IN_HK.items():
                pat = pat_override or re.escape(term)
                for m in re.finditer(pat, masked):
                    add("LEX-HK-001", "ERROR", m.start(), term, "Hong Kong zh-HK lexicon", note, fix)
            for tw_form, hk_form, note in HK_EDB_ORTHO_WARNS:
                for m in re.finditer(re.escape(tw_form), masked):
                    add("ORTHO-HK-001", "WARN", m.start(), tw_form, "HK EDB 《常用字字形表》", note, hk_form)
            if register_mode == "formal":
                for label, pat in HK_CANTONESE_PATTERNS:
                    for m in re.finditer(pat, masked):
                        add(
                            "REG-HK-001", "ERROR", m.start(), m.group(0),
                            "Hong Kong Track A Formal Written Chinese",
                            f"Colloquial Cantonese token '{m.group(0)}' found in formal zh-HK copy.",
                            "Replace with standard formal Hong Kong written Chinese.",
                        )
            # Cap. 362 promotional offer check (ignore standalone SaaS '免費試用' / '免費下載')
            cleaned_promo = re.sub(r"免費(?:試用|下載|註冊|開戶|更新|升級)", lambda m: " " * len(m.group(0)), masked)
            has_promo = re.search(r"免費|回贈|原價|優惠", cleaned_promo)
            has_tnc = re.search(r"條款(?:及|與)?細則|受(?:有關|相關)?條款(?:及細則)?約束|以實際條款為準", masked)
            if has_promo and not has_tnc:
                add(
                    "LEGAL-HK-001", "WARN", has_promo.start(), has_promo.group(0),
                    "HK Trade Descriptions Ordinance (Cap. 362 s.13E)",
                    "Promotional offer trigger present without '條款及細則' disclosure reference.",
                    "Check applicable conditions and the approved terms reference.",
                )

    elif locale in ("en-US", "en-GB"):
        # US <-> UK spelling leakage (warn rather than error if capitalized proper noun like 'Rockefeller Centre')
        if locale == "en-US":
            spell_map = UK_SPELLINGS_IN_US
            spell_rule, spell_ref, src_label, dst_label = "SPELL-EN-001", "en-US orthography", "British English", "U.S."
        else:
            spell_map = US_SPELLINGS_IN_GB
            spell_rule, spell_ref, src_label, dst_label = "SPELL-GB-001", "en-GB orthography", "U.S. English", "British"
        for bad_sp, good_sp in spell_map.items():
            for m in re.finditer(rf"\b{bad_sp}\b", masked, re.I):
                word = m.group(0)
                line_start = masked.rfind("\n", 0, m.start()) + 1
                line_end = masked.find("\n", m.end())
                line_str = masked[line_start: len(masked) if line_end == -1 else line_end]
                title_case_line = len(re.findall(r"\b[A-Z][a-z]+", line_str)) >= 3 and not re.search(r"\b[a-z]{4,}\b", line_str)
                is_proper_noun_candidate = (
                    not title_case_line
                    and bad_sp in {"centre", "centres", "center", "centers", "programme", "programmes", "organisation", "organisations"}
                    and word[0].isupper()
                    and m.start() > 0
                    and masked[m.start() - 1] == " "
                    and bool(re.search(r"[A-Z][a-z]+\s+$", masked[max(0, m.start() - 25):m.start()]))
                )
                sev = "WARN" if is_proper_noun_candidate else "ERROR"
                add(
                    spell_rule, sev, m.start(), word,
                    spell_ref,
                    f"{src_label} spelling '{word}' detected in {locale} copy.",
                    f"Use {dst_label} spelling '{good_sp}' (ignore if part of an official proper noun).",
                )
        if locale == "en-GB":
            for ize_sp, ise_sp in OXFORD_IZE_IN_GB.items():
                for m in re.finditer(rf"\b{ize_sp}\b", masked, re.I):
                    word = m.group(0)
                    add(
                        "SPELL-GB-001", "WARN", m.start(), word,
                        "en-GB orthography (-ise vs. Oxford -ize)",
                        f"'-ize' spelling '{word}' found in en-GB copy (valid under Oxford house style).",
                        f"Use '{ise_sp}' if following -ise house style, or keep consistent Oxford -ize.",
                    )
        # Ambiguous numeric date MM/DD/YY or DD/MM/YYYY (exclude RAM/spec ratios like 4/8/16 GB)
        for m in re.finditer(r"\b(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|[12]\d|3[01])/(?:\d{2}|\d{4})\b", masked):
            tail = masked[m.end():m.end() + 14]
            if re.match(
                r"[\s-]*(?:GB|TB|MB|GHz|MHz|Mbps|Gbps|vCPU|cores|kW|MW|W|kWh|Wh|Ah|mAh|kVA|V|A|Hz|L|mL|μL|uL|kg|g|mg|μg|mcg|mm|cm|m|km|mi|μm|um|m²|m2|bar|MPa|kPa|psi|rpm|hp|Nm|N·m|dB|ppm|°C|℃|oz|gal|lb|lbs|ft|in|liter|litre|seats|users|ports|port|channels|years|months|days)\b",
                tail,
                re.I,
            ):
                continue
            date_ex = "5 April 2026" if locale == "en-GB" else "April 5, 2026"
            add(
                "DATE-EN-001", "WARN", m.start(), m.group(0),
                "PlainLanguage.gov / global date clarity",
                f"Ambiguous numeric date '{m.group(0)}' (MM/DD vs DD/MM confusion).",
                f"Spell out the month and four-digit year (e.g., {date_ex}).",
            )
        # Sensory-only & vague links (WCAG)
        for m in re.finditer(r"\bclick\s+here\b", masked, re.I):
            add(
                "A11Y-EN-001", "WARN", m.start(), m.group(0),
                "W3C WCAG 2.4.4 (Link Purpose)",
                "Check whether link purpose is clear from the label and accessible context.",
                "Use descriptive action/destination link text.",
            )
        for m in re.finditer(r"\b(?:green|red|blue|yellow|orange)\s+(?:button|link|icon|tab)\s+on\s+the\s+(?:right|left|top|bottom)\b", masked, re.I):
            add(
                "A11Y-EN-002", "WARN", m.start(), m.group(0),
                "W3C WCAG 1.3.3 / 1.4.1",
                "Sensory-only direction fails color-blind, screen-reader, and responsive mobile users.",
                "Reference the control by its visible label instead of color/position.",
            )
        # FTC & accuracy watchlist
        legal_rule = "LEGAL-US-001" if locale == "en-US" else "LEGAL-GB-001"
        for pat, ref in LEGAL_US_WATCHLIST:
            for m in re.finditer(pat, masked, re.I):
                add(
                    legal_rule, "WARN", m.start(), m.group(0),
                    ref if locale == "en-US" else "UK claim review (CAP Code section 3)",
                    f"High-risk absolute/environmental/guarantee phrasing '{m.group(0)}'.",
                    "Substantiate proximately with verified scope or reframe to concrete mechanism.",
                )
        # AI slop density
        lower_masked = masked.lower()
        en_hits = [p for p in EN_SLOP_PHRASES if p in lower_masked]
        if len(en_hits) >= 2:
            pos = lower_masked.find(en_hits[0])
            add(
                "STYLE-SLOP-001", "WARN", pos, ", ".join(en_hits[:4]),
                "MarcomCraft Anti-Slop Principle",
                f"Cluster of generic AI marketing clichés ({len(en_hits)} detected).",
                "Replace hollow buzzwords with concrete buyer outcomes or product mechanisms.",
            )

    # --- 3. Glossary enforcement (all locales, run against URL/code-masked text with word boundaries) ---
    if glossary:
        for term in required:
            if not re.search(_dnt_pattern(term), masked_no_dnt):
                add("GLOSS-MISSING-001", "ERROR", 0, term, "Approved surface",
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
                    add("PROOF-LINE-001", "ERROR", positions[1] if positions else 0,
                        expected, "Approved return proof",
                        f"Expected one exact approved line, found {len(positions)}. Check copy, anchor and note.")
        for term in dnt_terms:
            pat = _dnt_pattern(term)
            for m in re.finditer(pat, masked_no_dnt, re.I):
                if m.group(0) != term:
                    add(
                        "GLOSS-CASE-001", "ERROR", m.start(), m.group(0),
                        "User Brand Glossary (DNT)",
                        f"Glossary term '{term}' appears with incorrect casing '{m.group(0)}'.",
                        term,
                    )
        for bad in forbidden_variants:
            for m in re.finditer(_dnt_pattern(bad), masked_no_dnt, re.I):
                add(
                    "GLOSS-FORB-001", "ERROR", m.start(), m.group(0),
                    "User Brand Glossary",
                    f"Forbidden glossary variant '{bad}' detected.",
                    "Replace with approved glossary term.",
                )

    # --- 4. Optional bilingual discount math check (EN source -> ZH target) ---
    if source_text and locale.startswith("zh-"):
        src_pcts: list[float] = []
        # Extract both endpoints of ranges (e.g., "15%–25% off", "Save 15% to 25%") as well as single percentages.
        for m in re.finditer(
            r"(?:(?<![\d.])(\d+(?:\.\d+)?)%?\s*(?:[–—~-]|\bto\b)\s*(\d+(?:\.\d+)?)%\s*off\b"
            r"|(?<![\d.])(\d+(?:\.\d+)?)%\s*off\b"
            r"|\bsave\s+(?:up\s+to\s+)?(\d+(?:\.\d+)?)%?\s*(?:[–—~-]|\bto\b)\s*(\d+(?:\.\d+)?)%"
            r"|\bsave\s+(?:up\s+to\s+)?(\d+(?:\.\d+)?)%)",
            source_text,
            re.I,
        ):
            for grp in m.groups():
                if grp is not None:
                    val = float(grp)
                    if 0 <= val <= 100:
                        src_pcts.append(val)
        if src_pcts:
            expected_zhes = {(100.0 - p) / 10.0 for p in src_pcts}
            target_discounts = []
            # Arabic numeral 折, including decimal and compact two-digit forms.
            for m in re.finditer(r"(?<![\d.])(\d(?:\.\d{1,2})?|\d{2})\s*折(?![叠疊合算舊旧扣價价頁页線线弯彎射损損断斷屏伞傘臂门門角痕边邊梯])", masked):
                raw = m.group(1)
                zhe = float(raw) / 10.0 if (len(raw) == 2 and "." not in raw and raw != "10") else float(raw)
                target_discounts.append((m, zhe))
            # Hanzi shorthand: 八折, 八五折, 八八折, 零折.
            for m in re.finditer(r"(?<![零〇一二兩两三四五六七八九十百點点])([零〇一二兩两三四五六七八九])([零〇一二兩两三四五六七八九]?)\s*折(?![叠疊合算舊旧扣價价頁页線线弯彎射损損断斷屏伞傘臂门門角痕边邊梯])", masked):
                zhe = HANZI_DIGITS[m.group(1)] + (HANZI_DIGITS[m.group(2)] / 10 if m.group(2) else 0)
                target_discounts.append((m, zhe))
            for m, zhe in target_discounts:
                if not any(abs(zhe - exp) <= 1e-6 for exp in expected_zhes):
                    add(
                        "NUM-DISC-001", "ERROR", m.start(), m.group(0),
                        "Cross-lingual discount math parity",
                        f"Discount '{m.group(0)}' does not match a detected source off-percentage.",
                        "Expected one of: " + ", ".join(f"{v:g} 折" for v in sorted(expected_zhes)) + ". Check offer context.",
                    )
            if len(expected_zhes) > 1 and target_discounts:
                m, _ = target_discounts[0]
                add(
                    "NUM-DISC-MAP-001", "WARN", m.start(), m.group(0),
                    "Cross-lingual discount offer mapping",
                    "Multiple distinct source discounts: numeric matching cannot verify product-to-offer alignment.",
                    "Check each target discount against its source product, eligibility and conditions.",
                )

    findings.sort(key=lambda f: (0 if f.severity == "ERROR" else 1, f.line, f.col))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MarcomCraft deterministic locale & editorial linter.")
    parser.add_argument("--locale", required=True, choices=SUPPORTED_LOCALES + tuple(LOCALE_ALIASES.keys()), help="Target BCP 47 locale (en-UK accepted as alias for en-GB)")
    parser.add_argument("--file", help="Path to UTF-8 text/Markdown file to lint (reads stdin if omitted)")
    parser.add_argument("--register", default="formal", choices=("formal", "colloquial"), help="Register mode (used by zh-HK)")
    parser.add_argument("--glossary", help="JSON glossary with optional required_terms and proof_lines for one surface")
    parser.add_argument("--source-file", help="Optional source EN file for cross-lingual discount math check")
    parser.add_argument("--format", default="json", choices=("json", "text"), help="Output format")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any ERROR findings exist")
    args = parser.parse_args(argv)

    try:
        if args.file:
            text = Path(args.file).read_text(encoding="utf-8")
        else:
            if sys.stdin.isatty():
                print("Error: --file was omitted and stdin is an interactive terminal. Pass --file <path> or pipe UTF-8 text.", file=sys.stderr)
                return 2
            text = sys.stdin.read()

        glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8")) if args.glossary else None
        source_text = Path(args.source_file).read_text(encoding="utf-8") if args.source_file else None
        findings = lint_text(text, args.locale, register_mode=args.register, glossary=glossary, source_text=source_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    errors = sum(1 for f in findings if f.severity == "ERROR")
    warnings = sum(1 for f in findings if f.severity == "WARN")

    norm_locale = LOCALE_ALIASES.get(args.locale, args.locale)
    payload = {
        "locale": norm_locale,
        "register": args.register,
        "summary": {"errors": errors, "warnings": warnings, "pass": errors == 0},
        "findings": [asdict(f) for f in findings],
    }

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if errors == 0 else "FAIL"
        print(f"[{status}] locale={norm_locale} register={args.register} errors={errors} warnings={warnings}")
        for f in findings:
            fix = f" -> {f.suggested_fix}" if f.suggested_fix else ""
            print(f"  {f.severity:5s} {f.rule_id} L{f.line}:C{f.col} '{f.matched_text}': {f.message}{fix}")

    if args.strict and errors > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Check punctuation and CJK/Latin mixing in prose, by locale.

Flags half-width punctuation inside CJK sentences (including across a markdown
emphasis marker, so `**标签**:` is caught), a comma or semicolon glued to the
next Latin letter, half-width parens hugging a Han char, missing or wrong
spacing between CJK and Latin, and em/en dashes. Skips fenced code blocks,
inline code, URLs, and markdown links so punctuation that belongs to code is
never flagged.

Run as: python3 check_punctuation.py [--lang LANG] [--fix] [FILE]
  --lang  zh | en | ja | auto   (default: auto)
  --fix   print corrected text to stdout (zero-ambiguity fixes only)
  FILE    file to read; reads stdin when omitted

Default mode prints findings and exits 1 when any exist, otherwise prints
"punctuation: ok" and exits 0.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Character-class endpoints (verify against a Unicode table when editing):
# CJK U+4E00-U+9FFF + ext-A U+3400-U+4DBF; KANA U+3040-U+30FF; HANGUL U+AC00-U+D7A3.
CJK = "一-鿿㐀-䶿"
KANA = "぀-ヿ"
HANGUL = "가-힣"

URL_RE = re.compile(r"https?://(?:\([^()]*\)|[A-Za-z0-9\-._~:/?#\[\]@!$&'*+,;=%])+")
# group(1) captures only the (url) target so the [label] stays visible to checks.
MD_LINK_RE = re.compile(r"\[[^\]]*\](\((?:[^()]|\([^()]*\))*\))")

# Single-class matchers reused across detect_lang / fix_zh_line (compiled once).
_HANGUL_RE = re.compile(f"[{HANGUL}]")
_KANA_RE = re.compile(f"[{KANA}]")
_CJK_RE = re.compile(f"[{CJK}]")
_LATIN_RE = re.compile(r"[A-Za-z0-9]")
_LINE_END_RE = re.compile(r"(\r\n|\r|\n)\Z")
_CJK_KANA_HANGUL_RE = re.compile(f"[{CJK}{KANA}{HANGUL}]")
_LINE_SPLIT_RE = re.compile(r"\r\n|\r|\n")

FULLWIDTH = {",": "，", ".": "。", ";": "；", ":": "：", "!": "！", "?": "？"}
# Half-width keys of FULLWIDTH, reused as the [,.;:!?] character class so the
# map and the regexes built from it stay a single source of truth.
_HALFWIDTH = "".join(FULLWIDTH)
# Full-width CJK point marks: the six values above plus 顿号. A half-width space
# touching any of these is a typesetting error, so --fix strips it; check_en
# reuses the same set as its "full-width punctuation in English" class.
_CJK_PUNCT = "".join(FULLWIDTH.values()) + "、"
# Half-width paren -> full-width, for the CJK-adjacent paren check (report only).
FULLPAREN = {"(": "（", ")": "）"}
DEFAULT_ROOT = Path(__file__).resolve().parents[2]
GIT_EXECUTABLE = "git"
GIT_DIFF_ARGS = ("-c", "core.quotepath=false", "diff", "--unified=0", "--no-color", "HEAD")
GIT_UNTRACKED_ARGS = ("-c", "core.quotepath=false", "ls-files", "--others", "--exclude-standard")
GIT_TIMEOUT_SECONDS = 3
MARKDOWN_SUFFIX = ".md"
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
SUMMARY_PASS_TEMPLATE = "PUNCTUATION: PASS（检查 {count} 个文件）"
SUMMARY_FAIL_TEMPLATE = "PUNCTUATION: FAIL（{count} 处违例）"
GIT_FAIL_TEMPLATE = "check_punctuation: git 读取失败：{detail}"
FILE_FAIL_TEMPLATE = "check_punctuation: 文件读取失败：{detail}"
FIX_DIFF_CONFLICT = "check_punctuation: --fix 不能与 --diff-only 同时使用"
OK_LINE = "punctuation: ok"


def _inline_code_spans(line: str):
    """Yield (start, end) for each inline-code span, CommonMark-style: a run of
    n backticks opens and the next run of exactly n backticks closes. A pure
    linear scan with no regex backtracking, so a pathological long backtick run
    cannot blow up -- and a real short span on the same line as a long run keeps
    its exemption (the old regex guard dropped inline-code for the whole line).

    [参数] line：待扫描的单行文本。
    [返回] 生成器：逐段产出 (start, end) 行内代码区间。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    i, n = 0, len(line)
    while i < n:
        if line[i] != "`":
            i += 1
            continue
        j = i
        while j < n and line[j] == "`":
            j += 1
        run = j - i
        k = j
        while k < n:
            if line[k] == "`":
                end = k
                while end < n and line[end] == "`":
                    end += 1
                if end - k == run:
                    yield (i, end)
                    i = end
                    break
                k = end
            else:
                k += 1
        else:
            i = j  # no matching closer; the backticks are literal text


def exempt_mask(line: str) -> list[bool]:
    """Per-character mask; True marks positions inside inline code, a URL, or the
    (url) target of a markdown link -- never inspected or rewritten. The [label]
    of a markdown link stays visible (it is rendered prose). A trailing ASCII
    mark on a bare URL immediately followed by a CJK/kana/Hangul char is released
    from the mask: it is a sentence separator, not part of the URL.

    [参数] line：待扫描的单行文本。
    [返回] list[bool]：逐字符豁免标记，True 表示不检查。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    mask = [False] * len(line)
    spans: list[tuple[int, int]] = []
    for m in MD_LINK_RE.finditer(line):
        spans.append((m.start(1), m.end(1)))
    for m in URL_RE.finditer(line):
        s, e = m.start(), m.end()
        while e > s and line[e - 1] in _HALFWIDTH and e < len(line) and _CJK_KANA_HANGUL_RE.match(line[e]):
            e -= 1
        spans.append((s, e))
    spans.extend(_inline_code_spans(line))
    for s, e in spans:
        for i in range(s, e):
            mask[i] = True
    return mask


def overlaps_exempt(mask: list[bool], start: int, end: int) -> bool:
    """判断给定字符区间是否与豁免区间相交。

    [参数] mask：逐字符豁免标记；start：区间起点；end：区间终点。
    [返回] bool：区间内有任一豁免字符时为 True。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    return any(mask[start:end])


def split_line_ending(raw: str) -> tuple[str, str]:
    r"""Split a raw line into (body, trailing newline) where the newline is one
    of \r\n, \r, \n, or empty. Lets --fix preserve original line endings
    instead of normalizing CRLF to LF.

    [参数] raw：带换行符的原始单行文本。
    [返回] tuple[str, str]：行正文与行尾换行符。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    m = _LINE_END_RE.search(raw)
    return (raw[: m.start()], m.group()) if m else (raw, "")


def _split_keepends(text: str) -> list[str]:
    r"""Split into lines on \r\n / \r / \n only -- NOT the extra Unicode
    separators (U+2028/2029/000B/000C/0085) that str.splitlines() also breaks
    on -- so a reported line number matches what an editor or grep counts. Each
    piece keeps its trailing newline, like splitlines(keepends=True).

    [参数] text：待拆分的完整文本。
    [返回] list[str]：保留行尾的逐行文本列表。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    if not text:
        return []
    lines: list[str] = []
    start = 0
    for m in _LINE_SPLIT_RE.finditer(text):
        lines.append(text[start : m.end()])
        start = m.end()
    if start < len(text):
        lines.append(text[start:])
    return lines


def fence_state(line: str, fence: tuple[str, int] | None) -> tuple[str, int] | None:
    """Track fenced-code state across lines, CommonMark-style. `fence` is None
    outside a fence, or (char, length) inside one. An opener is indented <= 3
    spaces and is >= 3 identical fence chars (``` or ~~~). A closer is the same
    char, a run at least as long as the opener, and nothing else on the line.
    Tracking char + length keeps mixed ``` / ~~~ blocks, and a ```` block that
    contains a ``` line, from closing early; the indent rule stops a 4-space
    indented ``` from being read as a fence and swallowing the text after it.

    [参数] line：当前行正文；fence：进入本行前的围栏状态。
    [返回] tuple[str, int] | None：离开本行后的围栏状态，不在围栏内为 None。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    indent = len(line) - len(line.lstrip(" "))
    if indent > 3:
        return fence
    stripped = line[indent:]
    if fence is None:
        for ch in ("`", "~"):
            if stripped.startswith(ch * 3):
                run = len(stripped) - len(stripped.lstrip(ch))
                return (ch, run)
        return None
    ch, length = fence
    if stripped.startswith(ch * length):
        run = len(stripped) - len(stripped.lstrip(ch))
        if run >= length and not stripped[run:].strip():
            return None
    return fence


def detect_lang(text: str) -> str:
    """按正文中的字符构成推断语种。

    [参数] text：待判定语种的全部文本。
    [返回] str：语种代码，可能为 zh、ja、ko 或 en。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    # Sample the language from real prose: fenced code, inline code, URLs, and
    # link targets are stripped per line, so one kana inside a ```js block does
    # not route an otherwise-Chinese document to ja. kana wins globally (any kana
    # anywhere => ja, hence the early return); else Han => zh; Hangul is checked
    # LAST so a mostly-Chinese text that merely quotes a Korean glyph stays zh.
    saw_cjk = saw_hangul = False
    fence: tuple[str, int] | None = None
    for raw in _split_keepends(text):
        body, _ = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(body, fence)
        if fence is not None or was_in_fence:
            continue
        prose = "".join(c for c, m in zip(body, exempt_mask(body)) if not m)
        if _KANA_RE.search(prose):
            return "ja"
        saw_cjk = saw_cjk or bool(_CJK_RE.search(prose))
        saw_hangul = saw_hangul or bool(_HANGUL_RE.search(prose))
    return "zh" if saw_cjk else "ko" if saw_hangul else "en"


class Finding:
    def __init__(self, line: int, col: int, kind: str, snippet: str, suggestion: str):
        """初始化单条标点发现记录。

        [参数] line：行号；col：列号；kind：规则类型；snippet：命中片段；suggestion：修改建议。
        [返回] 无：仅写入实例字段。
        最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有方法的整文件校验。
        """
        self.line = line
        self.col = col
        self.kind = kind
        self.snippet = snippet
        self.suggestion = suggestion

    def format(self, source: str) -> str:
        """返回可直接打印的单条发现文本。

        [参数] source：来源文件名或占位标签。
        [返回] str：格式为 来源:行:列 [规则] 片段 -> 建议 的文本。
        最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有方法的整文件校验。
        """
        return f"{source}:{self.line}:{self.col} [{self.kind}] {self.snippet!r} -> {self.suggestion}"


def check_dash(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    """Em/en dashes are banned in both zh and en output, so the rule is shared.

    [参数] line：当前行正文；mask：豁免标记；lineno：行号；findings：发现列表。
    [返回] 无：命中时追加到 findings。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    for m in re.finditer("[\u2014\u2013]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "dash", m.group(), "replace dash with comma / period"))


def check_latin_space(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    """A comma or semicolon glued to the next Latin letter with no space is a
    spacing error in zh and en alike. Both sides are restricted to letters, so a
    thousands separator (1,000) and a spaced enumeration (API, SDK) are spared.

    [参数] line：当前行正文；mask：豁免标记；lineno：行号；findings：发现列表。
    [返回] 无：命中时追加到 findings。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """
    for m in re.finditer(r"[A-Za-z][,;][A-Za-z]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[1]
        findings.append(Finding(lineno, m.start() + 2, "missing-space-after-punct", m.group(), f"add a space after '{p}'"))


def check_zh(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    """按中文规则检查半角标点、中英间距、破折号、全角空格与半角括号。

    [参数] line：当前行正文；mask：豁免标记；lineno：行号；findings：发现列表。
    [返回] 无：命中时追加到 findings。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    # A half-width mark next to a Han char -- directly, or across a markdown
    # emphasis marker (** or _), so `**标签**:` is caught, not just `标签:`.
    for m in re.finditer(f"[{CJK}][*_]*[{_HALFWIDTH}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[-1]
        findings.append(Finding(lineno, m.end(), "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))  # 1-based column of the offending punctuation
    for m in re.finditer(f"[{_HALFWIDTH}][*_]*[{CJK}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[0]
        findings.append(Finding(lineno, m.start() + 1, "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))  # 1-based column of the offending punctuation
    for m in re.finditer(f"[{CJK}][A-Za-z0-9]|[A-Za-z0-9][{CJK}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "zh-missing-space", m.group(), "add a space between CJK and Latin"))
    check_dash(line, mask, lineno, findings)
    for m in re.finditer("　", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "zh-fullwidth-space", "　", "use a half-width space or remove it"))
    # A half-width sentence-ender after Latin/digit/%/) that the Han-adjacent
    # rules above miss, when the line is Chinese and the mark closes a clause
    # (end-of-line, or a CJK char / CJK punctuation next). Narrow on purpose:
    # only . ! ? -- never the comma -- so Latin lists like "API, SDK" are spared.
    if _CJK_RE.search(line):
        for m in re.finditer(rf"[A-Za-z0-9%)]([.!?])(?=$|[{CJK}{_CJK_PUNCT}])", line):
            if overlaps_exempt(mask, m.start(), m.end()):
                continue
            p = m.group(1)
            findings.append(Finding(lineno, m.start(1) + 1, "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))
    check_latin_space(line, mask, lineno, findings)
    # A half-width paren hugging a Han char: zh prose wants full-width （）. Kept
    # conservative -- only when the paren directly touches a Han char -- so a paren
    # around pure Latin or code, like foo(x), is left alone. Report only; --fix
    # never rewrites parens, since whether (English) should be full-width is a
    # house-style call left to the author.
    for m in re.finditer(r"[()]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        i = m.start()
        left = line[i - 1] if i > 0 else ""
        right = line[i + 1] if i + 1 < len(line) else ""
        if _CJK_RE.match(left) or _CJK_RE.match(right):
            paren = m.group()
            findings.append(Finding(lineno, i + 1, "zh-halfwidth-paren", paren, f"{paren} -> {FULLPAREN[paren]}"))


def check_en(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    """按英文规则检查破折号、拉丁词间距、全角标点与标点前空格。

    [参数] line：当前行正文；mask：豁免标记；lineno：行号；findings：发现列表。
    [返回] 无：命中时追加到 findings。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    check_dash(line, mask, lineno, findings)
    check_latin_space(line, mask, lineno, findings)
    for m in re.finditer(f"[{_CJK_PUNCT}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "en-fullwidth-punct", m.group(), "use ASCII punctuation"))
    for m in re.finditer(r" +[,.;:!?]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "en-space-before-punct", m.group(), "remove space before punctuation"))


def check_ja(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    """按日文规则检查半角标点与和文、拉丁字符之间的多余空格。

    [参数] line：当前行正文；mask：豁免标记；lineno：行号；findings：发现列表。
    [返回] 无：命中时追加到 findings。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    # Same emphasis-marker bridge as check_zh, so `**見出し**:` is caught.
    for m in re.finditer(f"[{CJK}{KANA}][*_]*[{_HALFWIDTH}]|[{_HALFWIDTH}][*_]*[{CJK}{KANA}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "ja-ascii-punct", m.group(), "use full-width 、。！？：；"))
    for m in re.finditer(f"[{CJK}{KANA}] +[A-Za-z]|[A-Za-z] +[{CJK}{KANA}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "ja-extra-space", m.group(), "remove space between Japanese and Latin"))


CHECKERS = {"zh": check_zh, "en": check_en, "ja": check_ja}


def fix_zh_line(line: str) -> str:
    """对中文单行执行无歧义的标点与间距修正。

    [参数] line：待修正的单行正文。
    [返回] str：修正后的单行正文。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    mask = exempt_mask(line)
    chars = list(line)
    for m in re.finditer(f"[{CJK}][*_]*[{_HALFWIDTH}]", line):
        if not overlaps_exempt(mask, m.start(), m.end()):
            chars[m.end() - 1] = FULLWIDTH[line[m.end() - 1]]
    for m in re.finditer(f"[{_HALFWIDTH}][*_]*[{CJK}]", line):
        if not overlaps_exempt(mask, m.start(), m.end()):
            chars[m.start()] = FULLWIDTH[line[m.start()]]
    # check_zh flags a half-width . ! ? that closes a Chinese clause after a
    # Latin char / digit / % / ) ; replicate that detect-only rule here so --fix
    # resolves it instead of reporting a finding it cannot fix. Same regex, so the
    # fix range equals the detect range -- no new false positives.
    if _CJK_RE.search(line):
        for m in re.finditer(rf"[A-Za-z0-9%)]([.!?])(?=$|[{CJK}{_CJK_PUNCT}])", line):
            if not overlaps_exempt(mask, m.start(), m.end()):
                chars[m.start(1)] = FULLWIDTH[line[m.start(1)]]
    # A full-width point mark carries its own spacing, so any half-width space
    # hugging one (either side, however many) is wrong. Mark them, then compress
    # chars and mask together so the CJK/Latin spacing pass keeps its alignment.
    drop = [False] * len(chars)
    for p, ch in enumerate(chars):
        if ch in _CJK_PUNCT and not mask[p]:
            for step in (1, -1):
                q = p + step
                while 0 <= q < len(chars) and chars[q] == " " and not mask[q]:
                    drop[q] = True
                    q += step
    if any(drop):
        chars = [c for i, c in enumerate(chars) if not drop[i]]
        mask = [mk for i, mk in enumerate(mask) if not drop[i]]
    result: list[str] = []
    for i, ch in enumerate(chars):
        if result and not (mask[i - 1] or mask[i]):
            prev = result[-1]
            if (_CJK_RE.match(prev) and _LATIN_RE.match(ch)) or (_LATIN_RE.match(prev) and _CJK_RE.match(ch)):
                result.append(" ")
        result.append(ch)
    return "".join(result)


def fix_text(text: str, lang: str) -> str:
    """按语种修正全文，仅中文执行改写并保留围栏与换行。

    [参数] text：完整文本；lang：语种代码。
    [返回] str：修正后的文本，非中文原样返回。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    if lang != "zh":
        return text
    out: list[str] = []
    fence: tuple[str, int] | None = None
    for raw in _split_keepends(text):
        body, ending = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(body, fence)
        if fence is not None or was_in_fence:
            out.append(raw)
            continue
        out.append(fix_zh_line(body) + ending)
    return "".join(out)


def iter_findings(text: str, lang: str) -> list[Finding]:
    """跳过围栏代码块后收集全文标点发现，并按 行、列、类型 去重。

    [参数] text：完整文本；lang：语种代码。
    [返回] list[Finding]：去重后的标点发现列表。
    最近修改时间：2026-12-19 23:30:00；补充函数头元信息，满足门禁对既有函数的整文件校验。
    """

    findings: list[Finding] = []
    checker = CHECKERS.get(lang)
    if checker is None:
        return findings
    fence: tuple[str, int] | None = None
    for lineno, raw in enumerate(_split_keepends(text), start=1):
        line, _ = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(line, fence)
        if fence is not None or was_in_fence:
            continue
        mask = exempt_mask(line)
        checker(line, mask, lineno, findings)
    # The same punctuation can match both the "Han before" and "Han after"
    # rule; keep the first Finding per (line, col, kind).
    deduped: dict[tuple[int, int, str], Finding] = {}
    for f in findings:
        deduped.setdefault((f.line, f.col, f.kind), f)
    return list(deduped.values())


def _run_git(root: Path, git_args: tuple[str, ...]) -> tuple[str, str]:
    """执行只读 git 命令并返回标准输出与错误描述。

    [参数] root：仓库根目录；git_args：传给 git 的参数序列。
    [返回] (stdout, error)：error 为空字符串表示读取成功。
    最近修改时间：2026-12-19 23:30:00；为增量标点检查提供 git 工作区输出。
    """

    try:
        completed = subprocess.run(
            [GIT_EXECUTABLE, *git_args],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return "", GIT_FAIL_TEMPLATE.format(detail=error)
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip() or str(completed.returncode)
        return "", GIT_FAIL_TEMPLATE.format(detail=detail)
    return completed.stdout.decode("utf-8", errors="replace"), ""


def collect_diff_targets(root: Path) -> tuple[dict[str, set[int]], str]:
    """收集工作区新增或修改的 Markdown 行号。

    [参数] root：仓库根目录。
    [返回] (targets, error)：相对路径到新增行号集合的映射；error 非空表示读取失败。
    最近修改时间：2026-12-19 23:30:00；新增增量检查的目标收集，覆盖已暂存、未暂存与未跟踪文件。
    """

    diff_text, error = _run_git(root, GIT_DIFF_ARGS)
    if error:
        return {}, error
    targets: dict[str, set[int]] = {}
    current: str | None = None
    for raw in diff_text.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            if target.startswith("b/"):
                target = target[2:]
            current = target if target.endswith(MARKDOWN_SUFFIX) and target != "/dev/null" else None
            continue
        if current is None or not raw.startswith("@@"):
            continue
        match = HUNK_RE.match(raw)
        if not match:
            continue
        start = int(match.group(1))
        count = int(match.group(2)) if match.group(2) is not None else 1
        if count > 0:
            targets.setdefault(current, set()).update(range(start, start + count))
    untracked, error = _run_git(root, GIT_UNTRACKED_ARGS)
    if error:
        return {}, error
    for raw in untracked.splitlines():
        target = raw.strip()
        if not target.endswith(MARKDOWN_SUFFIX):
            continue
        try:
            with open(root / target, encoding="utf-8", errors="replace", newline="") as handle:
                total = len(_split_keepends(handle.read()))
        except OSError as error:
            return {}, FILE_FAIL_TEMPLATE.format(detail=error)
        targets.setdefault(target, set()).update(range(1, total + 1))
    return targets, ""


def iter_diff_findings(root: Path, lang: str) -> tuple[list[tuple[str, Finding]], int, str]:
    """按新增行收集 Markdown 文件中的标点违例。

    [参数] root：仓库根目录；lang：语种选择，可为 auto。
    [返回] (rows, checked, error)：rows 为 (来源标签, Finding) 列表，checked 为检查文件数。
    最近修改时间：2026-12-19 23:30:00；新增增量模式逐文件完整解析后仅保留新增行上的发现。
    """

    targets, error = collect_diff_targets(root)
    if error:
        return [], 0, error
    rows: list[tuple[str, Finding]] = []
    checked = 0
    for relative in sorted(targets):
        try:
            with open(root / relative, encoding="utf-8", errors="replace", newline="") as handle:
                text = handle.read()
        except OSError as error:
            return [], 0, FILE_FAIL_TEMPLATE.format(detail=error)
        checked += 1
        file_lang = detect_lang(text) if lang == "auto" else lang
        added = targets[relative]
        for finding in iter_findings(text, file_lang):
            if finding.line in added:
                rows.append((relative, finding))
    return rows, checked, ""


def main(argv: list[str] | None = None) -> int:
    """命令行入口：检查或修复文本标点，并支持门禁增量模式。

    [参数] argv：命令行参数列表，缺省取 `sys.argv[1:]`。
    [返回] 进程退出码；0 表示无违例或已完成修复输出，1 表示存在违例，2 表示读取或参数错误。
    最近修改时间：2026-12-19 23:30:00；新增 --root/--summary/--diff-only 参数以接入 Stop 门禁。
    """

    parser = argparse.ArgumentParser(description="Check punctuation / CJK mixing by locale.")
    parser.add_argument("file", nargs="?", help="File to read (default: stdin)")
    parser.add_argument("--lang", default="auto", choices=["zh", "en", "ja", "auto"])
    parser.add_argument("--fix", action="store_true", help="Print corrected text to stdout")
    parser.add_argument("--root", default=None, help="待检查仓库根目录，缺省按脚本位置推断")
    parser.add_argument("--summary", action="store_true", help="输出汇总结果与失败细节")
    parser.add_argument("--diff-only", action="store_true", help="仅检查工作区新增或修改的 Markdown 行")
    args = parser.parse_args(argv)

    if args.diff_only:
        if args.fix:
            print(FIX_DIFF_CONFLICT, file=sys.stderr)
            return 2
        root = Path(args.root).expanduser().resolve() if args.root else DEFAULT_ROOT
        rows, checked, error = iter_diff_findings(root, args.lang)
        if error:
            print(error, file=sys.stderr)
            return 2
        if rows:
            if args.summary:
                print(SUMMARY_FAIL_TEMPLATE.format(count=len(rows)))
            for source, finding in rows:
                print(finding.format(source))
            return 1
        if args.summary:
            print(SUMMARY_PASS_TEMPLATE.format(count=checked))
        else:
            print(OK_LINE)
        return 0

    source = args.file or "-"
    if args.file and args.file != "-":
        # newline="" keeps original CRLF/CR so --fix does not normalize line endings.
        try:
            with open(args.file, encoding="utf-8", errors="replace", newline="") as f:
                text = f.read()
        except OSError as e:
            # Exit 2 so an unreadable path is distinct from exit 1 (= findings to fix).
            print(f"check_punctuation: cannot read {args.file}: {e.strerror or e}", file=sys.stderr)
            return 2
    else:
        text = sys.stdin.buffer.read().decode("utf-8", "replace")

    lang = detect_lang(text) if args.lang == "auto" else args.lang

    if lang == "ko":
        print("punctuation: ko locale is reserved (no rules yet); skipped", file=sys.stderr)
        if args.fix:
            sys.stdout.write(text)
        return 0

    if args.fix:
        if lang != "zh":
            print(f"punctuation: --fix has no rules for {lang}; text unchanged", file=sys.stderr)
        sys.stdout.write(fix_text(text, lang))
        return 0

    findings = iter_findings(text, lang)
    if findings:
        if args.summary:
            print(SUMMARY_FAIL_TEMPLATE.format(count=len(findings)))
        for f in findings:
            print(f.format(source))
        return 1
    if args.summary:
        print(SUMMARY_PASS_TEMPLATE.format(count=1))
    else:
        print(OK_LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

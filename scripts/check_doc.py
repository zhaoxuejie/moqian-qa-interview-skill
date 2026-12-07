#!/usr/bin/env python3
"""面试题解析文档的机械自检。

用法:
    python scripts/check_doc.py references/example-hashmap.md

检查项:
    - 必需章节是否齐全、顺序是否正确
    - 是否至少有一张 Mermaid 图，且图下有"> 这张图说明"
    - AI 腔 / 拔高对偶等禁用表达
    - 占位符是否残留
    - 正文中文字数是否在合理区间
    - 30 秒版是否在可背诵的长度
    - 开头是否有版本锚点
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CJK = re.compile(r"[\u4e00-\u9fff]")

REQUIRED_SECTIONS = [
    ("考察点", ("面试官在考什么", "考察点", "考什么")),
    ("30 秒稿", ("30秒",)),
    ("2 分钟稿", ("2分钟",)),
    ("讲明白", ("讲明白", "讲解")),
    ("追问", ("追问",)),
    ("答案边界", ("答案边界", "边界")),
    ("脱稿自测", ("脱稿自测", "自测")),
]

BANNED_WORDS = [
    "赋能",
    "抓手",
    "闭环",
    "深入探讨",
    "综上所述",
    "值得注意的是",
    "不难发现",
    "至关重要",
    "极大提升",
    "全方位",
    "多维度",
    "底层逻辑",
    "颗粒度",
    "众所周知",
    "毋庸置疑",
    "希望本文",
]

STYLE_PATTERNS = [
    (re.compile(r"不是.{0,20}而是"), "疑似拔高对偶「不是……而是……」，讲真实对比时改用「而」"),
    (re.compile(r"不仅.{0,20}更"), "疑似拔高对偶「不仅……更……」"),
    (re.compile(r"首先[，,].{0,40}其次"), "疑似套话式序号「首先/其次」，改用「第一/第二」或直接因果连接"),
]

PLACEHOLDERS = ["TODO", "待补", "待定", "XXX", "xxx", "【待"]


def cjk_count(text: str) -> int:
    return len(CJK.findall(text))


def strip_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


class Report:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.errors: list[tuple[int, str]] = []
        self.warnings: list[tuple[int, str]] = []

    def error(self, line: int, message: str) -> None:
        self.errors.append((line, message))

    def warn(self, line: int, message: str) -> None:
        self.warnings.append((line, message))

    def render(self) -> str:
        out = [f"检查: {self.path}"]

        def where(line: int) -> str:
            return "全局" if line == 0 else f"第 {line} 行"

        for line, message in self.errors:
            out.append(f"  ERROR  {where(line)}: {message}")
        for line, message in self.warnings:
            out.append(f"  WARN   {where(line)}: {message}")
        out.append(f"\n结果: {len(self.errors)} 个错误, {len(self.warnings)} 个警告")
        if not self.errors:
            out.append("机械项通过。人工三问：有出处吗？能复述吗？删掉更像人话吗？")
        return "\n".join(out)


def check_sections(lines: list[str], report: Report) -> None:
    found: list[tuple[str, int]] = []
    for index, line in enumerate(lines):
        if not line.startswith("#"):
            continue
        normalized = line.lstrip("#").replace(" ", "")
        for name, keys in REQUIRED_SECTIONS:
            if any(key in normalized for key in keys):
                if not any(name == existing for existing, _ in found):
                    found.append((name, index))
                break

    missing = [name for name, _ in REQUIRED_SECTIONS if name not in {n for n, _ in found}]
    for name in missing:
        report.error(0, f"缺少必需章节「{name}」")

    order = [(name, found_index) for name in [n for n, _ in REQUIRED_SECTIONS]
             for found_index in [next((i for n, i in found if n == name), None)]
             if found_index is not None]
    for (name_a, index_a), (name_b, index_b) in zip(order, order[1:]):
        if index_a > index_b:
            report.error(0, f"章节顺序不对：「{name_b}」应在「{name_a}」之后")


def check_figures(text: str, path: Path, report: Report) -> None:
    mermaid_blocks = list(re.finditer(r"```mermaid\s*\n(.*?)```", text, flags=re.S))
    svg_refs = list(re.finditer(r"!\[[^\]]*\]\(([^)\s]+\.svg)\)", text))
    svg_refs += list(re.finditer(r'<img[^>]+src="([^"]+\.svg)"', text))

    if not mermaid_blocks and not svg_refs:
        report.error(0, "没有图；至少需要一张 Mermaid 或 SVG")
        return

    for match in mermaid_blocks:
        start_line = text[: match.start()].count("\n") + 1
        rest = text[match.end():].splitlines()
        caption = None
        for line in rest:
            stripped = line.strip()
            if not stripped:
                continue
            caption = stripped
            break
        if caption is None or not caption.startswith("> 这张图说明"):
            report.error(start_line, "图下缺少固定图注「> 这张图说明：……」")

        node_count = len(set(re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)\s*[\[\{]", match.group(1))))
        if node_count > 7:
            report.warn(start_line, f"图中节点约 {node_count} 个，超过 7 个建议拆分")

    for match in svg_refs:
        start_line = text[: match.start()].count("\n") + 1
        rest = text[match.end():].splitlines()
        caption = None
        for line in rest:
            stripped = line.strip()
            if not stripped:
                continue
            caption = stripped
            break
        if caption is None or not caption.startswith("> 这张图说明"):
            report.error(start_line, "SVG 图下缺少固定图注「> 这张图说明：……」")

        target = (path.parent / match.group(1)).resolve()
        if not target.is_file():
            report.error(start_line, f"SVG 文件不存在：{target}")
            continue
        content = target.read_text(encoding="utf-8", errors="replace")
        if "viewBox=" not in content:
            report.warn(start_line, "SVG 缺少 viewBox，缩放会失真")
        if 'role="img"' not in content:
            report.warn(start_line, "SVG 缺少 role=\"img\"，读屏软件读不到")


def check_banned_words(lines: list[str], report: Report) -> None:
    in_code = False
    for index, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for word in BANNED_WORDS:
            if word in line:
                report.error(index, f"禁用表达「{word}」")
        for pattern, message in STYLE_PATTERNS:
            if pattern.search(line):
                report.warn(index, message)
        for placeholder in PLACEHOLDERS:
            if placeholder in line:
                report.error(index, f"占位符未清理「{placeholder}」")


def check_frontmatter(lines: list[str], report: Report) -> None:
    if not lines or lines[0].strip() != "---":
        report.warn(1, "缺少 frontmatter（title / level / stack / version / updated）")
        return

    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        report.warn(1, "frontmatter 没有闭合")
        return

    body = "\n".join(lines[1:end])
    if "level:" not in body:
        report.warn(1, "frontmatter 缺少 level（初级 / 中级 / 高级）")
    if "version:" not in body:
        report.warn(1, "frontmatter 缺少 version（版本锚点）")


def check_length(text: str, lines: list[str], report: Report) -> None:
    plain = strip_code_blocks(text)
    count = cjk_count(plain)
    if count < 900:
        report.error(0, f"正文约 {count} 个中文字，太短，撑不起讲解")
    elif count < 1200:
        report.warn(0, f"正文约 {count} 个中文字，讲解区可能不够展开")

    for keys, low, high, label in (
        (("30秒",), 60, 180, "30 秒稿"),
        (("2分钟",), 250, 700, "2 分钟稿"),
    ):
        bounds = find_section(lines, keys)
        if bounds is None:
            continue
        section = "\n".join(lines[bounds[0] + 1: bounds[1]])
        section_count = cjk_count(section)
        if section_count < low:
            report.warn(bounds[0] + 1, f"{label}只有 {section_count} 字，可能不完整")
        elif section_count > high:
            report.warn(
                bounds[0] + 1,
                f"{label}有 {section_count} 字，口述会超时，压到 {high} 字以内",
            )


def find_section(lines: list[str], keys: tuple[str, ...]) -> tuple[int, int] | None:
    for index, line in enumerate(lines):
        if line.startswith("#") and any(key in line.replace(" ", "") for key in keys):
            end = next(
                (
                    i
                    for i in range(index + 1, len(lines))
                    if re.match(r"^#{1,2}\s", lines[i])
                ),
                len(lines),
            )
            return index, end
    return None


def check_content_volume(lines: list[str], report: Report) -> None:
    bounds = find_section(lines, ("追问",))
    if bounds:
        section = lines[bounds[0] + 1: bounds[1]]
        table_rows = [line for line in section if line.strip().startswith("|")]
        data_rows = [
            line for line in table_rows
            if not re.match(r"^\s*\|[\s\-:|]+\|\s*$", line)
        ]
        rows = max(0, len(data_rows) - 1)  # 去掉表头
        if rows < 3:
            report.error(bounds[0] + 1, f"追问只有 {rows} 行，至少 3 个")

    bounds = find_section(lines, ("答案边界", "边界"))
    if bounds:
        bullets = [
            line for line in lines[bounds[0] + 1: bounds[1]]
            if re.match(r"^\s*[-*]\s+", line)
        ]
        if len(bullets) < 3:
            report.warn(bounds[0] + 1, f"答案边界只有 {len(bullets)} 条，建议至少 3 条")

    bounds = find_section(lines, ("脱稿自测", "自测"))
    if bounds:
        questions = [
            line for line in lines[bounds[0] + 1: bounds[1]]
            if re.match(r"^\s*\d+[.、]\s*", line)
        ]
        if len(questions) < 3:
            report.warn(bounds[0] + 1, f"脱稿自测只有 {len(questions)} 题，建议至少 3 题")


def check_anchor(lines: list[str], text: str, report: Report) -> None:
    head = "\n".join(lines[:25])
    if "版本" not in head and "JDK" not in head and "MySQL" not in head:
        report.warn(1, "开头 25 行没有版本锚点，读者无法判断答案适用范围")


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python scripts/check_doc.py <文档路径>")
        return 2

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"文件不存在: {path}")
        return 2

    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    report = Report(path)

    if not any(line.startswith("# ") for line in lines):
        report.error(0, "缺少一级标题")

    check_frontmatter(lines, report)
    check_sections(lines, report)
    check_figures(text, path, report)
    check_banned_words(lines, report)
    check_length(text, lines, report)
    check_content_volume(lines, report)
    check_anchor(lines, text, report)

    print(report.render())
    return 1 if report.errors else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    raise SystemExit(main())

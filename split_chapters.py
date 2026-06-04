#!/usr/bin/env python3
"""Split content_list.json into chapter .md files using PDF TOC page boundaries."""
import json, shutil
from pathlib import Path

CONTENT_LIST = Path("/Users/freeze/Desktop/minpdf/al_brooks_trend/resources/mineru/al-brooks-trend/al-brooks-trend_content_list.json")
DOCS_OUT = Path("/Users/freeze/Desktop/minpdf/al_brooks_trend/docs")

# TOC page numbers = PDF page (1-indexed) = MinerU page_idx + 1
TOC_BOOK = [
    ("ch01", "第1章 价格行为的频谱：极端趋势到极端交易区间", 87),
    ("ch02", "第2章 趋势棒、十字星棒和高潮", 90),
    ("ch03", "第3章 突破、交易区间、测试和反转", 104),
    ("ch04", "第4章 棒线基础：信号棒、入场棒、架构和K线形态", 110),
    ("ch05", "第5章 信号棒：反转棒", 116),
    ("ch06", "第6章 信号棒：其他类型", 126),
    ("ch07", "第7章 外包棒", 170),
    ("ch08", "第8章 棒线收盘价的重要性", 180),
    ("ch09", "第9章 交易所交易基金和倒数图表", 184),
    ("ch10", "第10章 二次入场", 187),
    ("ch11", "第11章 迟到的和错过的入场", 191),
    ("ch12", "第12章 形态演变", 194),
    ("ch13", "第13章 趋势线", 201),
    ("ch14", "第14章 趋势通道线", 211),
    ("ch15", "第15章 通道", 219),
    ("ch16", "第16章 微型通道", 245),
    ("ch17", "第17章 水平线：波段点和其他关键价位", 262),
    ("ch18", "第18章 趋势交易范例", 278),
    ("ch19", "第19章 趋势很强的征兆", 295),
    ("ch20", "第20章 两条腿形态", 305),
    ("ch21", "第21章 尖峰和通道趋势", 309),
    ("ch22", "第22章 趋势型交易区间日", 339),
    ("ch23", "第23章 开盘起趋势和小幅回撤趋势", 359),
    ("ch24", "第24章 反转日", 387),
    ("ch25", "第25章 趋势恢复日", 393),
]

SKIP_TYPES = {"page_number", "footer"}

def caption_text(raw):
    if isinstance(raw, list):
        return " ".join(str(x) for x in raw).strip()
    return str(raw).strip() if raw else ""

def item_to_md(item):
    t = item.get("type", "")
    if t in SKIP_TYPES:
        return None
    text = item.get("text", "")
    text_str = caption_text(text)
    if t == "image":
        img_path = item.get("img_path", "")
        if img_path:
            return f"![]({Path(img_path).name})"
        return None
    if t == "header":
        return f"### {text_str}"
    if t in ("text", "aside_text", "table", "list"):
        return text_str if text_str else None
    if t == "code":
        return f"```\n{text_str}\n```" if text_str else None
    if t == "equation":
        return f"$$\n{text_str}\n$$" if text_str else None
    return text_str if text_str else None

def main():
    with open(CONTENT_LIST) as f:
        items = json.load(f)
    print(f"Loaded {len(items)} items")

    max_page = max(item.get("page_idx", 0) for item in items)
    chapters = []
    for i, (slug, title, start_toc_page) in enumerate(TOC_BOOK):
        start_pg = start_toc_page - 1
        if i + 1 < len(TOC_BOOK):
            end_pg = TOC_BOOK[i + 1][2] - 1
        else:
            end_pg = max_page + 1
        chapters.append((slug, title, start_pg, end_pg))

    chapters_out = DOCS_OUT / "chapters"
    if chapters_out.exists():
        shutil.rmtree(chapters_out)
    chapters_out.mkdir(parents=True, exist_ok=True)

    for slug, title, start_pg, end_pg in chapters:
        chapter_items = [(i, item) for i, item in enumerate(items)
                         if start_pg <= item.get("page_idx", 0) < end_pg]
        if not chapter_items:
            print(f"  [EMPTY] {slug} (pages {start_pg}-{end_pg})")
            continue

        lines = [f"# {title}", ""]
        for _, item in chapter_items:
            t = item.get("type", "")
            if t in SKIP_TYPES:
                continue
            if t == "image":
                img_path = item.get("img_path", "")
                if img_path:
                    lines.append(f"![{Path(img_path).name}](../images/{Path(img_path).name})")
                lines.append("")
                continue
            md = item_to_md(item)
            if md is not None:
                lines.append(md)
                lines.append("")

        out_path = chapters_out / f"{slug}.md"
        out_path.write_text("\n".join(lines), encoding="utf-8")
        print(f"  {slug}.md: {len(chapter_items)} items, {out_path.stat().st_size:,} bytes")

    print(f"\nDone! {len(list(chapters_out.iterdir()))} chapters written")

if __name__ == "__main__":
    main()

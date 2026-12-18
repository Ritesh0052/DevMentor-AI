"""Local page extraction. Never infer missing cells from neighboring columns."""

import re
from collections import Counter

import pymupdf

from .config import Problem


def table_text(rows):
    clean = [
        [" ".join((cell or "").split()).replace("|", r"\|") for cell in row]
        for row in rows
    ]
    if clean and all(len(r) == len(clean[0]) for r in clean):
        # Some PDFs have empty spacer columns between every pair of cells.
        columns = [i for i, col in enumerate(zip(*clean, strict=True)) if any(col)]
        clean = [[row[i] for i in columns] for row in clean]
    if (
        len(clean) < 2
        or len(clean[0]) < 2
        or not all(clean[0][1:])
        or any(len(r) != len(clean[0]) or not all(r) for r in clean[1:])
    ):
        return "[Uncertain table omitted]"
    clean.insert(1, ["---"] * len(clean[0]))
    return "\n".join("| " + " | ".join(row) + " |" for row in clean)


def page_text(page):
    plain = page.get_text("text", sort=True)
    if re.match(r"^\s*(table of )?contents\s*\n", plain, re.I):
        return plain
    if len(plain) > 160000:
        raise Problem("Document exceeds 160,000 characters.")
    try:
        tables = sorted(page.find_tables().tables, key=lambda t: t.bbox[1])
    except (ValueError, RuntimeError, IndexError):
        raise Problem(
            "Unable to read PDF layout. Export a text or Markdown copy."
        ) from None
    if not tables:
        return plain
    parts = []
    top = page.rect.y0
    for table in tables:
        _, y, _, end = table.bbox
        if y < top:
            raise Problem("Overlapping PDF tables. Export a Markdown copy.")
        parts.append(
            page.get_text(
                "text", clip=pymupdf.Rect(page.rect.x0, top, page.rect.x1, y), sort=True
            )
        )
        parts.append(table_text(table.extract()))
        top = end
    parts.append(
        page.get_text(
            "text",
            clip=pymupdf.Rect(page.rect.x0, top, page.rect.x1, page.rect.y1),
            sort=True,
        )
    )
    return "\n\n".join(parts)


def headings(page):
    return {
        s["text"].strip()
        for b in page.get_text("dict", flags=0)["blocks"]
        for line in b.get("lines", [])
        for s in line["spans"]
        if s["size"] >= 14 and 3 <= len(s["text"].strip()) <= 90
    }


def normalize(pages, titles):
    edges = Counter()
    for text in pages:
        lines = text.strip().splitlines()
        edges.update({s.strip() for s in lines[:1] + lines[-1:] if len(s.strip()) < 90})
    result = []
    for text, headings_on_page in zip(pages, titles, strict=True):
        lines = text.strip().splitlines()
        for i, line in enumerate(lines):
            if i in (0, len(lines) - 1) and edges[line.strip()] >= max(
                3, len(pages) * 0.7
            ):
                lines[i] = ""
        text = "\n".join(lines).strip()
        if re.match(r"^(table of )?contents\s*\n", text, re.I):
            text = "# Contents\n" + text.split("\n", 1)[1]
        else:
            marked = []
            for line in text.splitlines():
                title = line.strip()
                if (
                    re.sub(r"^\d{1,3}\s+", "", title) in headings_on_page
                    or title in headings_on_page
                ):
                    line = "# " + title
                marked.append(line)
            text = "\n".join(marked)
        result.append(text)
    return result

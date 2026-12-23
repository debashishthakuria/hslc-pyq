#!/usr/bin/env python3
"""Build the Assamese-medium 2026 papers.

From 2026 the board prints each language as its own section of the same
booklet ("(Assamese Version)" and so on). This cuts the Assamese section out
of each 2026 paper as a standalone file, with a title page in front. The
section pages are copied byte-for-byte from the board's PDF; nothing is
retyped or re-rendered.
"""
import os
import pymupdf as fitz

A4 = fitz.paper_rect("a4")

# subject folder, display name, subject code, booklet code, first and last
# page (1-based, in the source PDF) of the "(Assamese Version)" section
SECTIONS = [
    ("general-mathematics", "General Mathematics", "C2", "B26-C2", 12, 22),
    ("general-science", "General Science", "C3", "B26-GS", 13, 23),
    ("social-science", "Social Science", "C4", "B26-C4", 11, 23),
]

OUT = "assamese-medium"


def tb(page, rect, text, **kw):
    left = page.insert_textbox(rect, text, **kw)
    if left < 0:
        raise RuntimeError("text did not fit: %r in %s" % (text, rect))
    return left


def title_page(doc, name, code, booklet, first, last):
    page = doc.new_page(width=A4.width, height=A4.height)
    W, H = A4.width, A4.height
    y = 120
    tb(page, fitz.Rect(60, y, W - 60, y + 40), "HSLC 2026", fontname="hebo", fontsize=16,
       align=1, color=(0.42, 0.42, 0.46))
    y += 40
    tb(page, fitz.Rect(60, y, W - 60, y + 70), name, fontname="hebo", fontsize=32, align=1)
    y += 62
    tb(page, fitz.Rect(60, y, W - 60, y + 46), "Assamese version", fontname="helv", fontsize=22,
       align=1, color=(0.1, 0.37, 0.82))
    y += 44
    tb(page, fitz.Rect(60, y, W - 60, y + 34),
       "Subject Code %s  \u00b7  SEBA / ASSEB, Assam, Class 10" % code,
       fontname="helv", fontsize=12, align=1, color=(0.42, 0.42, 0.46))

    y += 90
    tb(page, fitz.Rect(70, y, W - 70, y + 170),
       "This is the Assamese section of the board's 2026 %s paper (%s), pages %d to %d of the "
       "board's booklet, copied as printed." % (name, booklet, first, last),
       fontname="helv", fontsize=12.5, align=1, color=(0.2, 0.2, 0.24))
    y += 90
    tb(page, fitz.Rect(70, y, W - 70, y + 120),
       "Nothing here is retyped. The board prints the 2026 paper with each language as its own "
       "section, English first, so the Assamese section is a paper in its own right.",
       fontname="helv", fontsize=11, align=1, color=(0.42, 0.42, 0.46))

    tb(page, fitz.Rect(60, H - 130, W - 60, H - 96),
       "%d pages of the board's paper" % (last - first + 1),
       fontname="helv", fontsize=11, align=1, color=(0.55, 0.55, 0.6))
    return page


def build(folder, name, code, booklet, first, last):
    src_path = os.path.join(folder, "2026.pdf")
    src = fitz.open(src_path)
    if last > src.page_count:
        raise RuntimeError("%s has only %d pages" % (src_path, src.page_count))

    doc = fitz.open()
    title_page(doc, name, code, booklet, first, last)
    doc.insert_pdf(src, from_page=first - 1, to_page=last - 1)
    doc.set_metadata({
        "title": "HSLC 2026 %s - Assamese version" % name,
        "author": "SEBA / ASSEB",
        "subject": "HSLC (Class 10) 2026 question paper, Assamese section of the board's booklet",
        "keywords": "HSLC, SEBA, ASSEB, 2026, question paper, Assamese medium, %s" % name,
    })
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "%s-2026.pdf" % folder)
    doc.save(path, garbage=4, deflate=True)
    doc.close()
    src.close()
    return path, last - first + 1


if __name__ == "__main__":
    for folder, name, code, booklet, first, last in SECTIONS:
        path, pages = build(folder, name, code, booklet, first, last)
        doc = fitz.open(path)
        print("%-24s %3d pages (title + %2d board pages)  %5.1f MB" % (
            path, doc.page_count, pages, os.path.getsize(path) / 1e6))
        doc.close()

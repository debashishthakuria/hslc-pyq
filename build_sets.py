#!/usr/bin/env python3
"""Build one combined PDF per subject: contents page, then for each paper a
separator page followed by the paper itself, newest year first."""
import os, re, sys
import pymupdf as fitz

A4 = fitz.paper_rect("a4")  # 595 x 842

SUBJECTS = [
    ("assamese-mil", "Assamese (MIL)", "01"),
    ("english", "English", "C1"),
    ("general-mathematics", "General Mathematics", "C2"),
    ("general-science", "General Science", "C3"),
    ("social-science", "Social Science", "C4"),
]

OUT = "sets"


def tb(page, rect, text, **kw):
    left = page.insert_textbox(rect, text, **kw)
    if left < 0:
        raise RuntimeError("text did not fit: %r in %s" % (text, rect))
    return left


def contents_page(doc, name, code, papers):
    page = doc.new_page(width=A4.width, height=A4.height)
    W = A4.width
    y = 86
    tb(page, fitz.Rect(60, y, W - 60, y + 34), "HSLC previous-year question papers",
       fontname="hebo", fontsize=20, align=1)
    y += 40
    tb(page, fitz.Rect(60, y, W - 60, y + 62), name,
       fontname="hebo", fontsize=30, align=1)
    y += 70
    tb(page, fitz.Rect(60, y, W - 60, y + 22), "Full set: %d papers, newest first" % len(papers),
       fontname="helv", fontsize=12.5, align=1, color=(0.35, 0.35, 0.38))
    y += 20
    tb(page, fitz.Rect(60, y, W - 60, y + 18),
       "Subject Code %s  \u00b7  SEBA / ASSEB, Assam, Class 10" % code,
       fontname="helv", fontsize=10.5, align=1, color=(0.45, 0.45, 0.48))

    y += 50
    x_year, x_code, x_pages, x_start = 78, 168, 262, 470
    for x, label in ((x_year, "YEAR"), (x_code, "CODE"), (x_pages, "PAGES"), (x_start, "IN THIS FILE")):
        page.insert_text((x, y), label, fontname="hebo", fontsize=10, color=(0.4, 0.4, 0.45))
    page.draw_line(fitz.Point(70, y + 7), fitz.Point(W - 70, y + 7), color=(0.75, 0.75, 0.78), width=0.7)

    y += 30
    for p in papers:
        page.insert_text((x_year, y), "HSLC %s" % p["year"], fontname="hebo", fontsize=12.5)
        page.insert_text((x_code, y), p["code"], fontname="helv", fontsize=11, color=(0.35, 0.35, 0.4))
        page.insert_text((x_pages, y), "%d pp" % p["pages"], fontname="helv", fontsize=11, color=(0.35, 0.35, 0.4))
        page.insert_text((x_start, y), "page %d" % p["start"], fontname="helv", fontsize=11.5)
        y += 26

    tb(page, fitz.Rect(70, 745, W - 70, 800),
       "Each paper starts on the page after its separator page. Page numbers are this file's own pages, "
       "contents page counted as page 1.",
       fontname="helv", fontsize=9.5, align=1, color=(0.45, 0.45, 0.48))
    return page


def separator_page(doc, year, name, code, idx, total):
    page = doc.new_page(width=A4.width, height=A4.height)
    W, H = A4.width, A4.height
    cy = H / 2 - 60
    tb(page, fitz.Rect(50, cy, W - 50, cy + 100), "HSLC %s" % year,
       fontname="hebo", fontsize=54, align=1)
    tb(page, fitz.Rect(50, cy + 120, W - 50, cy + 175), name,
       fontname="helv", fontsize=26, align=1)
    tb(page, fitz.Rect(50, cy + 190, W - 50, cy + 225), "Subject Code %s" % code,
       fontname="helv", fontsize=14, align=1, color=(0.35, 0.35, 0.4))
    tb(page, fitz.Rect(50, H - 110, W - 50, H - 84), "Paper %d of %d" % (idx, total),
       fontname="helv", fontsize=11, align=1, color=(0.5, 0.5, 0.55))
    return page


def build(folder, name, code):
    years = sorted([int(f[:-4]) for f in os.listdir(folder) if re.fullmatch(r"\d{4}\.pdf", f)], reverse=True)
    pages_of = {y: fitz.open(os.path.join(folder, "%d.pdf" % y)).page_count for y in years}
    papers = []
    cursor = 2
    for y in years:
        papers.append({"year": y, "code": code, "pages": pages_of[y], "start": cursor + 1, "sep": cursor})
        cursor += 1 + pages_of[y]

    doc = fitz.open()
    contents_page(doc, name, code, papers)
    for i, p in enumerate(papers, 1):
        separator_page(doc, p["year"], name, code, i, len(papers))
        src = fitz.open(os.path.join(folder, "%d.pdf" % p["year"]))
        doc.insert_pdf(src)
        src.close()
    doc.set_metadata({"title": "HSLC %s - full set of previous-year question papers" % name,
                      "author": "SEBA / ASSEB",
                      "subject": "HSLC (Class 10) question papers, %d to %d" % (years[-1], years[0]),
                      "keywords": "HSLC, SEBA, ASSEB, question paper, %s" % name})
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "%s-full-set.pdf" % folder)
    doc.save(path, garbage=4, deflate=True)
    doc.close()
    expected = 1 + sum(1 + pages_of[y] for y in years)
    return path, expected, papers


if __name__ == "__main__":
    for folder, name, code in SUBJECTS:
        path, expected, papers = build(folder, name, code)
        size = os.path.getsize(path)
        print("%-22s %3d pages (expected %3d)  %6.1f MB  %s" % (
            folder, fitz.open(path).page_count, expected, size / 1e6,
            " ".join(str(p["year"]) for p in papers)))

# HSLC previous-year question papers (SEBA / ASSEB, Class 10)

Previous-year HSLC question papers per subject, as PDFs, served by the page in `index.html` (GitHub Pages).

- `assamese-mil/`, `english/`, `general-mathematics/`, `general-science/`, `social-science/` — one PDF per year, named by year.
- `sets/` — one combined PDF per subject: a contents page, then every year of that subject newest first, each paper preceded by a separator page naming it. These are the print-ready full sets.
- `assamese-medium/` — the Assamese version of the 2026 paper for General Mathematics, General Science and Social Science, cut from the Assamese section of the board's 2026 booklet (from 2026 the board prints each language as its own section). The 2016-2025 papers are one multilingual booklet with the Assamese printed under each English question, so they carry the Assamese version already.
- Every PDF is the board paper as printed, checked against the paper code and year printed on its cover (01 / C1 / C2 / C3 / C4).
- 2022 is missing for every subject because no public collection holds it.

Live: https://debashishthakuria.github.io/hslc-pyq/

Rebuild the combined sets with `python3 build_sets.py` (needs PyMuPDF). Rebuild the Assamese 2026 papers with `python3 build_assamese_2026.py`.

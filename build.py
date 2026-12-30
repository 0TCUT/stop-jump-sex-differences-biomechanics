"""One command for everything: Python analysis -> LaTeX macros -> English & EN-ZH Review PDFs/Word -> Overleaf zip.

    cd Female_Male
    02_Code/.venv/bin/python build.py                 # full build (analysis + English deliverables + Review EN-ZH)
    02_Code/.venv/bin/python build.py --no-analysis   # manuscript build only (English + Review EN-ZH)
    02_Code/.venv/bin/python build.py --bilingual     # fast refresh 05_Output/Review/Manuscript_EN-ZH.{pdf,docx}
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE = ROOT / "02_Code"
MS = ROOT / "03_Manuscript"
OUT = ROOT / "05_Output"
LATEX_BUILD = ROOT / ".build" / "latex"

PDF_DIR = OUT / "PDF"
WORD_DIR = OUT / "Word"
REVIEW_DIR = OUT / "Review"
FIGURES_OUT_DIR = OUT / "Figures"
SOURCE_DIR = OUT / "LaTeX_Source"

PY = CODE / ".venv" / "bin" / "python"
EN_WRAPPERS: dict[str, str] = {"manuscript_en": "Manuscript.pdf"}
REVIEW_WRAPPER = "manuscript_review_en_zh"


def run(cmd: list[str | Path], cwd: Path) -> None:
    print("$", " ".join(map(str, cmd)))
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)


def check_no_hand_typed_stats() -> None:
    """Fail if any test statistic was typed by hand in English or Chinese (\\cn{}) prose."""
    patterns = [
        r"F\s*\(\s*\d+\s*,\s*\d+\s*\)\s*=\s*\d",
        r"t\s*\(\s*\d+\s*\)\s*=\s*-?\d",
        r"\\eta_p\^2\s*=\s*\d",
    ]
    bad: list[str] = []
    for f in sorted((MS / "content").glob("*.tex")):
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if line.lstrip().startswith("%"):
                continue
            if any(re.search(p, line) for p in patterns):
                bad.append(f"{f.name}:{i}")
    if bad:
        sys.exit("Hand-typed statistics found (use macros in generated/macros_statistics.tex): " + ", ".join(bad))


def strip_cn_and_cjk_comments(text: str) -> str:
    """Strip \\cn{...}, \\cncap{...}, \\PaperTitleZH, and CJK comments for pure-English submission."""
    for macro in ("cn", "cncap"):
        token = "\\" + macro + "{"
        out, i, n = [], 0, len(text)
        while i < n:
            pos = text.find(token, i)
            if pos == -1:
                out.append(text[i:])
                break
            out.append(text[i:pos])
            depth, j = 1, pos + len(token)
            while j < n and depth > 0:
                if text[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if text[j] == "{":
                    depth += 1
                elif text[j] == "}":
                    depth -= 1
                j += 1
            while j < n and text[j] in " \t":
                j += 1
            if j < n and text[j] == "\n" and (pos == 0 or text[pos - 1] == "\n"):
                j += 1
            i = j
        text = "".join(out)
    lines = []
    for ln in text.splitlines():
        if ln.lstrip().startswith("%") and re.search(r"[\u4e00-\u9fff]", ln):
            continue
        if ln.lstrip().startswith(r"\newcommand{\PaperTitleZH}"):
            continue
        lines.append(ln)
    return "\n".join(lines) + "\n"


def export_standalone_figures() -> None:
    """Export journal-ready standalone figures in both PDF (vector) and TIF (300-DPI LZW RGB)."""
    pdf_out = FIGURES_OUT_DIR / "PDF"
    tif_out = FIGURES_OUT_DIR / "TIF"
    pdf_out.mkdir(parents=True, exist_ok=True)
    tif_out.mkdir(parents=True, exist_ok=True)
    for old_f in FIGURES_OUT_DIR.glob("Figure_*"):
        if old_f.is_file():
            old_f.unlink()
    for f in sorted((MS / "figures").glob("Figure_*.pdf")):
        shutil.copy2(f, pdf_out / f.name)
        tif = f.with_suffix(".tif")
        if not tif.exists():
            sys.exit(f"Missing paired TIFF figure: {tif}")
        shutil.copy2(tif, tif_out / tif.name)


def build_overleaf_zip() -> Path:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    out = SOURCE_DIR / "Overleaf_Source.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for w in EN_WRAPPERS:
            f = MS / f"{w}.tex"
            z.writestr(f.name, strip_cn_and_cjk_comments(f.read_text()))
        for f in [MS / "references.bib", *MS.glob("*.cls"), *MS.glob("*.bst")]:
            if f.exists():
                z.write(f, f.relative_to(MS))
        z.writestr(
            ".latexmkrc",
            "$pdf_mode = 5;\n"
            "$xelatex = 'xelatex -interaction=nonstopmode -file-line-error -synctex=1 %O %S';\n"
            "$out_dir = 'build';\n",
        )
        for f in sorted((MS / "content").glob("*.tex")):
            z.writestr(str(f.relative_to(MS)), strip_cn_and_cjk_comments(f.read_text()))
        for f in sorted((MS / "generated").glob("*.tex")):
            z.write(f, f.relative_to(MS))
        for f in sorted((MS / "figures").glob("*.pdf")):
            z.write(f, f.relative_to(MS))
    return out


def verify_outputs(bilingual_only: bool = False) -> None:
    """Assert 0 CJK in English deliverables and synced Chinese translations in 05_Output/Review/."""
    from docx import Document
    from pypdf import PdfReader

    def has_cjk(s: str) -> bool:
        return bool(re.search(r"[\u4e00-\u9fff]", s))

    rev_pdf = " ".join(p.extract_text() for p in PdfReader(REVIEW_DIR / "Manuscript_EN-ZH.pdf").pages)
    if not has_cjk(rev_pdf):
        sys.exit("Verification failed: 05_Output/Review/Manuscript_EN-ZH.pdf is missing Chinese translations!")
    rev_doc = Document(REVIEW_DIR / "Manuscript_EN-ZH.docx")
    rev_docx_txt = "\n".join(p.text for p in rev_doc.paragraphs)
    if not has_cjk(rev_docx_txt) or "CNSTART" in rev_docx_txt or "CNEND" in rev_docx_txt:
        sys.exit("Verification failed: 05_Output/Review/Manuscript_EN-ZH.docx missing Chinese or has leftover markers!")

    if bilingual_only:
        print("Verification passed: EN-ZH synced in 05_Output/Review/.")
        return

    for out_pdf_name in EN_WRAPPERS.values():
        t = " ".join(p.extract_text() for p in PdfReader(PDF_DIR / out_pdf_name).pages)
        if has_cjk(t):
            sys.exit(f"Verification failed: CJK characters leaked into 05_Output/PDF/{out_pdf_name}!")
    en_doc = Document(WORD_DIR / "Manuscript.docx")
    if has_cjk("\n".join(p.text for p in en_doc.paragraphs)):
        sys.exit("Verification failed: CJK characters leaked into 05_Output/Word/Manuscript.docx!")
    with zipfile.ZipFile(SOURCE_DIR / "Overleaf_Source.zip") as z:
        for name in z.namelist():
            if name.endswith(".tex"):
                txt = z.read(name).decode()
                if has_cjk(txt) or r"\cn{" in txt or r"\cncap{" in txt:
                    sys.exit(f"Verification failed: CJK or \\cn macro leaked into Overleaf_Source.zip ({name})!")

    # Verify every figure has both .pdf and .tif, and zero .png exist in figures/outputs
    pdfs = {p.stem for p in (FIGURES_OUT_DIR / "PDF").glob("Figure_*.pdf")}
    tifs = {p.stem for p in (FIGURES_OUT_DIR / "TIF").glob("Figure_*.tif")}
    if not pdfs or pdfs != tifs:
        sys.exit(f"Verification failed: PDF/TIF figure mismatch (PDF={sorted(pdfs)}, TIF={sorted(tifs)})!")
    leaked_pngs = [
        *list((MS / "figures").glob("*.png")),
        *list((CODE / "outputs").glob("*.png")),
        *list(FIGURES_OUT_DIR.rglob("*.png")),
    ]
    if leaked_pngs:
        sys.exit("Verification failed: stray .png figure files found: " + ", ".join(map(str, leaked_pngs)))
    print("Verification passed: 0 CJK in English deliverables; all figures unified as PDF + 300-DPI LZW TIF; EN-ZH synced in 05_Output/Review/.")


def main() -> None:
    bilingual_only = "--bilingual" in sys.argv
    for d in (PDF_DIR, WORD_DIR, REVIEW_DIR, FIGURES_OUT_DIR, SOURCE_DIR, LATEX_BUILD):
        d.mkdir(parents=True, exist_ok=True)

    if not bilingual_only and "--no-analysis" not in sys.argv:
        run([PY, "run_analysis.py"], CODE)
    check_no_hand_typed_stats()

    if bilingual_only:
        run(["latexmk", f"{REVIEW_WRAPPER}.tex"], MS)
        shutil.copy2(LATEX_BUILD / f"{REVIEW_WRAPPER}.pdf", REVIEW_DIR / "Manuscript_EN-ZH.pdf")
        run([PY, "tools/export_docx.py", "--bilingual"], MS)
        verify_outputs(bilingual_only=True)
        print("Done: 05_Output/Review/{Manuscript_EN-ZH.pdf, Manuscript_EN-ZH.docx}")
        return

    all_wrappers = [*EN_WRAPPERS.keys(), REVIEW_WRAPPER]
    run(["latexmk", *[f"{w}.tex" for w in all_wrappers]], MS)
    for w, out_pdf_name in EN_WRAPPERS.items():
        shutil.copy2(LATEX_BUILD / f"{w}.pdf", PDF_DIR / out_pdf_name)
    shutil.copy2(LATEX_BUILD / f"{REVIEW_WRAPPER}.pdf", REVIEW_DIR / "Manuscript_EN-ZH.pdf")

    run([PY, "tools/export_docx.py"], MS)
    run([PY, "tools/export_docx.py", "--bilingual"], MS)
    export_standalone_figures()
    print("Wrote", build_overleaf_zip())
    verify_outputs(bilingual_only=False)
    print("Done:")
    print("  PDF     : 05_Output/PDF/Manuscript.pdf")
    print("  Word    : 05_Output/Word/Manuscript.docx")
    print("  Figures : 05_Output/Figures/{PDF/*.pdf, TIF/*.tif}")
    print("  Source  : 05_Output/LaTeX_Source/Overleaf_Source.zip")
    print("  Data    : 05_Output/Supplementary_Data/")
    print("  Review  : 05_Output/Review/{Manuscript_EN-ZH.pdf, Manuscript_EN-ZH.docx}")


if __name__ == "__main__":
    main()

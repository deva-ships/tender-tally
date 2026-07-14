"""
Render tender pages to PNG images so they can be read (OCR by eye).

Most bank/BOQ tenders arrive as scanned PDFs with no text layer, so text
extractors return nothing. Rendering each page to an image lets you read the
handwritten rates directly. Use a high DPI so small handwriting stays legible.

Usage:
    # render every page of every PDF in a folder
    python render_tender.py --indir "input" --outdir "pages" --dpi 200

    # render one file
    python render_tender.py --pdf "input/2026-07-01 12-41.pdf" --outdir "pages"

    # zoom into one region of one page to double-check a single cell
    # region is fractional: x0 y0 x1 y1 in 0..1 of the page (left top right bottom)
    python render_tender.py --pdf "input/foo.pdf" --page 1 --outdir "pages" \
        --dpi 600 --crop 0.55 0.30 1.00 0.42

Needs PyMuPDF:  pip install pymupdf
"""
import argparse
import os
import glob

import fitz  # PyMuPDF


def render_pdf(pdf_path, outdir, dpi=200, only_page=None, crop=None):
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(pdf_path))[0]
    doc = fitz.open(pdf_path)
    saved = []
    for i, page in enumerate(doc, start=1):
        if only_page and i != only_page:
            continue
        clip = None
        suffix = f"p{i}"
        if crop:
            rect = page.rect
            x0 = rect.x0 + crop[0] * rect.width
            y0 = rect.y0 + crop[1] * rect.height
            x1 = rect.x0 + crop[2] * rect.width
            y1 = rect.y0 + crop[3] * rect.height
            clip = fitz.Rect(x0, y0, x1, y1)
            suffix = f"p{i}_crop"
        pix = page.get_pixmap(dpi=dpi, clip=clip)
        out = os.path.join(outdir, f"{stem}__{suffix}.png")
        pix.save(out)
        saved.append(out)
    doc.close()
    return saved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", help="single PDF to render")
    ap.add_argument("--indir", help="folder of PDFs to render")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--page", type=int, default=None, help="render only this 1-based page")
    ap.add_argument("--crop", type=float, nargs=4, default=None,
                    metavar=("X0", "Y0", "X1", "Y1"),
                    help="fractional region 0..1 (left top right bottom) to zoom into")
    args = ap.parse_args()

    pdfs = []
    if args.pdf:
        pdfs.append(args.pdf)
    if args.indir:
        pdfs.extend(sorted(glob.glob(os.path.join(args.indir, "*.pdf"))))
    if not pdfs:
        ap.error("give --pdf or --indir")

    total = 0
    for p in pdfs:
        saved = render_pdf(p, args.outdir, dpi=args.dpi, only_page=args.page, crop=args.crop)
        total += len(saved)
        for s in saved:
            print("wrote", s)
    print(f"done: {total} image(s) at {args.dpi} DPI in {args.outdir}")


if __name__ == "__main__":
    main()

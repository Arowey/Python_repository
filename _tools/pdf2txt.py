# -*- coding: utf-8 -*-
"""Dump PDF text with PyMuPDF using block layout order (readable reading order)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "env_pdf"))
import pymupdf


def dump(path, out=None):
    doc = pymupdf.open(path)
    lines = []
    lines.append(f"### FILE: {os.path.basename(path)}  pages={doc.page_count}")
    for pno in range(doc.page_count):
        page = doc[pno]
        lines.append(f"\n########## PAGE {pno + 1} ##########")
        blocks = page.get_text("blocks", sort=True)
        for b in blocks:
            x0, y0, x1, y1, text, bno, btype = b[:7]
            if btype != 0:
                continue
            for ln in text.splitlines():
                if ln.strip():
                    lines.append(ln.rstrip())
    txt = "\n".join(lines) + "\n"
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(txt)
    else:
        sys.stdout.write(txt)


if __name__ == "__main__":
    dump(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

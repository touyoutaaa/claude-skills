#!/usr/bin/env python3
"""Replace text in a .typ resume, recompile, and verify the PDF text.

Usage:
    python3 typst_replace.py --typ resume.typ --out resume.pdf \
        --old "2026.09 – 至今" --new "2026.09 – 2027.01" [--typst typst]
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--typ", required=True, help="Path to .typ source")
    ap.add_argument("--out", required=True, help="Path to output PDF")
    ap.add_argument("--old", required=True, help="Exact text to replace")
    ap.add_argument("--new", required=True, help="Replacement text")
    ap.add_argument("--typst", default="typst", help="Path to typst binary")
    args = ap.parse_args()

    typ = Path(args.typ)
    out = Path(args.out)
    src = typ.read_text(encoding="utf-8")
    if args.old not in src:
        print(f"error: {args.old!r} not found in {typ}", file=sys.stderr)
        return 1
    if src.count(args.old) > 1:
        print(f"warning: {args.old!r} appears {src.count(args.old)} times; replacing all", file=sys.stderr)
    typ.write_text(src.replace(args.old, args.new), encoding="utf-8")

    subprocess.run([args.typst, "compile", str(typ), str(out)], check=True)

    try:
        from pypdf import PdfReader
    except ImportError:
        print("compiled; pypdf not installed, skipping text verification")
        return 0

    reader = PdfReader(str(out))
    text = "".join(page.extract_text() for page in reader.pages)
    ok = args.new in text and args.old not in text
    print(f"pages: {len(reader.pages)}; replaced: {ok}")
    for line in text.splitlines():
        if args.new in line:
            print(line)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

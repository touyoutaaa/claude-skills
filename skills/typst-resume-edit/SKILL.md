---
name: typst-resume-edit
description: Edit a Typst-compiled resume/CV PDF (change dates, titles, text) by modifying the .typ source and recompiling with Typst. Use when the user asks to change content in a resume PDF that was generated from Typst, or when a PDF's text needs a layout-preserving edit and a .typ source exists.
---

# Typst Resume Edit

Edit a resume PDF by editing its Typst source (`.typ`) and recompiling — never by rasterizing or patching the PDF bytes. This keeps fonts, spacing, and pagination identical.

## Workflow

1. **Locate the source.** The PDF is usually next to its `resume.typ` (or `*.typ`) and any `photo.jpg`. If the user gives a PDF in a temp/WeChat path that is unreadable, search common locations:
   ```bash
   find ~/Downloads ~/Desktop ~/Documents ~/code -maxdepth 4 \( -iname "*简历*" -o -iname "*resume*" \) 2>/dev/null
   ```
   Confirm the `.typ` compiles to the same PDF (size/page count) before editing.

2. **Get the Typst binary** (if `typst` is not on PATH):
   ```bash
   uname -m   # arm64 -> aarch64-apple-darwin, x86_64 -> x86_64-apple-darwin
   mkdir -p /tmp/typst-dl && cd /tmp/typst-dl
   curl -sL -o typst.tar.xz https://github.com/typst/typst/releases/latest/download/typst-aarch64-apple-darwin.tar.xz
   tar -xf typst.tar.xz && chmod +x typst-*/typst
   ```
   Verify with `typst --version`.

3. **Find the exact strings** in the `.typ` source with `grep -n`, then back up:
   ```bash
   cp resume.typ resume.typ.bak && cp "胡家祥_简历.pdf" "胡家祥_简历.pdf.bak"
   ```

4. **Replace with sed** (use exact substrings, avoid regex-special chars where possible):
   ```bash
   sed -i '' 's/"2026.09 – 至今"/"2026.09 – 2027.01"/' resume.typ
   ```
   Check the changed line with `sed -n '<line>p' resume.typ`.

5. **Recompile:**
   ```bash
   typst compile resume.typ "胡家祥_简历.pdf"
   ```

6. **Verify** extracted text and page count with pypdf:
   ```bash
   python3 -c "
   from pypdf import PdfReader
   r = PdfReader('胡家祥_简历.pdf')
   print('pages', len(r.pages))
   t = ''.join(p.extract_text() for p in r.pages)
   print([l for l in t.splitlines() if '<changed text>' in l])
   "
   ```
   Optionally render a preview to check layout: `qlmanage -t -s 1400 -o /tmp/preview file.pdf`.

7. **Deliver.** Copy the new PDF into the user's working directory and send it. WeChat temp folders are often write-protected (`Operation not permitted`) — don't fight it; put the PDF in the workspace and tell the user.

## Notes
- Never edit the PDF directly when a `.typ` source exists.
- If the source uses a shared `#entry(title, role, date)` helper, change only the string argument.
- Keep the original em-dash/en-dash style used in the document (e.g. `–` vs `-`).

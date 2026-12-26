"""Markdown to styled PDF. Usage: python src/make_pdf.py reports/REPORT.md [more.md ...]
Needs: pip install markdown playwright; then 'playwright install chromium' (or have Microsoft Edge)."""
import sys
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright

CSS = """
body{font-family:'Segoe UI',Inter,Arial,sans-serif;font-size:10.5pt;line-height:1.45;color:#1f2933;margin:0}
h1{font-size:20pt;color:#14366b;border-bottom:3px solid #2563eb;padding-bottom:6px;margin:0 0 12px}
h2{font-size:13.5pt;color:#1d4ed8;margin:16px 0 7px;break-after:avoid}
h3{font-size:11pt;color:#14366b;margin:12px 0 5px;break-after:avoid}
p{margin:6px 0} ul,ol{margin:5px 0;padding-left:20px} li{margin:3px 0}
table{width:100%;border-collapse:collapse;font-size:9pt;margin:8px 0;break-inside:avoid}
th,td{border:1px solid #cbd5e1;padding:4px 7px;text-align:left;vertical-align:top}
th{background:#e0e9fb;color:#14366b} tr:nth-child(even) td{background:#f6f8fc} tr{break-inside:avoid}
.callout{background:#eef4ff;border-left:5px solid #2563eb;border-radius:4px;padding:8px 14px;margin:10px 0;break-inside:avoid}
pre{background:#f4f6f9;border:1px solid #e2e8f0;border-radius:4px;padding:7px;white-space:pre-wrap;font-size:8pt;break-inside:avoid}
thead:has(th:empty){display:none} p:has(+pre){break-after:avoid}
a{color:#1d4ed8} .pagebreak{break-before:page}
body.memo{font-size:10pt;line-height:1.38} .memo h2{margin:11px 0 4px} .memo table{margin:5px 0}
"""
FOOTER = ('<div style="width:100%;font-size:8px;color:#64748b;text-align:center;font-family:Arial">'
          'Zippto Night Owl · Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>')


def launch(p):
    try:
        return p.chromium.launch()
    except Exception:
        return p.chromium.launch(channel="msedge")  # Edge ships with Windows


with sync_playwright() as p:
    browser = launch(p)
    page = browser.new_page()
    for name in sys.argv[1:]:
        src = Path(name)
        body = markdown.markdown(src.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "md_in_html"])
        cls = "memo" if "memo" in src.stem else "report"
        page.set_content(f"<meta charset='utf-8'><style>{CSS}</style><body class='{cls}'>{body}</body>")
        page.pdf(path=str(src.with_suffix(".pdf")), format="A4", print_background=True,
                 display_header_footer=True, header_template="<span></span>", footer_template=FOOTER,
                 margin={"top": "18mm", "bottom": "18mm", "left": "18mm", "right": "18mm"})
        print("Wrote", src.with_suffix(".pdf"))
    browser.close()
"""Turns the two main documents into PDF files (needs: markdown and playwright)."""
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent.parent / "docs"
STYLE = """body{font:10.5pt/1.55 'DejaVu Sans','Segoe UI',sans-serif;color:#222}
h1{font:21pt Georgia,serif;color:#14213d;border-bottom:4px solid #b58a2a;padding-bottom:6px}
h2{font:14.5pt Georgia,serif;color:#14213d;margin-top:20px;border-bottom:1px solid #e5d9bf;break-after:avoid}
h3{color:#14213d;break-after:avoid}
pre{background:#14213d;color:#fdf6e3;padding:10px;white-space:pre-wrap;break-inside:avoid}
code{font-family:'DejaVu Sans Mono',Consolas,monospace;font-size:9pt}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #cdbf9c;padding:5px 7px;text-align:left;vertical-align:top}
th{background:#f3e7c6}tr{break-inside:avoid}img{width:100%;border:1px solid #ccc;margin:6px 0;break-inside:avoid}
a{color:#7a5a10;word-break:break-all}"""


def main():
    jobs = {"INSTALLATION_GUIDE.md": "Step_by_Step_Guide.pdf",
            "PROJECT_DOCUMENTATION.md": "Project_Documentation.pdf"}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for source, target in jobs.items():
            body = markdown.markdown((DOCS / source).read_text(encoding="utf-8"),
                                     extensions=["tables", "fenced_code", "sane_lists"])
            temp = DOCS / "_print.html"
            temp.write_text(f"<meta charset='utf-8'><style>{STYLE}</style>{body}", encoding="utf-8")
            page.goto(temp.as_uri())
            page.pdf(path=str(DOCS / target), format="A4", print_background=True,
                     margin={"top": "16mm", "bottom": "18mm", "left": "15mm", "right": "15mm"},
                     display_header_footer=True, header_template="<span></span>",
                     footer_template="<div style='font-size:8px;width:100%;text-align:center'>"
                                     "LHR Heritage · page <span class='pageNumber'></span></div>")
            temp.unlink()
            print("Created", target)
        browser.close()


if __name__ == "__main__":
    main()

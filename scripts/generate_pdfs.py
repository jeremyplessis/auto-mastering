#!/usr/bin/env python3
"""Génère un PDF pour chaque fichier .md du projet (sauf AGENTS.md),
en appliquant la charte graphique définie dans docs/charte-graphique.md.

Usage :
    python3 scripts/generate_pdfs.py
"""

import os
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE = {"AGENTS.md"}

CSS = """
@page {
    size: A4;
    margin: 2cm 1.8cm;
    @bottom-center {
        content: counter(page);
        font-family: 'JetBrains Mono', monospace;
        font-size: 9pt;
        color: #6B7280;
    }
}
body {
    background: #FAFAF8;
    color: #1A1A2E;
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 10.5pt;
    line-height: 1.6;
    max-width: 100%;
}
h1, h2, h3, h4 {
    font-family: 'Inter', 'Poppins', sans-serif;
    font-weight: 700;
    color: #1A1A2E;
    border-bottom: 2px solid #FF6B35;
    padding-bottom: 4px;
    margin-top: 1.4em;
}
h1 { font-size: 20pt; }
h2 { font-size: 15pt; border-bottom-color: #7C3AED; }
h3 { font-size: 12.5pt; }
a { color: #FF6B35; text-decoration: none; }
code, pre {
    font-family: 'JetBrains Mono', monospace;
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 6px;
    color: #7C3AED;
}
code { padding: 1px 5px; font-size: 9.5pt; }
pre { padding: 10px 14px; overflow-x: auto; }
pre code { border: none; background: none; padding: 0; }
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    background: #FFFFFF;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
th {
    background: #FF6B35;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 8px 12px;
}
td {
    padding: 7px 12px;
    border-bottom: 1px solid #E5E7EB;
}
tr:last-child td { border-bottom: none; }
blockquote {
    border-left: 4px solid #7C3AED;
    margin-left: 0;
    padding-left: 14px;
    color: #6B7280;
}
details { margin: 0.5em 0; }
summary {
    cursor: pointer;
    font-weight: 600;
    color: #FF6B35;
}
ul, ol { padding-left: 1.4em; }
li { margin: 2px 0; }
.details-content {
    margin: 0.5em 0 1.5em 1em;
    padding: 10px 16px;
    background: #FFFFFF;
    border-left: 3px solid #7C3AED;
    border-radius: 0 8px 8px 0;
}
"""

import re


def expand_details(md_text: str) -> str:
    """Prétraite le markdown source : remplace chaque bloc <details>...</details>
    par du HTML pur (titre + contenu markdown déjà converti), pour que le
    contenu interne soit correctement rendu (listes, paragraphes)."""
    pattern = re.compile(
        r"<details>\s*<summary>(.*?)</summary>(.*?)</details>",
        flags=re.DOTALL,
    )

    def _replace(match):
        summary = match.group(1).strip()
        inner_md = match.group(2).strip()
        inner_html = markdown.markdown(inner_md, extensions=["tables", "fenced_code"])
        return f'<h3>{summary}</h3><div class="details-content">{inner_html}</div>'

    return pattern.sub(_replace, md_text)


def find_markdown_files():
    files = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".venv" in path.parts or "__pycache__" in path.parts:
            continue
        if path.name in EXCLUDE:
            continue
        files.append(path)
    return files


def generate_pdf(md_path: Path) -> Path:
    text = md_path.read_text(encoding="utf-8")
    text = expand_details(text)
    html_body = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html"])
    html_doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html_body}</body></html>"
    pdf_path = md_path.with_suffix(".pdf")
    HTML(string=html_doc, base_url=str(ROOT)).write_pdf(str(pdf_path))
    return pdf_path


def main():
    files = find_markdown_files()
    if not files:
        print("Aucun fichier .md à convertir (hors AGENTS.md).")
        return 0
    for md_path in files:
        pdf_path = generate_pdf(md_path)
        rel = pdf_path.relative_to(ROOT)
        print(f"  {md_path.relative_to(ROOT)} -> {rel}")
    print(f"{len(files)} PDF généré(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Shared PDF-building helper for this demo, used by both simulate_quotes.py
(to produce the PDF that "succeeded" at send time) and reconcile.py (to
regenerate a PDF that was found missing later). Factored out on 31/12/2026
after a bug was found: simulate_quotes.py never actually created a PDF for
ANY quote, including the ~85% marked pdf_generated_at_send_time == "yes" -
see the comment in simulate_quotes.py for the full story.
"""
import pathlib

from fpdf import FPDF


def generate_pdf(pdf_dir: pathlib.Path, row: dict, note: str) -> pathlib.Path:
    """Write data/pdfs/<quote_id>.pdf for `row`, with `note` as the italic
    footer line explaining how this particular PDF came to exist (generated
    normally at send time, vs. regenerated later by the watchdog)."""
    pdf_dir.mkdir(parents=True, exist_ok=True)
    out_path = pdf_dir / f"{row['quote_id']}.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, "Quote (synthetic demo document)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.ln(4)
    pdf.cell(0, 8, f"Quote ID: {row['quote_id']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Company: {row['company']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Item: {row['item']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Original timestamp: {row['timestamp']}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 6, note)
    pdf.output(str(out_path))
    return out_path

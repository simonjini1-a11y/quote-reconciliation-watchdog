#!/usr/bin/env python3
"""
Builds docs/index.html: a small public dashboard summarizing the latest
and historical reconciliation runs. Published via GitHub Pages so the
result is a live, checkable link, not a screenshot or a claim.
"""
import csv
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUN_LOG = ROOT / "data" / "run_log.csv"
LEDGER = ROOT / "data" / "quotes_ledger.csv"
OUT = ROOT / "docs" / "index.html"

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Quote-PDF Reconciliation Watchdog</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 860px;
         margin: 40px auto; padding: 0 20px; line-height: 1.5; }}
  h1 {{ font-size: 1.5rem; }}
  .stat-row {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 20px 0; }}
  .stat {{ flex: 1; min-width: 140px; border: 1px solid #8884; border-radius: 10px;
          padding: 14px 16px; }}
  .stat .n {{ font-size: 1.8rem; font-weight: 700; }}
  .stat .l {{ font-size: 0.8rem; opacity: 0.7; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th, td {{ text-align: left; padding: 6px 8px; border-bottom: 1px solid #8883; }}
  code {{ background: #8882; padding: 1px 5px; border-radius: 4px; }}
  footer {{ margin-top: 40px; font-size: 0.8rem; opacity: 0.6; }}
</style>
</head>
<body>
<h1>Quote-PDF Reconciliation Watchdog</h1>
<p>A live, scheduled demo of a stable-id reconciliation pattern: originally built
to fix a production bug where quotes were matched by spreadsheet row position
(which silently broke on re-sort), replaced with a stable id derived from the
quote itself. This repo runs on a schedule via GitHub Actions against fully
synthetic data - no real company, customer, or product data appears anywhere
here.</p>

<div class="stat-row">
  <div class="stat"><div class="n">{n_runs}</div><div class="l">runs so far</div></div>
  <div class="stat"><div class="n">{total_quotes}</div><div class="l">synthetic quotes tracked</div></div>
  <div class="stat"><div class="n">{total_recovered}</div><div class="l">PDFs recovered total</div></div>
  <div class="stat"><div class="n">{last_run}</div><div class="l">last run (UTC)</div></div>
</div>

<h2>Run history</h2>
<table>
<tr><th>Run (UTC)</th><th>Total quotes</th><th>Missing found</th><th>Recovered ids</th></tr>
{rows_html}
</table>

<footer>
Source: <a href="https://github.com/{repo}">github.com/{repo}</a> &middot;
regenerated automatically on each scheduled run.
</footer>
</body>
</html>
"""


def main(repo: str = "simonjini1-a11y/quote-reconciliation-watchdog"):
    if not RUN_LOG.exists():
        print("No run log yet - run reconcile.py first.")
        return

    with RUN_LOG.open(newline="") as f:
        runs = list(csv.DictReader(f))

    total_quotes = 0
    if LEDGER.exists():
        with LEDGER.open(newline="") as f:
            total_quotes = sum(1 for _ in csv.DictReader(f))

    total_recovered = sum(int(r["missing_found"]) for r in runs)
    last_run = runs[-1]["run_at"] if runs else "-"

    rows_html = "\n".join(
        f"<tr><td>{html.escape(r['run_at'])}</td>"
        f"<td>{html.escape(r['total_quotes'])}</td>"
        f"<td>{html.escape(r['missing_found'])}</td>"
        f"<td><code>{html.escape(r['recovered_ids']) or '&mdash;'}</code></td></tr>"
        for r in reversed(runs[-30:])
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(TEMPLATE.format(
        n_runs=len(runs),
        total_quotes=total_quotes,
        total_recovered=total_recovered,
        last_run=last_run,
        rows_html=rows_html,
        repo=repo,
    ))
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()

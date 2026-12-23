#!/usr/bin/env python3
"""
Simulates a steady stream of inbound quote requests, the way they'd arrive by
email into a sales mailbox. This is 100% synthetic data: fake companies, fake
lab-equipment line items. No real customer or business data is used anywhere
in this project.

Appends new rows to data/quotes_ledger.csv.

Each run also randomly "forgets" to generate a PDF for a small percentage of
quotes (simulating a transient failure during the original send), which is
exactly the kind of gap the reconcile step is designed to catch and fix.
"""
import csv
import random
import string
import datetime
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "data" / "quotes_ledger.csv"

FAKE_COMPANIES = [
    "Acme Analytical Labs", "Northbridge Diagnostics", "Blue Harbor Testing",
    "Fieldstone Materials Co.", "Clearwater QC Services", "Summit Bio Labs",
    "Ridgeline Instruments", "Harborview Research Group", "Meridian Sciences",
    "Cobalt Precision Labs", "Brightline Analytics", "Stonegate Diagnostics",
]
FAKE_ITEMS = [
    "Benchtop Spectrometer Model X200", "Portable Particle Counter P-40",
    "UV-Vis Analyzer Series 7", "Handheld Raman Scanner",
    "Lab Centrifuge C-900", "Gas Chromatograph GC-Lite",
    "Digital Refractometer DR-5", "Micro-pH Meter Kit",
]


def random_id(ts: datetime.datetime) -> str:
    """Stable key: derived from the timestamp + a short random suffix.

    This mirrors the real-world fix: the original automation keyed quotes by
    their row position in a spreadsheet, which silently broke the moment the
    sheet was sorted or filtered. Keying by a timestamp-derived, immutable id
    instead means a quote's identity never shifts underneath it.
    """
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"Q-{ts.strftime('%Y%m%d%H%M%S')}-{suffix}"


def load_existing_ids():
    if not LEDGER.exists():
        return set()
    with LEDGER.open(newline="") as f:
        return {row["quote_id"] for row in csv.DictReader(f)}


def main(n_new: int = 8, pdf_failure_rate: float = 0.15):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    existing_ids = load_existing_ids()
    is_new_file = not LEDGER.exists()

    rows = []
    now = datetime.datetime.now(datetime.timezone.utc)
    for i in range(n_new):
        ts = now - datetime.timedelta(minutes=random.randint(0, 600))
        qid = random_id(ts)
        while qid in existing_ids:
            qid = random_id(ts)
        existing_ids.add(qid)
        pdf_generated = random.random() > pdf_failure_rate
        rows.append({
            "quote_id": qid,
            "company": random.choice(FAKE_COMPANIES),
            "item": random.choice(FAKE_ITEMS),
            "timestamp": ts.isoformat(timespec="seconds") + "Z",
            "status": "sent",
            "pdf_generated_at_send_time": "yes" if pdf_generated else "no",
        })

    with LEDGER.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        if is_new_file:
            writer.writeheader()
        writer.writerows(rows)

    print(f"Appended {len(rows)} new synthetic quotes to {LEDGER}")


if __name__ == "__main__":
    main()

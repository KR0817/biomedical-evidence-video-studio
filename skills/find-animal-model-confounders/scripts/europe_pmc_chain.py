#!/usr/bin/env python3
"""Retrieve forward citations or backward references from Europe PMC."""

from __future__ import annotations

import argparse
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def fetch_json(url: str) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "animal-model-confounder-radar/1.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.loads(response.read())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="MED", help="Europe PMC source, usually MED or PMC")
    parser.add_argument("--id", required=True, help="PMID, PMCID numeric ID, or Europe PMC ID")
    parser.add_argument("--direction", required=True, choices=["citations", "references"])
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=10)
    parser.add_argument("--json-out", required=True)
    parser.add_argument("--csv-out")
    args = parser.parse_args()

    records: list[dict[str, Any]] = []
    total = 0
    for page in range(1, args.max_pages + 1):
        query = urllib.parse.urlencode(
            {"page": page, "pageSize": args.page_size, "format": "json"}
        )
        url = f"{BASE}/{args.source}/{args.id}/{args.direction}?{query}"
        payload = fetch_json(url)
        key = "citationList" if args.direction == "citations" else "referenceList"
        item_key = "citation" if args.direction == "citations" else "reference"
        block = payload.get(key, {})
        total = int(block.get("totalHits", payload.get("hitCount", 0)) or 0)
        items = block.get(item_key, []) or []
        records.extend(items)
        if len(items) < args.page_size:
            break

    result = {
        "source": args.source,
        "id": args.id,
        "direction": args.direction,
        "total": total,
        "returned": len(records),
        "records": records,
    }
    json_path = Path(args.json_out).resolve()
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.csv_out:
        csv_path = Path(args.csv_out).resolve()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        fields = ["id", "source", "title", "authorString", "journalAbbreviation", "pubYear", "volume", "issue", "pageInfo", "doi", "pmid", "pmcid"]
        with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(records)

    print(f"Europe PMC {args.direction}: total={total}; exported={len(records)}")
    print(json_path)


if __name__ == "__main__":
    main()

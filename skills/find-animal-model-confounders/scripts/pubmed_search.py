#!/usr/bin/env python3
"""Search PubMed through NCBI E-utilities and export article metadata."""

from __future__ import annotations

import argparse
import csv
import json
import os
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def request(url: str, email: str | None) -> bytes:
    headers = {"User-Agent": f"animal-model-confounder-radar/1.0 ({email or 'no-email'})"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as response:
        return response.read()


def text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return "".join(node.itertext()).strip()


def article_year(article: ET.Element) -> str:
    for path in (
        ".//JournalIssue/PubDate/Year",
        ".//ArticleDate/Year",
        ".//PubDate/MedlineDate",
    ):
        value = text(article.find(path))
        if value:
            return value[:4]
    return ""


def parse_article(article: ET.Element) -> dict[str, Any]:
    pmid = text(article.find(".//PMID"))
    title = text(article.find(".//ArticleTitle"))
    journal = text(article.find(".//Journal/Title"))
    abstract_parts = []
    for part in article.findall(".//Abstract/AbstractText"):
        label = part.attrib.get("Label")
        value = text(part)
        abstract_parts.append(f"{label}: {value}" if label and value else value)

    authors = []
    for author in article.findall(".//AuthorList/Author"):
        collective = text(author.find("CollectiveName"))
        if collective:
            authors.append(collective)
            continue
        name = " ".join(filter(None, [text(author.find("ForeName")), text(author.find("LastName"))]))
        if name:
            authors.append(name)

    ids: dict[str, str] = {}
    for item in article.findall(".//PubmedData/ArticleIdList/ArticleId"):
        value = text(item)
        if value:
            ids[item.attrib.get("IdType", "other")] = value

    return {
        "pmid": pmid,
        "pmcid": ids.get("pmc", ""),
        "doi": ids.get("doi", ""),
        "title": title,
        "journal": journal,
        "year": article_year(article),
        "authors": authors,
        "abstract": "\n".join(filter(None, abstract_parts)),
        "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    parser.add_argument("--max-results", type=int, default=100)
    parser.add_argument("--sort", default="relevance", choices=["relevance", "pub date", "first author", "journal"])
    parser.add_argument("--email", default=os.environ.get("NCBI_EMAIL"))
    parser.add_argument("--api-key", default=os.environ.get("NCBI_API_KEY"))
    parser.add_argument("--json-out", required=True)
    parser.add_argument("--csv-out")
    args = parser.parse_args()

    common = {
        "db": "pubmed",
        "retmode": "json",
        "tool": "animal_model_confounder_radar",
    }
    if args.email:
        common["email"] = args.email
    if args.api_key:
        common["api_key"] = args.api_key

    search_params = {
        **common,
        "term": args.query,
        "retmax": str(args.max_results),
        "sort": args.sort,
    }
    search_url = f"{BASE}/esearch.fcgi?{urllib.parse.urlencode(search_params)}"
    search_data = json.loads(request(search_url, args.email))
    result = search_data["esearchresult"]
    pmids = result.get("idlist", [])

    articles: list[dict[str, Any]] = []
    if pmids:
        time.sleep(0.11 if args.api_key else 0.34)
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "rettype": "abstract",
            "tool": common["tool"],
        }
        if args.email:
            fetch_params["email"] = args.email
        if args.api_key:
            fetch_params["api_key"] = args.api_key
        fetch_url = f"{BASE}/efetch.fcgi?{urllib.parse.urlencode(fetch_params)}"
        root = ET.fromstring(request(fetch_url, args.email))
        articles = [parse_article(item) for item in root.findall(".//PubmedArticle")]

    payload = {
        "query": args.query,
        "count": int(result.get("count", 0)),
        "returned": len(articles),
        "pmids": pmids,
        "articles": articles,
    }
    json_path = Path(args.json_out).resolve()
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.csv_out:
        csv_path = Path(args.csv_out).resolve()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
            fields = ["pmid", "pmcid", "doi", "title", "journal", "year", "authors", "abstract", "pubmed_url"]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for item in articles:
                row = dict(item)
                row["authors"] = "; ".join(item["authors"])
                writer.writerow(row)

    print(f"PubMed total: {payload['count']}; exported: {payload['returned']}")
    print(json_path)


if __name__ == "__main__":
    main()

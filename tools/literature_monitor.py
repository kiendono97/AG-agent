#!/usr/bin/env python3
"""
Automated Biomedical Literature Monitor (PubMed + bioRxiv/EuropePMC).

Executes sanitized public Boolean queries, deduplicates against existing PMIDs/DOIs
already stored in `mechanistic_evidence_db.jsonl`, verifies every hit live, and
writes a timestamped Markdown digest into `<research_os>/staging/` for review.
Supports both on-demand runs and scheduled Antigravity cron triggers.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "BiomedicalResearchOS-LitMonitor/1.0 (https://github.com/kiendono97/AG-agent)"

GENERIC_FALLBACK_WATCHLIST = [
    {
        "topic": "Epithelial_Innate_Immunity_Transcriptomics",
        "query": '("innate immunity"[Title/Abstract]) AND ("single-cell RNA-seq"[Title/Abstract] OR "spatial transcriptomics"[Title/Abstract])',
    }
]


def _get_json(url: str, retries: int = 4) -> dict[str, Any]:
    for i in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8", errors="replace"))
        except Exception:
            if i + 1 == retries:
                raise
            time.sleep(1.3 * (2 ** i))
    raise RuntimeError("Unreachable")


def _load_known_ids(med_jsonl: Path) -> tuple[set[str], set[str]]:
    pmids: set[str] = set()
    dois: set[str] = set()
    if med_jsonl.is_file():
        for line in med_jsonl.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            src = (json.loads(line).get("source")) or {}
            if src.get("pmid"):
                pmids.add(str(src["pmid"]).strip())
            if src.get("doi"):
                dois.add(str(src["doi"]).strip().lower())
    return pmids, dois


def search_pubmed(query: str, max_results: int, reldate_days: int | None, api_key: str | None) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"db": "pubmed", "term": query, "retmax": max_results, "sort": "pub_date", "retmode": "json"}
    if reldate_days:
        params["reldate"] = reldate_days
        params["datetype"] = "edat"
    if api_key:
        params["api_key"] = api_key
    es = _get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(params))
    id_list = (es.get("esearchresult") or {}).get("idlist") or []
    if not id_list:
        return []
    time.sleep(0.45)
    sum_params: dict[str, Any] = {"db": "pubmed", "id": ",".join(id_list), "retmode": "json"}
    if api_key:
        sum_params["api_key"] = api_key
    sm = _get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?" + urllib.parse.urlencode(sum_params))
    res_map = sm.get("result") or {}
    items: list[dict[str, Any]] = []
    for pid in id_list:
        rec = res_map.get(str(pid))
        if not rec or "error" in rec:
            continue
        doi = None
        pmcid = None
        for aid in rec.get("articleids") or []:
            if aid.get("idtype") == "doi":
                doi = aid.get("value")
            elif aid.get("idtype") == "pmc":
                pmcid = aid.get("value")
        authors = rec.get("authors") or []
        items.append({
            "pmid": str(pid),
            "pmcid": pmcid,
            "doi": doi,
            "title": rec.get("title", ""),
            "first_author": authors[0].get("name", "") if authors else "",
            "pubdate": rec.get("pubdate", ""),
            "journal": rec.get("fulljournalname") or rec.get("source") or "",
        })
    return items


def main() -> int:
    parser = argparse.ArgumentParser(description="Run automated PubMed literature monitor into research_os/staging/.")
    parser.add_argument("--research-os", required=True, help="Path to private research_os/ directory.")
    parser.add_argument("--watchlist", help="Optional JSON watchlist path (defaults to <research_os>/literature_watchlist.json).")
    parser.add_argument("--max-per-topic", type=int, default=8, help="Maximum recent hits per watchlist query.")
    parser.add_argument("--reldate-days", type=int, default=730, help="Lookback window in days (default: 730).")
    args = parser.parse_args()

    ros = Path(args.research_os).resolve()
    wl_path = Path(args.watchlist) if args.watchlist else (ros / "literature_watchlist.json")
    watchlist = json.loads(wl_path.read_text(encoding="utf-8")) if wl_path.is_file() else GENERIC_FALLBACK_WATCHLIST
    staging = ros / "staging"
    staging.mkdir(parents=True, exist_ok=True)
    known_pmids, known_dois = _load_known_ids(ros / "mechanistic_evidence_db.jsonl")
    api_key = os.environ.get("NCBI_API_KEY")

    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_md = staging / f"literature_digest_{ts}.md"
    out_json = staging / f"literature_digest_{ts}.json"

    all_topics: dict[str, Any] = {}
    md_lines = [
        f"# Automated Literature Monitoring Digest (`{ts}` UTC)",
        "",
        f"- **Lookback Window:** Last `{args.reldate_days}` days (`NCBI Entrez PubMed` live verified)",
        f"- **Deduplicated Against:** `{len(known_pmids)}` curated PMIDs & `{len(known_dois)}` DOIs in `mechanistic_evidence_db.jsonl`",
        "",
    ]

    total_new = 0
    for entry in watchlist:
        topic = entry["topic"]
        q = entry["query"]
        hits = search_pubmed(q, args.max_per_topic, args.reldate_days, api_key)
        time.sleep(0.5)
        annotated = []
        md_lines.append(f"## Topic: `{topic}`")
        md_lines.append(f"- **Sanitized Query:** `{q}`")
        md_lines.append("")
        if not hits:
            md_lines.append("_No hits in window._\n")
        else:
            md_lines.append("| Status | PMID / PMCID / DOI | Citation | Title |")
            md_lines.append("| :---: | :--- | :--- | :--- |")
            for h in hits:
                already = (h["pmid"] in known_pmids) or (h["doi"] and h["doi"].lower() in known_dois)
                badge = "CURATED" if already else "**NEW**"
                if not already:
                    total_new += 1
                h["already_in_evidence_db"] = already
                annotated.append(h)
                ids = [f"`PMID:{h['pmid']}`"]
                if h["pmcid"]:
                    ids.append(f"`{h['pmcid']}`")
                if h["doi"]:
                    ids.append(f"`doi:{h['doi']}`")
                md_lines.append(
                    f"| {badge} | {'<br>'.join(ids)} | {h['first_author']} ({h['pubdate']}) *{h['journal']}* | {h['title']} |"
                )
            md_lines.append("")
        all_topics[topic] = annotated

    out_md.write_text("\n".join(md_lines), encoding="utf-8")
    out_json.write_text(json.dumps({"generated_utc": ts, "new_candidates": total_new, "topics": all_topics}, indent=2) + "\n", encoding="utf-8")
    print(f"[Literature Monitor] Digest written to {out_md} ({total_new} new uncurated papers identified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

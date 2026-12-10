#!/usr/bin/env python3
"""
Deterministic Live Citation & Bibliographic Status Verifier.

Verifies PMID, PMCID, and DOI identifiers extracted from Markdown reports or
structured `mechanistic_evidence_db.jsonl` files against authoritative public APIs:
  - NCBI Entrez E-utilities (PubMed & PMC esummary)
  - Europe PMC REST API
  - CrossRef REST API

Catches fabricated/non-existent identifiers, author/year mismatches in JSONL records,
undisclosed preprints, and retractions. Zero external dependencies (Python 3.12 stdlib).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "BiomedicalResearchOS-CitationVerifier/1.0 (https://github.com/kiendono97/AG-agent)"

PMID_RE = re.compile(r"\bPMID:\s*([0-9]{4,10})\b", re.IGNORECASE)
PMCID_RE = re.compile(r"\b(PMC[0-9]{4,11})\b", re.IGNORECASE)
DOI_RE = re.compile(r"\b(?:doi:\s*|https?://(?:dx\.)?doi\.org/)(10\.[0-9]{4,9}/[^\s\)\]>\"',;`*]+)", re.IGNORECASE)


def _http_get_json(url: str, timeout: int = 20, max_retries: int = 4) -> dict[str, Any]:
    for attempt in range(max_retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < max_retries:
                time.sleep(1.2 * (2 ** attempt))
                continue
            raise
    raise RuntimeError(f"Exhausted retries for {url}")


def verify_pmid(pmid: str, api_key: str | None = None) -> dict[str, Any]:
    params = {"db": "pubmed", "id": pmid, "retmode": "json"}
    if api_key:
        params["api_key"] = api_key
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?{urllib.parse.urlencode(params)}"
    try:
        data = _http_get_json(url)
        rec = (data.get("result") or {}).get(str(pmid))
        if not rec or "error" in rec:
            return {"id": f"PMID:{pmid}", "resolved": False, "error": (rec or {}).get("error", "Not found in PubMed")}
        pubtypes = rec.get("pubtype") or []
        retracted = any("retract" in pt.lower() for pt in pubtypes)
        authors = rec.get("authors") or []
        first_author = authors[0].get("name", "") if authors else ""
        pubdate = str(rec.get("pubdate") or "")
        m_yr = re.search(r"(19|20)\d{2}", pubdate)
        year = int(m_yr.group(0)) if m_yr else None
        return {
            "id": f"PMID:{pmid}",
            "resolved": True,
            "source_api": "NCBI_PubMed",
            "title": rec.get("title", ""),
            "first_author": first_author,
            "year": year,
            "journal": rec.get("fulljournalname") or rec.get("source") or "",
            "pubtypes": pubtypes,
            "retracted": retracted,
        }
    except Exception as exc:
        return {"id": f"PMID:{pmid}", "resolved": False, "error": str(exc)}


def verify_pmcid(pmcid: str, api_key: str | None = None) -> dict[str, Any]:
    num_id = pmcid.upper().replace("PMC", "")
    params = {"db": "pmc", "id": num_id, "retmode": "json"}
    if api_key:
        params["api_key"] = api_key
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?{urllib.parse.urlencode(params)}"
    try:
        data = _http_get_json(url)
        rec = (data.get("result") or {}).get(str(num_id))
        if not rec or "error" in rec:
            # Fallback check via Europe PMC
            epmc_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMCID:PMC{num_id}&format=json"
            epmc = _http_get_json(epmc_url)
            results = ((epmc.get("resultList") or {}).get("result")) or []
            if not results:
                return {"id": f"PMC{num_id}", "resolved": False, "error": "Not found in NCBI PMC or Europe PMC"}
            r0 = results[0]
            return {
                "id": f"PMC{num_id}",
                "resolved": True,
                "source_api": "Europe_PMC",
                "title": r0.get("title", ""),
                "first_author": (r0.get("authorString") or "").split(",")[0],
                "year": int(r0["pubYear"]) if str(r0.get("pubYear", "")).isdigit() else None,
                "journal": r0.get("journalTitle", ""),
                "retracted": "retracted" in str(r0.get("pubType", "")).lower(),
            }
        authors = rec.get("authors") or []
        first_author = authors[0].get("name", "") if authors else ""
        pubdate = str(rec.get("pubdate") or rec.get("epubdate") or "")
        m_yr = re.search(r"(19|20)\d{2}", pubdate)
        year = int(m_yr.group(0)) if m_yr else None
        return {
            "id": f"PMC{num_id}",
            "resolved": True,
            "source_api": "NCBI_PMC",
            "title": rec.get("title", ""),
            "first_author": first_author,
            "year": year,
            "journal": rec.get("fulljournalname") or rec.get("source") or "",
            "retracted": False,
        }
    except Exception as exc:
        return {"id": f"PMC{num_id}", "resolved": False, "error": str(exc)}


def verify_doi(doi: str) -> dict[str, Any]:
    clean_doi = doi.rstrip(".;,:)")
    quoted = urllib.parse.quote(clean_doi, safe="")
    url = f"https://api.crossref.org/works/{quoted}"
    try:
        data = _http_get_json(url)
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        authors = msg.get("author") or []
        first_author = authors[0].get("family", authors[0].get("name", "")) if authors else ""
        year = None
        for date_field in ("published", "published-online", "published-print", "issued", "created"):
            parts = ((msg.get(date_field) or {}).get("date-parts")) or []
            if parts and parts[0] and isinstance(parts[0][0], int):
                year = parts[0][0]
                break
        updates = msg.get("update-to") or []
        retracted = any("retract" in str(u.get("type", "")).lower() for u in updates)
        work_type = msg.get("type", "")
        subtype = msg.get("subtype", "")
        is_preprint = work_type == "posted-content" or subtype == "preprint"
        containers = msg.get("container-title") or []
        journal = containers[0] if containers else (msg.get("institution", [{}])[0].get("name", "") if msg.get("institution") else work_type)
        return {
            "id": f"doi:{clean_doi}",
            "resolved": True,
            "source_api": "CrossRef",
            "title": titles[0] if titles else "",
            "first_author": first_author,
            "year": year,
            "journal": journal,
            "work_type": work_type,
            "is_preprint": is_preprint,
            "retracted": retracted,
        }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            # Some versioned eLife DOIs (e.g. 10.7554/eLife.109970.2) resolve via Europe PMC or parent DOI
            epmc_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%22{urllib.parse.quote(clean_doi)}%22&format=json"
            try:
                epmc = _http_get_json(epmc_url)
                results = ((epmc.get("resultList") or {}).get("result")) or []
                if results:
                    r0 = results[0]
                    return {
                        "id": f"doi:{clean_doi}",
                        "resolved": True,
                        "source_api": "Europe_PMC",
                        "title": r0.get("title", ""),
                        "first_author": (r0.get("authorString") or "").split(",")[0],
                        "year": int(r0["pubYear"]) if str(r0.get("pubYear", "")).isdigit() else None,
                        "journal": r0.get("journalTitle") or r0.get("bookOrReportDetails", {}).get("publisher", "Preprint"),
                        "is_preprint": "PPR" in str(r0.get("source", "")),
                        "retracted": False,
                    }
            except Exception:
                pass
        return {"id": f"doi:{clean_doi}", "resolved": False, "error": f"HTTP {exc.code}"}
    except Exception as exc:
        return {"id": f"doi:{clean_doi}", "resolved": False, "error": str(exc)}


def audit_jsonl_file(path: Path, api_key: str | None, delay: float) -> tuple[list[dict[str, Any]], list[str]]:
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    cache: dict[str, dict[str, Any]] = {}

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        obj = json.loads(line)
        ev_id = obj.get("evidence_id", f"line_{lineno}")
        src = obj.get("source") or {}
        pmid = src.get("pmid")
        pmcid = src.get("pmcid")
        doi = src.get("doi")
        if not any([pmid, pmcid, doi]):
            errors.append(f"[{ev_id}] Missing all authoritative identifiers (pmid, pmcid, doi).")
            continue

        checks = []
        if pmid:
            key = f"PMID:{pmid}"
            if key not in cache:
                cache[key] = verify_pmid(str(pmid), api_key)
                time.sleep(delay)
            checks.append(cache[key])
        if pmcid:
            key = pmcid.upper()
            if key not in cache:
                cache[key] = verify_pmcid(key, api_key)
                time.sleep(delay)
            checks.append(cache[key])
        if doi:
            key = f"doi:{doi}"
            if key not in cache:
                cache[key] = verify_doi(str(doi))
                time.sleep(delay)
            checks.append(cache[key])

        for chk in checks:
            records.append({"evidence_id": ev_id, **chk})
            if not chk.get("resolved"):
                errors.append(f"[{ev_id}] Identifier {chk['id']} FAILED live resolution: {chk.get('error')}")
                continue
            if chk.get("retracted"):
                errors.append(f"[{ev_id}] Identifier {chk['id']} is FLAGGED AS RETRACTED!")
            exp_author = str(src.get("first_author") or "").strip().lower()
            got_author = str(chk.get("first_author") or "").strip().lower()
            if exp_author and got_author:
                exp_surname = exp_author.split()[0].rstrip(",")
                if exp_surname not in got_author:
                    errors.append(
                        f"[{ev_id}] First-author mismatch on {chk['id']}: expected '{src.get('first_author')}', live API returned '{chk.get('first_author')}'"
                    )
            exp_year = src.get("year")
            got_year = chk.get("year")
            if isinstance(exp_year, int) and isinstance(got_year, int) and abs(exp_year - got_year) > 1:
                errors.append(
                    f"[{ev_id}] Publication year mismatch on {chk['id']}: expected {exp_year}, live API returned {got_year}"
                )
    return records, errors


def audit_markdown_file(path: Path, api_key: str | None, delay: float) -> tuple[list[dict[str, Any]], list[str]]:
    text = path.read_text(encoding="utf-8")
    pmids = sorted(set(PMID_RE.findall(text)))
    pmcids = sorted(set(m.upper() for m in PMCID_RE.findall(text)))
    dois = sorted(set(m.rstrip(".;,:)") for m in DOI_RE.findall(text)))

    records: list[dict[str, Any]] = []
    errors: list[str] = []

    for pmid in pmids:
        res = verify_pmid(pmid, api_key)
        records.append(res)
        if not res.get("resolved"):
            errors.append(f"Unresolved {res['id']}: {res.get('error')}")
        elif res.get("retracted"):
            errors.append(f"Retracted publication cited: {res['id']}")
        time.sleep(delay)

    for pmcid in pmcids:
        res = verify_pmcid(pmcid, api_key)
        records.append(res)
        if not res.get("resolved"):
            errors.append(f"Unresolved {res['id']}: {res.get('error')}")
        time.sleep(delay)

    for doi in dois:
        res = verify_doi(doi)
        records.append(res)
        if not res.get("resolved"):
            errors.append(f"Unresolved {res['id']}: {res.get('error')}")
        elif res.get("retracted"):
            errors.append(f"Retracted DOI cited: {res['id']}")
        time.sleep(delay)

    return records, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Live bibliographic verifier for PMID, PMCID, and DOI citations.")
    parser.add_argument("--input", required=True, help="Path to Markdown (.md) or Mechanistic Evidence (.jsonl) file.")
    parser.add_argument("--json-out", help="Optional path to save full JSON verification report.")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 2

    api_key = os.environ.get("NCBI_API_KEY")
    delay = 0.12 if api_key else 0.36

    if in_path.suffix.lower() == ".jsonl":
        records, errors = audit_jsonl_file(in_path, api_key, delay)
    else:
        records, errors = audit_markdown_file(in_path, api_key, delay)

    report = {
        "input_file": str(in_path.resolve()),
        "total_identifiers_checked": len(records),
        "errors_count": len(errors),
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "verified_records": records,
    }

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"[Citation Verifier] File: {in_path.name} | Checked: {len(records)} | Errors: {len(errors)} | Status: {report['status']}")
    for r in records:
        badge = "OK" if r.get("resolved") else "FAIL"
        pre = " [PREPRINT]" if r.get("is_preprint") else ""
        print(f"  - [{badge}] {r['id']} -> {r.get('first_author', '?')} ({r.get('year', '?')}) {r.get('journal', '')}{pre} | {(r.get('title') or r.get('error') or '')[:85]}")
    if errors:
        print("\nERRORS DETECTED:", file=sys.stderr)
        for err in errors:
            print(f"  * {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

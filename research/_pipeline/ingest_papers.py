#!/usr/bin/env python3
"""
ingest_papers.py v0.4 — convert Zotero Better CSL JSON to raw/papers/{citekey}.md

Usage:
    python ingest_papers.py <input.json> [options]

Features:
- Parses Better CSL JSON, handling both literal (consortium) and
  family/given author formats.
- Abstract fallback chain: Zotero metadata -> bioRxiv/medRxiv (for
  10.1101/* DOIs) -> arXiv (for items with an arXiv identifier in
  DOI / URL / number) -> PubMed (via ESearch/EFetch).
- Records bioRxiv/medRxiv `published_as` DOI when a preprint has
  been subsequently published.
- Reads zotero-uri, zotero-tags, and zotero-collections fields
  injected by the Better BibTeX postscript (see docs/ZOTERO_SETUP.md).
- Strips auto-tagger tags via FILTERED_TAGS so plugin-generated tags
  don't pollute frontmatter (case-sensitive match).
- Preserves human-owned zones on re-ingest:
    * `## Human annotations` section (exact bytes)
    * Frontmatter fields prefixed with `human_`
    * Manual abstracts (when `abstract_source: manual`)

Aligned with CLAUDE.md v4 principles 5, 10 (human-writable zones).
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Optional, Tuple
from xml.etree import ElementTree as ET

import requests
import yaml


# --- Configuration ---

DEFAULT_OUTPUT_DIR = Path.home() / "llm-wiki" / "research" / "raw" / "papers"
PUBMED_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
BIORXIV_API_BASE = "https://api.biorxiv.org/details"
ARXIV_API_URL = "http://export.arxiv.org/api/query"
REQUEST_TIMEOUT = 15
RATE_LIMIT_DELAY = 0.34  # ~3 req/sec (NCBI unauthenticated limit)
# Tags that are auto-added by plugins/tools and carry no semantic value.
# These are stripped before writing to frontmatter. Add to this list as
# new auto-tagging tools are adopted.
FILTERED_TAGS = {
    "notion",        # Notero plugin auto-tag
}

HUMAN_SECTION_HEADER = "## Human annotations"
ABSTRACT_SECTION_HEADER = "## Abstract"


# --- Author handling ---

def format_author(author_obj: dict) -> str:
    """Handle both 'literal' (consortium) and 'family/given' formats."""
    if "literal" in author_obj:
        return author_obj["literal"]
    family = author_obj.get("family", "").strip()
    given = author_obj.get("given", "").strip()
    if family and given:
        return f"{family}, {given}"
    return family or given or "Unknown"


def extract_first_author(authors: list) -> str:
    """Return the first non-consortium author's family name."""
    for author in authors:
        if "family" in author:
            return author["family"]
    if authors and "literal" in authors[0]:
        return authors[0]["literal"]
    return "Unknown"


# --- Tag and collection handling ---

def extract_tags(item: dict) -> list:
    """Return Zotero tags with filtered-out entries removed.
    
    Preserves order and case of original tags. Filtering is case-sensitive
    to avoid accidentally stripping legitimate tags that happen to case-
    overlap with auto-tag names.
    """
    raw = item.get("zotero-tags", []) or []
    return [t for t in raw if t not in FILTERED_TAGS]


def extract_collections(item: dict) -> list:
    """Return Zotero collections the item belongs to."""
    return item.get("zotero-collections", []) or []


# --- Date handling ---

def extract_year(item: dict) -> Optional[int]:
    """CSL-JSON stores dates as {'date-parts': [[YYYY, MM, DD]]}."""
    issued = item.get("issued", {})
    parts = issued.get("date-parts", [[]])
    if parts and parts[0]:
        try:
            return int(parts[0][0])
        except (ValueError, TypeError):
            return None
    return None


# --- PubMed API (fixed in v0.2) ---

def doi_to_pmid_pubmed(doi: str, email: str) -> Optional[str]:
    """Query NCBI ESearch against the 'pubmed' db: DOI -> PMID.
    
    This replaces the v0.1 implementation that used PMC ID Converter,
    which only covered the PMC subset of PubMed.
    """
    if not doi:
        return None
    params = {
        "db": "pubmed",
        "term": f"{doi}[doi]",
        "retmode": "json",
        "tool": "llm-wiki",
        "email": email,
    }
    try:
        r = requests.get(PUBMED_ESEARCH_URL, params=params, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        data = r.json()
        idlist = data.get("esearchresult", {}).get("idlist", [])
        if idlist:
            return idlist[0]
    except (requests.RequestException, ValueError) as e:
        print(f"    [PubMed] DOI->PMID failed for {doi}: {e}", file=sys.stderr)
    return None


def pmid_to_abstract(pmid: str, email: str) -> Optional[str]:
    """Query NCBI efetch: PMID -> abstract text."""
    params = {
        "db": "pubmed",
        "id": pmid,
        "retmode": "xml",
        "rettype": "abstract",
        "tool": "llm-wiki",
        "email": email,
    }
    try:
        r = requests.get(PUBMED_EFETCH_URL, params=params, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        abstract_parts = []
        for elem in root.iter("AbstractText"):
            label = elem.get("Label")
            text = "".join(elem.itertext()).strip()
            if not text:
                continue
            if label:
                abstract_parts.append(f"**{label}:** {text}")
            else:
                abstract_parts.append(text)
        if abstract_parts:
            return "\n\n".join(abstract_parts)
    except (requests.RequestException, ET.ParseError) as e:
        print(f"    [PubMed] PMID->abstract failed for {pmid}: {e}", file=sys.stderr)
    return None


def fetch_pubmed(doi: str, email: str) -> Tuple[Optional[str], Optional[str]]:
    """Return (pmid, abstract). Either or both may be None."""
    pmid = doi_to_pmid_pubmed(doi, email)
    time.sleep(RATE_LIMIT_DELAY)
    if not pmid:
        return None, None
    abstract = pmid_to_abstract(pmid, email)
    time.sleep(RATE_LIMIT_DELAY)
    return pmid, abstract


# --- bioRxiv / medRxiv API ---

def is_biorxiv_doi(doi: str) -> bool:
    """bioRxiv and medRxiv both use the 10.1101/ DOI prefix."""
    return doi.startswith("10.1101/") if doi else False


def fetch_biorxiv(doi: str) -> Tuple[Optional[str], Optional[str], str]:
    """Query bioRxiv/medRxiv API for preprint details.
    
    Returns (abstract, published_doi, server_name).
    Tries biorxiv first, then medrxiv. Returns (None, None, '') if neither works.
    """
    for server in ("biorxiv", "medrxiv"):
        url = f"{BIORXIV_API_BASE}/{server}/{doi}/na/json"
        try:
            r = requests.get(url, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            data = r.json()
            collection = data.get("collection", [])
            if not collection:
                continue
            # API returns the most recent version first when sorted;
            # data may be list of versions. Take the latest.
            entry = collection[-1]
            abstract = (entry.get("abstract") or "").strip()
            published_doi = (entry.get("published") or "").strip()
            if published_doi.lower() in ("na", "n/a", ""):
                published_doi = None
            if abstract:
                return abstract, published_doi, server
        except (requests.RequestException, ValueError) as e:
            print(f"    [{server}] query failed for {doi}: {e}", file=sys.stderr)
            continue
    return None, None, ""


# --- arXiv API ---

def extract_arxiv_id(item: dict) -> Optional[str]:
    """Extract arXiv ID from Zotero-stored locations.
    
    Zotero may store arXiv IDs in any of:
    1. DOI field as '10.48550/arXiv.YYMM.NNNNN'
    2. URL field as 'http://arxiv.org/abs/YYMM.NNNNN[v1]'
    3. 'number' field as 'arXiv:YYMM.NNNNN'
    """
    doi = item.get("DOI", "") or ""
    m = re.match(r"10\.48550/arXiv\.(.+)", doi)
    if m:
        return m.group(1)
    
    url = item.get("URL", "") or ""
    m = re.search(r"arxiv\.org/abs/([0-9]+\.[0-9]+(?:v[0-9]+)?)", url)
    if m:
        return m.group(1)
    
    number = item.get("number", "") or ""
    m = re.match(r"arXiv:(.+)", number)
    if m:
        return m.group(1).strip()
    
    return None


def fetch_arxiv(arxiv_id: str) -> Optional[str]:
    """Query arXiv API for abstract."""
    params = {"id_list": arxiv_id, "max_results": 1}
    try:
        r = requests.get(ARXIV_API_URL, params=params, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        summary = root.find(".//atom:entry/atom:summary", ns)
        if summary is not None:
            return "".join(summary.itertext()).strip()
    except (requests.RequestException, ET.ParseError) as e:
        print(f"    [arXiv] query failed for {arxiv_id}: {e}", file=sys.stderr)
    return None


# --- Existing file parsing (for preserve-on-reingest) ---

def split_existing_file(path: Path) -> dict:
    """Parse an existing raw/papers/{citekey}.md into its zones.
    
    Returns a dict with keys:
        frontmatter: dict (parsed YAML) or empty dict
        abstract: str (content between ## Abstract and next ## header)
        human_annotations: str (full content from ## Human annotations
                                including the header line, verbatim bytes)
    
    If the file doesn't exist or is malformed, returns empty structure.
    """
    result = {"frontmatter": {}, "abstract": "", "human_annotations": ""}
    if not path.exists():
        return result
    
    text = path.read_text(encoding="utf-8")
    
    # Parse frontmatter
    fm_match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if fm_match:
        try:
            result["frontmatter"] = yaml.safe_load(fm_match.group(1)) or {}
        except yaml.YAMLError as e:
            print(f"    [preserve] frontmatter parse failed for {path.name}: {e}",
                  file=sys.stderr)
        body = text[fm_match.end():]
    else:
        body = text
    
    # Split body by section headers. Preserve the EXACT bytes of the
    # human annotations section (including its header line and any
    # trailing content).
    human_match = re.search(
        rf"^{re.escape(HUMAN_SECTION_HEADER)}.*\Z",
        body,
        re.MULTILINE | re.DOTALL,
    )
    if human_match:
        result["human_annotations"] = human_match.group(0).rstrip() + "\n"
        body_before_human = body[:human_match.start()]
    else:
        body_before_human = body
    
    # Extract abstract section (between ## Abstract and end of body_before_human)
    abs_match = re.search(
        rf"^{re.escape(ABSTRACT_SECTION_HEADER)}\n(.*?)(?=\n##|\Z)",
        body_before_human,
        re.DOTALL | re.MULTILINE,
    )
    if abs_match:
        result["abstract"] = abs_match.group(1).strip()
    
    return result


def extract_human_fields(existing_frontmatter: dict) -> dict:
    """Return frontmatter fields prefixed with 'human_' to preserve."""
    return {k: v for k, v in existing_frontmatter.items() if k.startswith("human_")}


# --- Frontmatter + markdown generation ---

def sanitize_citekey(citekey: str) -> str:
    return re.sub(r"[^a-zA-Z0-9\-_]", "_", citekey)


def build_frontmatter(
    item: dict,
    pmid: Optional[str],
    abstract_source: str,
    published_as: Optional[str],
    human_fields: dict,
) -> dict:
    authors_raw = item.get("author", [])
    authors = [format_author(a) for a in authors_raw]
    year = extract_year(item)
    
    fm = {
        "citekey": item.get("citation-key"),
        "type": item.get("type"),
        "title": item.get("title", "").strip(),
        "authors": authors,
        "first_author": extract_first_author(authors_raw),
        "year": year,
        "journal": item.get("container-title"),
        "journal_abbrev": item.get("container-title-short") or item.get("journalAbbreviation"),
        "volume": item.get("volume"),
        "issue": item.get("issue"),
        "pages": item.get("page"),
        "doi": item.get("DOI"),
        "issn": item.get("ISSN"),
        "language": item.get("language"),
        "url": item.get("URL"),
        "zotero_uri": item.get("zotero-uri"),
        "pubmed_id": pmid,
        "published_as": published_as,
        "ingested_at": None,
        "abstract_source": abstract_source,
        "zotero_tags": extract_tags(item),
        "zotero_collections": extract_collections(item),
    }
    # Drop empty values
    fm = {k: v for k, v in fm.items() if v not in (None, "", [])}
    # Append human fields last (they appear at end of frontmatter)
    fm.update(human_fields)
    return fm


def render_markdown(frontmatter: dict, abstract: str, human_annotations: str) -> str:
    yaml_text = yaml.safe_dump(
        frontmatter,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=100,
    )
    body_abstract = abstract.strip() if abstract else "_(abstract not available)_"
    
    human_section = human_annotations.strip() or (
        f"{HUMAN_SECTION_HEADER}\n\n"
        f"<!-- Zotero annotations or personal notes, if any -->\n"
    )
    
    return (
        f"---\n{yaml_text}---\n\n"
        f"{ABSTRACT_SECTION_HEADER}\n\n"
        f"{body_abstract}\n\n"
        f"{human_section.rstrip()}\n"
    )


# --- Main per-item pipeline ---

def process_item(
    item: dict,
    output_dir: Path,
    pubmed_email: Optional[str],
    overwrite: bool,
) -> str:
    citekey = item.get("citation-key")
    if not citekey:
        return "SKIP (no citekey)"
    
    out_path = output_dir / f"{sanitize_citekey(citekey)}.md"
    existing = split_existing_file(out_path)
    existing_fm = existing["frontmatter"]
    human_fields = extract_human_fields(existing_fm)
    human_annotations = existing["human_annotations"]
    
    if out_path.exists() and not overwrite:
        return f"SKIP (exists: {out_path.name})"
    
    # --- Abstract resolution chain ---
    
    # 0. If the existing file had a manual abstract, preserve it.
    if existing_fm.get("abstract_source") == "manual" and existing["abstract"]:
        abstract = existing["abstract"]
        abstract_source = "manual"
        pmid = existing_fm.get("pubmed_id")
        published_as = existing_fm.get("published_as")
    else:
        abstract = item.get("abstract") or item.get("abstractNote")
        abstract_source = "zotero" if abstract else None
        pmid = None
        published_as = None
        doi = item.get("DOI", "")
        
        # 1. If we have no abstract, try bioRxiv for 10.1101/ DOIs.
        if not abstract and is_biorxiv_doi(doi):
            print(f"    [biorxiv] fetching for {citekey}...")
            bx_abstract, bx_published_doi, bx_server = fetch_biorxiv(doi)
            if bx_abstract:
                abstract = bx_abstract
                abstract_source = bx_server
                published_as = bx_published_doi
        
        # 2. Try arXiv if the item looks like an arXiv preprint.
        if not abstract:
            arxiv_id = extract_arxiv_id(item)
            if arxiv_id:
                print(f"    [arXiv] fetching for {citekey} (id={arxiv_id})...")
                ax_abstract = fetch_arxiv(arxiv_id)
                time.sleep(RATE_LIMIT_DELAY)
                if ax_abstract:
                    abstract = ax_abstract
                    abstract_source = "arxiv"
        
        # 3. Otherwise try PubMed (works for published papers).
        if not abstract and pubmed_email and doi:
            print(f"    [PubMed] fetching for {citekey}...")
            pmid, pm_abstract = fetch_pubmed(doi, pubmed_email)
            if pm_abstract:
                abstract = pm_abstract
                abstract_source = "pubmed"
            elif pmid:
                abstract_source = "pubmed-no-abstract"
        
        if not abstract_source:
            abstract_source = "missing"
    
    frontmatter = build_frontmatter(item, pmid, abstract_source, published_as, human_fields)
    content = render_markdown(frontmatter, abstract or "", human_annotations)
    out_path.write_text(content, encoding="utf-8")
    return f"WROTE ({abstract_source}): {out_path.name}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_json", type=Path, help="Better CSL JSON export")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true",
                        help="Regenerate existing files (preserves human zones)")
    parser.add_argument("--pubmed-email", type=str, default=None,
                        help="Email for NCBI API (enables PubMed fallback)")
    args = parser.parse_args()
    
    if not args.input_json.exists():
        print(f"Input file not found: {args.input_json}", file=sys.stderr)
        sys.exit(1)
    
    args.output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(args.input_json, encoding="utf-8") as f:
        items = json.load(f)
    
    print(f"Processing {len(items)} items -> {args.output_dir}")
    if args.pubmed_email:
        print(f"PubMed fallback enabled (email: {args.pubmed_email})")
    if args.overwrite:
        print("--overwrite: regenerating existing files (human zones preserved)")
    
    for item in items:
        status = process_item(item, args.output_dir, args.pubmed_email, args.overwrite)
        print(f"  {item.get('citation-key', 'UNKNOWN'):65s} {status}")


if __name__ == "__main__":
    main()
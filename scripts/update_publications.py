import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from html import escape

ORCID = "0000-0001-7913-1879"
OUTPUT = Path("_data/publications.json")

HEADERS = {
    "Accept": "application/json",
    "User-Agent": "MaggieSwiftAcademicWebsite/1.0"
}


def fetch_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=8) as response:
        return json.load(response)


def text_value(field):
    return (field or {}).get("value", "")


def get_doi(work):
    for identifier in work.get("external-ids", {}).get("external-id", []):
        if identifier.get("external-id-type", "").lower() == "doi":
            doi = identifier.get("external-id-value", "")
            return re.sub(
                r"^(https?://(dx\.)?doi\.org/|doi:)",
                "", doi, flags=re.I
            ).strip()
    return ""


def get_year(work):
    date = work.get("publication-date") or {}
    return int(text_value(date.get("year")) or 0)


def crossref_metadata(doi):
    if not doi:
        return {}
    try:
        url = "https://api.crossref.org/works/" + urllib.parse.quote(
            doi, safe=""
        )
        return fetch_json(url)["message"]
    except Exception as exc:
        print(f"Crossref unavailable for {doi}: {exc}")
        return {}

def datacite_metadata(doi):
    """Retrieve DataCite metadata without stopping the publication update."""
    if not doi:
        return {}

    try:
        url = (
            "https://api.datacite.org/dois/"
            + urllib.parse.quote(doi, safe="")
        )
        return fetch_json(url)["data"]["attributes"]

    except Exception as exc:
        print(f"DataCite unavailable for {doi}: {exc}")
        return {}

def author_list(metadata):
    authors = []
    for author in metadata.get("author", []):
        name = " ".join(filter(None, [
            author.get("given", ""),
            author.get("family", "")
        ]))
        if name:
            authors.append(name)
    return ", ".join(authors)

def format_authors(authors):
    """
    Format authors for the publications page.

    6 or fewer: display everyone.
    More than 6: first, second, ... M. Swift, ... last.

    Always bold and underline Maggie Swift.
    """
    names = [a.strip() for a in authors.split(",") if a.strip()]

    def is_maggie(name):
        normalized = re.sub(
            r"[^a-z ]", " ",
            name.lower()
        )
        words = normalized.split()

        return (
            "swift" in words
            and any(
                x in words
                for x in ["margaret", "maggie", "m"]
            )
        )
    def display(name, abbreviated=False):
        if is_maggie(name):
            label = "M. Swift" if abbreviated else name
            return f"<strong><u>{escape(label)}</u></strong>"
        return escape(name)

    if len(names) <= 6:
        return ", ".join(display(n) for n in names)

    first_two = names[:2]
    last = names[-1]
    middle = names[2:-1]

    result = [display(n) for n in first_two]

    # Include Maggie in her actual position when possible
    maggie_in_middle = any(is_maggie(n) for n in middle)

    if maggie_in_middle:
        result.extend(["…", display("M. Swift", abbreviated=True), "…"])
    else:
        result.append("…")

    result.append(display(last))
    return ", ".join(result)

def datacite_authors(metadata):
    """Extract creator names from DataCite metadata."""
    authors = []

    for creator in metadata.get("creators", []):
        name = creator.get("name", "")

        if not name:
            given = creator.get("givenName", "")
            family = creator.get("familyName", "")
            name = " ".join(filter(None, [given, family]))

        if name:
            authors.append(name.strip())

    return ", ".join(authors)

def datacite_journal(metadata):
    """Extract journal or publication name from DataCite metadata."""

    container = metadata.get("container") or {}

    if container.get("title"):
        return container["title"]

    # Fallback for records without container metadata
    return metadata.get("publisher", "")


# ####################################################################################
def main():
    url = f"https://pub.orcid.org/v3.0/{ORCID}/works"
    data = fetch_json(url)
    publications = []
    seen = set()

    for group in data.get("group", []):
        summaries = group.get("work-summary", [])
        if not summaries:
            continue

        work = next(
            (w for w in summaries if get_doi(w)),
            summaries[0]
        )

        doi = get_doi(work)
        title = text_value(work.get("title", {}).get("title"))
        if not title:
            continue

        key = doi.lower() if doi else title.lower().strip()
        if key in seen:
            continue
        seen.add(key)

        metadata = crossref_metadata(doi)
        datacite = {}

        if doi and not metadata:
            datacite = datacite_metadata(doi)
        
        year = get_year(work)

        if not year:
            parts = metadata.get("published", {}).get("date-parts", [])
            if parts and parts[0]:
                year = int(parts[0][0])

        journal = metadata.get("container-title", [])

        journal_name = (
            (journal[0] if journal else "")
            or datacite_journal(datacite)
            or text_value(work.get("journal-title"))
        )

        # Manually correct journal names for incomplete DOI metadata
        journal_overrides = {
            "10.60692/kh49d-whv50": "Nature Communications",
        }

        for prefix, journal_override in journal_overrides.items():
            if doi.lower().strip().startswith(prefix.lower()):
                journal_name = journal_override
                break

        # Manual publication annotations
        status_by_title = {
            "Mapping small-scale ephemeral surface water to inform transfrontier conservation planning in southern Africa": "Accepted",
            "Asymmetric dispersal alters extinction dynamics in a two-patch metapopulation under an Allee effect": "Submitted",
        }

        # Add the exact titles of your starred ORCID works here
        featured_titles = {
            # "Example publication title",
        }

        status = status_by_title.get(title, "")
        featured = title in featured_titles

        publications.append({
            "title": title,
            "authors": (
                author_list(metadata)
                or datacite_authors(datacite)),
            "year": year,
            "journal": journal_name,            
            "doi": doi,
            "status": status,
            "featured": featured,
            "authors_display": format_authors(
                author_list(metadata)
                or datacite_authors(datacite)
            ),            
            "url": f"https://doi.org/{doi}" if doi else (
                work.get("url", {}).get("value", "")
                if work.get("url") else ""
            )
        })

    publications.sort(
        key=lambda p: (p["year"], p["title"].lower()),
        reverse=True
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(publications, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    print(f"Generated {len(publications)} publications")

########################################################################################
if __name__ == "__main__":
    main()
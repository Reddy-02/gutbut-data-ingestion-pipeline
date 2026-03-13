from Bio import Entrez
from utils.chunking import chunk_text
from utils.tagging import extract_topics

Entrez.email = "your_email@example.com"
def scrape_pubmed(pmid):
    handle = Entrez.efetch(
        db="pubmed",
        id=pmid,
        retmode="xml"
    )
    records = Entrez.read(handle)
    record = records["PubmedArticle"][0]
    citation = record["MedlineCitation"]
    article = citation["Article"]
    title = str(article.get("ArticleTitle", "")).strip()
    abstract = ""
    if "Abstract" in article:
        abstract_parts = [str(x) for x in article["Abstract"].get("AbstractText", [])]
        abstract = " ".join(abstract_parts)
    authors = article.get("AuthorList", [])
    author_names = []
    for author in authors:
        first = str(author.get("ForeName", "")).strip()
        last = str(author.get("LastName", "")).strip()
        full = f"{first} {last}".strip()
        if full:
            author_names.append(full)
        elif author.get("CollectiveName"):
            author_names.append(str(author.get("CollectiveName", "")).strip())
    author = ", ".join(author_names)
    journal = str(article.get("Journal", {}).get("Title", "")).strip()
    pub_date = ""
    journal_date = article.get("Journal", {}).get("JournalIssue", {}).get("PubDate", {})
    if "Year" in journal_date:
        pub_date = str(journal_date["Year"])
    elif article.get("ArticleDate"):
        first_date = article["ArticleDate"][0]
        year = str(first_date.get("Year", ""))
        month = str(first_date.get("Month", "01")).zfill(2)
        day = str(first_date.get("Day", "01")).zfill(2)
        pub_date = f"{year}-{month}-{day}" if year else ""

    language = "en"
    lang_list = article.get("Language", [])
    if lang_list:
        language = str(lang_list[0]).lower()

    affiliations = []
    for author_entry in authors:
        for aff in author_entry.get("AffiliationInfo", []):
            val = str(aff.get("Affiliation", "")).strip()
            if val:
                affiliations.append(val)
    affiliation_blob = " ".join(affiliations).lower()
    region = ""
    for country in ("usa", "united states", "india", "uk", "china", "canada", "australia"):
        if country in affiliation_blob:
            region = country.upper() if len(country) <= 3 else country.title()
            break

    text = f"{title} {journal}. {abstract}".strip()
    topics = extract_topics(text)
    chunks = chunk_text(text)
    citation_count = len(record.get("PubmedData", {}).get("ReferenceList", []))

    return {
        "source_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        "source_type": "pubmed",
        "author": author,
        "published_date": pub_date,
        "language": language,
        "region": region,
        "topic_tags": topics,
        "content_chunks": chunks,
        "_signals": {
            "page_title": title,
            "description": abstract,
            "journal": journal,
            "citation_count": citation_count,
        },
    }
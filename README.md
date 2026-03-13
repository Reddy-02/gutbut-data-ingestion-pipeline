# Multi-Source Data Scraping & Trust Scoring Pipeline

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Status](https://img.shields.io/badge/Project-Completed-green)
![License](https://img.shields.io/badge/License-Educational-lightgrey)
![Data Pipeline](https://img.shields.io/badge/Data-Pipeline-orange)

A modular **data ingestion pipeline** that collects information from multiple online sources and evaluates the reliability of each source using a **trust scoring system**.

This project was built as part of the **GutBut Data Store Assignment** to demonstrate structured data collection and credibility evaluation for AI-driven systems.

---

# Project Overview

The system automatically collects data from:

- Blog articles
- YouTube videos
- PubMed research papers

After collecting the content, the pipeline:

1. Extracts metadata  
2. Generates topic tags  
3. Splits content into chunks  
4. Calculates a trust score  
5. Stores the dataset in structured JSON files

The goal is to simulate how **AI systems gather knowledge from multiple sources and assess information reliability**.

---

# System Architecture

```
        ┌───────────────────┐
        │   Blog Articles   │
        └─────────┬─────────┘
                  │
        ┌─────────▼─────────┐
        │   Blog Scraper    │
        └─────────┬─────────┘

        ┌───────────────────┐
        │   YouTube Videos  │
        └─────────┬─────────┘
                  │
        ┌─────────▼─────────┐
        │  YouTube Scraper  │
        └─────────┬─────────┘

        ┌───────────────────┐
        │   PubMed Articles │
        └─────────┬─────────┘
                  │
        ┌─────────▼─────────┐
        │   PubMed Scraper  │
        └─────────┬─────────┘
                  │
                  ▼
        ┌───────────────────┐
        │   Data Pipeline   │
        │  (main.py)        │
        └─────────┬─────────┘
                  │
      ┌───────────▼────────────┐
      │ Topic Tagging + Chunking│
      └───────────┬────────────┘
                  │
        ┌─────────▼─────────┐
        │  Trust Score      │
        │   Calculation     │
        └─────────┬─────────┘
                  │
                  ▼
        ┌───────────────────┐
        │   JSON Dataset    │
        │  (data/*.json)    │
        └───────────────────┘
```

---

# Features

- Multi-source data scraping
- Metadata extraction
- Automatic topic tagging
- Content chunking
- Trust score evaluation
- Structured JSON dataset generation
- Modular pipeline architecture

---

# Data Sources

## Blogs
Extracted information:

- Article content
- Author metadata
- Title and description
- Topic tags

Libraries used:

- `requests`
- `BeautifulSoup`

---

## YouTube

Extracted information:

- Channel name
- Video metadata
- Description
- Transcript (if available)

Libraries used:

- `pytube`
- `youtube_transcript_api`

---

## PubMed

Extracted information:

- Article title
- Abstract
- Authors
- Journal
- Publication details

Library used:

- `Biopython Entrez API`

---

# Trust Score Algorithm

Each source receives a **trust score between 0 and 1**.

Formula:

```
Trust Score =
0.25 * author_credibility +
0.20 * citation_count +
0.20 * domain_authority +
0.20 * recency +
0.15 * medical_disclaimer_presence
```

Higher scores indicate **more reliable sources**.

---

# Project Structure

```
gutbut-data-ingestion-pipeline
│
├── scraper
│   ├── blog_scraper.py
│   ├── youtube_scraper.py
│   └── pubmed_scraper.py
│
├── utils
│   ├── tagging.py
│   └── chunking.py
│
├── scoring
│   └── trust_score.py
│
├── data
│   ├── blogs.json
│   ├── youtube.json
│   ├── pubmed.json
│   └── combined_dataset.json
│
├── docs
│   └── assignment_report.pdf
│
├── main.py
├── requirements.txt
└── README.md
```

---

# Installation

Clone the repository

```
git clone https://github.com/Reddy-02/gutbut-data-ingestion-pipeline.git
```

Move into the project folder

```
cd gutbut-data-ingestion-pipeline
```

Install dependencies

```
pip install -r requirements.txt
```

---

# Running the Pipeline

Run the main script:

```
python main.py
```

The pipeline will automatically:

- scrape all sources
- process the content
- generate the dataset

Output will be saved in:

```
data/
```

---

# Example Dataset Schema

```
{
  "source_url": "",
  "source_type": "",
  "author": "",
  "published_date": "",
  "language": "",
  "region": "",
  "topic_tags": [],
  "trust_score": "",
  "content_chunks": []
}
```

---

# Edge Case Handling

The pipeline handles real-world data issues such as:

- Missing metadata
- Multiple authors
- Missing YouTube transcripts
- Long articles
- Non-English content

Fallback mechanisms ensure the pipeline continues running even if a source fails.

---

# Technologies Used

- Python
- BeautifulSoup
- Requests
- Pytube
- YouTube Transcript API
- Biopython
- JSON

---

# Author

**D. Sai Srinivas Reddy**  
B.Tech CSE  
Vignan's LARA Institute of Technology & Science

---

# License

This project is intended for **educational and research purposes**.

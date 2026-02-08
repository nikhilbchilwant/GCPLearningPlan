# Pointer Newsletter GCP Extracts

This repository contains a curated list of articles from the [Pointer.io](https://www.pointer.io/) newsletter archives, specifically filtered for a Google Cloud Platform (GCP) Professional Cloud Developer learning journey.

## Files

*   `pointer_gcp_articles.md`: The main curated reading list.
*   `raw_data/`: Contains the raw scraped data.
    *   `issues.json`: Index of all newsletter issues.
    *   `processed_articles.json`: Complete archive of extracted articles with metadata and relevance tagging.

## Usage

Use `pointer_gcp_articles.md` to supplement your study path. Articles are categorized by topics such as:
*   Containers & Orchestration (Cloud Run, GKE)
*   Event-Driven Architecture (Pub/Sub)
*   Databases & Storage (Cloud SQL, Redis)
*   Observability (OpenTelemetry, Monitoring)
*   Security (IAM, Secret Manager)
*   CI/CD & DevOps
*   Distributed Systems
*   API Design
*   Cloud Architecture
*   Performance

## Updating the List

1.  Run `python3 scrape_issues.py` to update the issue index.
2.  Run `python3 process_issues.py` to fetch new issues and extract articles.
3.  Run `python3 generate_report.py` to regenerate the Markdown file.


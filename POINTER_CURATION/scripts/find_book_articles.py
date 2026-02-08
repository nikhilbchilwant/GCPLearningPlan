#!/usr/bin/env python3
"""
Find book-related articles in the Pointer newsletter archive.
Uses multiple patterns to catch various ways of recommending reading material.
"""

import json
import re
from pathlib import Path

# Load the processed articles
data_path = Path("jules_session_9281912658805661847_pointer-gcp-extracts-9281912658805661847/pointer-gcp-extracts/raw_data/processed_articles.json")

with open(data_path, encoding='utf-8') as f:
    data = json.load(f)

# Patterns to match book recommendations
PATTERNS = [
    r'\bbook[s]?\b',           # "book", "books"
    r'\bread[s]?\b',           # "read", "reads" (as in "must reads")
    r'\breading\s+list\b',     # "reading list"
    r'\bmust.?read\b',         # "must read", "must-read"
    r'\brecommend[s]?\b',      # "recommend", "recommends"
    r'\blibrar[y|ies]\b',      # "library", "libraries"
    r'\bpublication[s]?\b',    # "publication", "publications"
    r'Books',                  # Tag "Books" (case-sensitive)
]

# Compile all patterns
compiled_patterns = [re.compile(p, re.IGNORECASE) for p in PATTERNS[:-1]]
compiled_patterns.append(re.compile(PATTERNS[-1]))  # Case-sensitive for "Books" tag

def matches_any_pattern(text):
    """Check if text matches any of the book-related patterns."""
    if not text:
        return False
    for pattern in compiled_patterns:
        if pattern.search(text):
            return True
    return False

# Find matching articles
book_articles = []

for issue_num, issue_data in data.items():
    if not isinstance(issue_data, dict):
        continue
    
    for article in issue_data.get('articles', []):
        title = article.get('title', '')
        summary = article.get('summary', '')
        tags = article.get('tags', [])
        url = article.get('url', '')
        
        # Skip generic entries like "Most Popular", "Notable Links", "Null Pointer"
        if title in ['Most Popular From Last Issue', 'Notable Links', 'Null Pointer', 'Notable Event']:
            continue
        
        # Check title, summary, and tags
        tags_str = ' '.join(str(t) for t in tags)
        
        if (matches_any_pattern(title) or 
            matches_any_pattern(summary) or 
            matches_any_pattern(tags_str)):
            
            book_articles.append({
                'issue': issue_num,
                'date': issue_data.get('date', 'Unknown'),
                'title': title,
                'url': url,
                'tags': tags,
                'summary_snippet': summary[:300] + '...' if len(summary) > 300 else summary
            })

# Sort by issue number (most recent first)
book_articles.sort(key=lambda x: int(x['issue']), reverse=True)

# Write results to file (avoiding console encoding issues)
output_path = Path("book_articles_found.md")

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(f"# Book-Related Articles from Pointer Newsletter\n\n")
    f.write(f"**Found {len(book_articles)} articles**\n\n---\n\n")
    
    for i, article in enumerate(book_articles, 1):
        f.write(f"## {i}. Issue #{article['issue']} ({article['date']})\n\n")
        f.write(f"**Title:** {article['title']}\n\n")
        f.write(f"**URL:** {article['url']}\n\n")
        f.write(f"**Tags:** {', '.join(str(t) for t in article['tags'])}\n\n")
        f.write(f"---\n\n")

print(f"Found {len(book_articles)} book-related articles")
print(f"Results written to: {output_path.absolute()}")

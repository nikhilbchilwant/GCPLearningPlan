#!/usr/bin/env python3
"""
Extract articles recommending technical/engineering books with correct issue URLs.
"""

import json
import re
from pathlib import Path

# Load the processed articles
data_path = Path("jules_session_9281912658805661847_pointer-gcp-extracts-9281912658805661847/pointer-gcp-extracts/raw_data/processed_articles.json")

with open(data_path, encoding='utf-8') as f:
    data = json.load(f)

# Technical book patterns - explicit mentions
TECH_BOOK_PATTERNS = [
    r'(software|architecture|engineering|platform|technical|system|design)\s*book[s]?',
    r'book[s]?\s*(on|about|for)\s*(software|architecture|engineering|platform|technical|system|programming|coding|leadership)',
    r'(must.?read|should\s+read|reading\s+list|recommend).*book',
    r'book[s]?\s*(recommend|list|that|to|every)',
    r'(5|five|10|ten|7|seven|top)\s+book[s]?',
    r'favorite.*book[s]?',
    r'book[s]?\s+shaped',
    r'book[s]?\s+collection',
]

compiled_patterns = [re.compile(p, re.IGNORECASE) for p in TECH_BOOK_PATTERNS]

def extract_book_context(text, max_len=400):
    """Extract context around book mentions."""
    if not text:
        return None
    for pattern in compiled_patterns:
        match = pattern.search(text)
        if match:
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 200)
            return text[start:end].strip()
    return None

# Find technical book recommendations
tech_book_articles = []

for issue_num, issue_data in data.items():
    if not isinstance(issue_data, dict):
        continue
    
    issue_url = issue_data.get('issue_url', '')
    issue_date = issue_data.get('date', 'Unknown')
    
    for article in issue_data.get('articles', []):
        title = article.get('title', '')
        summary = article.get('summary', '')
        
        # Skip generic entries
        if title in ['Most Popular From Last Issue', 'Notable Links', 'Null Pointer', 'Notable Event', 'Notable Reading']:
            continue
        
        # Check for technical book mentions
        context = extract_book_context(summary)
        if context:
            tech_book_articles.append({
                'issue': issue_num,
                'date': issue_date,
                'issue_url': issue_url,
                'context': context
            })

# Remove duplicates (same issue)
seen_issues = set()
unique_articles = []
for art in tech_book_articles:
    if art['issue'] not in seen_issues:
        seen_issues.add(art['issue'])
        unique_articles.append(art)

# Sort by issue number (most recent first)
unique_articles.sort(key=lambda x: int(x['issue']), reverse=True)

# Write results
output_path = Path("tech_book_recommendations.md")

with open(output_path, 'w', encoding='utf-8') as f:
    f.write("# Technical/Engineering Book Recommendations from Pointer Newsletter\n\n")
    f.write(f"**Found {len(unique_articles)} issues with book recommendations**\n\n")
    f.write("---\n\n")
    
    for i, art in enumerate(unique_articles, 1):
        f.write(f"## {i}. Issue #{art['issue']} ({art['date']})\n\n")
        f.write(f"**Issue URL:** {art['issue_url']}\n\n")
        f.write(f"**Book Mention:**\n> {art['context']}\n\n")
        f.write("---\n\n")

# Also print to console for verification
print(f"Found {len(unique_articles)} issues with technical book recommendations\n")
print("=" * 80)
for i, art in enumerate(unique_articles, 1):
    print(f"\n{i}. Issue #{art['issue']} ({art['date']})")
    print(f"   URL: {art['issue_url']}")

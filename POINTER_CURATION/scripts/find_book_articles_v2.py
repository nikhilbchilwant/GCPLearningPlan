#!/usr/bin/env python3
"""
Find articles that specifically recommend books in the Pointer newsletter archive.
Focus on:
1. Articles with "Books" in their tags
2. Titles/summaries explicitly about book recommendations
"""

import json
import re
from pathlib import Path

# Load the processed articles
data_path = Path("jules_session_9281912658805661847_pointer-gcp-extracts-9281912658805661847/pointer-gcp-extracts/raw_data/processed_articles.json")

with open(data_path, encoding='utf-8') as f:
    data = json.load(f)

# Strong patterns - explicitly about books
STRONG_PATTERNS = [
    r'\bbook[s]?\b.*\b(recommend|list|read|should|must|favorite|best|top)\b',
    r'(recommend|list|should|must|favorite|best|top).*\bbook[s]?\b',
    r'\breading\s+list\b',
    r'\breading\s+material[s]?\b',
    r'(5|five|10|ten|7|seven)\s+book[s]?\b',
    r'book[s]?\s+(that|to|for|every|you)',
    r'(must|should)\s+read\b',
    r'favorite.*reading',
]

compiled_strong = [re.compile(p, re.IGNORECASE) for p in STRONG_PATTERNS]

def matches_strong_pattern(text):
    if not text:
        return False
    for pattern in compiled_strong:
        if pattern.search(text):
            return True
    return False

def has_books_tag(tags):
    """Check if any tag contains 'Book' or 'Books'."""
    for tag in tags:
        if 'book' in str(tag).lower():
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
        
        # Skip generic entries
        if title in ['Most Popular From Last Issue', 'Notable Links', 'Null Pointer', 'Notable Event']:
            continue
        
        # Check for Books tag OR strong content patterns
        has_tag = has_books_tag(tags)
        has_strong_match = matches_strong_pattern(title) or matches_strong_pattern(summary)
        
        if has_tag or has_strong_match:
            # Extract the relevant snippet mentioning books
            match_context = ""
            for pattern in compiled_strong:
                match = pattern.search(summary or "")
                if match:
                    start = max(0, match.start() - 50)
                    end = min(len(summary), match.end() + 100)
                    match_context = "..." + summary[start:end] + "..."
                    break
            
            book_articles.append({
                'issue': issue_num,
                'date': issue_data.get('date', 'Unknown'),
                'title': title,
                'url': url,
                'tags': tags,
                'has_books_tag': has_tag,
                'match_context': match_context
            })

# Sort by issue number (most recent first)
book_articles.sort(key=lambda x: int(x['issue']), reverse=True)

# Write results to file
output_path = Path("book_recommendations.md")

with open(output_path, 'w', encoding='utf-8') as f:
    f.write("# Book Recommendations from Pointer Newsletter\n\n")
    f.write(f"**Found {len(book_articles)} articles with book recommendations**\n\n")
    f.write("---\n\n")
    
    for i, article in enumerate(book_articles, 1):
        f.write(f"## {i}. {article['title']}\n\n")
        f.write(f"- **Issue:** #{article['issue']} ({article['date']})\n")
        f.write(f"- **URL:** [{article['title']}]({article['url']})\n")
        
        if article['has_books_tag']:
            f.write(f"- **Tags:** {', '.join(str(t) for t in article['tags'])}\n")
        
        if article['match_context']:
            f.write(f"- **Context:** {article['match_context']}\n")
        
        f.write("\n---\n\n")

print(f"Found {len(book_articles)} articles with book recommendations")
print(f"Results written to: {output_path.absolute()}")

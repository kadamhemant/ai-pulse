#!/usr/bin/env python3
"""
AI Pulse — Daily AI Learning Generator
Multi-source: Hacker News + NewsAPI + arXiv + Medium RSS
"""

import os
import re
import json
import requests
import feedparser
from pathlib import Path
from datetime import datetime, timedelta, timezone

NEWS_API_KEY = os.getenv('NEWS_API_KEY')
DATA_DIR = Path(__file__).parent / "data"

# 4 sections — each pulls from multiple sources
SECTIONS = ['claude', 'coding', 'agents', 'breakthroughs']

# NewsAPI queries per section
NEWSAPI_QUERIES = {
    'claude': '("Claude" AND ("Anthropic" OR "Claude Code" OR "Sonnet" OR "Opus" OR "Haiku")) NOT (movie OR series)',
    'coding': '("GitHub Copilot" OR "Cursor IDE" OR "Windsurf" OR "Codeium" OR "Copilot CLI" OR "AI coding assistant") AND (developer OR coding OR feature)',
    'agents': '("AI agent" OR "agentic AI" OR "AutoGPT" OR "Hermes Agent" OR "autonomous AI" OR "AI orchestration") NOT (real estate OR insurance)',
    'breakthroughs': '("GPT-5" OR "Gemini" OR "Llama" OR "Mistral" OR "AI breakthrough" OR "AI research" OR "frontier model" OR "AI benchmark")'
}

# Medium RSS feeds per section (public, no auth needed)
MEDIUM_FEEDS = {
    'claude': ['claude', 'anthropic'],
    'coding': ['github-copilot', 'ai-coding', 'cursor-ide'],
    'agents': ['ai-agents', 'agentic-ai', 'autonomous-agents'],
    'breakthroughs': ['artificial-intelligence', 'machine-learning', 'large-language-models']
}

# Hacker News keywords per section
HN_KEYWORDS = {
    'claude': ['claude', 'anthropic'],
    'coding': ['copilot', 'cursor', 'windsurf', 'codeium', 'ai coding', 'ai pair'],
    'agents': ['ai agent', 'agentic', 'autonomous ai', 'auto-gpt', 'autogpt', 'hermes'],
    'breakthroughs': ['gpt-5', 'gpt5', 'gemini', 'llama', 'mistral', 'frontier model', 'sora', 'deepmind', 'openai']
}

# arXiv categories — only for 'breakthroughs' section
ARXIV_CATEGORIES = ['cs.AI', 'cs.LG', 'cs.CL']  # AI, Machine Learning, NLP

# Relevance check keywords per section
RELEVANCE_KEYWORDS = {
    'claude': ['claude', 'anthropic', 'sonnet', 'opus', 'haiku'],
    'coding': ['copilot', 'cursor', 'windsurf', 'codeium', 'ai coding', 'ai pair', 'github', 'developer', 'ide', 'code'],
    'agents': ['agent', 'agentic', 'autonomous', 'hermes', 'autogpt', 'orchestration', 'multi-agent'],
    'breakthroughs': ['gpt', 'gemini', 'llama', 'mistral', 'ai', 'llm', 'model', 'transformer', 'neural', 'benchmark', 'frontier', 'openai', 'deepmind', 'meta ai', 'breakthrough', 'research']
}


def is_relevant(article, section):
    keywords = RELEVANCE_KEYWORDS.get(section, [])
    if not keywords:
        return True
    text = (article.get('title', '') + ' ' + (article.get('excerpt', '') or '')).lower()
    return any(kw in text for kw in keywords)


# ========== Source 1: Hacker News ==========
def fetch_hackernews(section, max_items=4):
    """Fetch top HN stories matching section keywords"""
    keywords = HN_KEYWORDS.get(section, [])
    if not keywords:
        return []

    try:
        # Get top story IDs
        top_ids_resp = requests.get(
            'https://hacker-news.firebaseio.com/v0/topstories.json',
            timeout=10
        )
        top_ids_resp.raise_for_status()
        top_ids = top_ids_resp.json()[:200]  # Look at top 200

        items = []
        for story_id in top_ids:
            if len(items) >= max_items:
                break

            story_resp = requests.get(
                f'https://hacker-news.firebaseio.com/v0/item/{story_id}.json',
                timeout=5
            )
            if not story_resp.ok:
                continue

            story = story_resp.json()
            if not story or story.get('type') != 'story':
                continue

            title = (story.get('title') or '').lower()
            if not any(kw in title for kw in keywords):
                continue

            url = story.get('url') or f"https://news.ycombinator.com/item?id={story_id}"
            ts = datetime.fromtimestamp(story.get('time', 0), tz=timezone.utc).isoformat() if story.get('time') else datetime.now(tz=timezone.utc).isoformat()

            items.append({
                'title': story.get('title', ''),
                'source': 'Hacker News',
                'source_type': 'hackernews',
                'section': section,
                'excerpt': f"💬 {story.get('descendants', 0)} comments · 👤 {story.get('by', 'anon')}",
                'url': url,
                'image': None,
                'score': story.get('score', 0),
                'timestamp': ts,
                'published_at': ts
            })

        print(f"  📰 HN [{section}]: {len(items)} stories")
        return items
    except Exception as e:
        print(f"  ❌ HN [{section}]: {e}")
        return []


# ========== Source 2: NewsAPI ==========
def fetch_newsapi(section, max_items=4):
    if not NEWS_API_KEY:
        return []

    query = NEWSAPI_QUERIES.get(section)
    if not query:
        return []

    try:
        from_date = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
        resp = requests.get(
            'https://newsapi.org/v2/everything',
            params={
                'q': query,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': max_items * 2,
                'from': from_date,
                'apiKey': NEWS_API_KEY
            },
            timeout=15
        )
        resp.raise_for_status()
        articles = resp.json().get('articles', [])

        items = []
        for a in articles:
            if not a.get('title') or a.get('title') == '[Removed]':
                continue
            if len(items) >= max_items:
                break

            published_at = a.get('publishedAt', '')
            try:
                ts = datetime.fromisoformat(published_at.replace('Z', '+00:00')).isoformat()
            except Exception:
                ts = datetime.now(tz=timezone.utc).isoformat()

            item = {
                'title': a.get('title', '')[:160],
                'source': a.get('source', {}).get('name', 'News'),
                'source_type': 'newsapi',
                'section': section,
                'excerpt': (a.get('description') or '')[:280],
                'url': a.get('url', '#'),
                'image': a.get('urlToImage'),
                'timestamp': ts,
                'published_at': published_at or ts
            }
            if is_relevant(item, section):
                items.append(item)

        print(f"  📰 NewsAPI [{section}]: {len(items)} stories")
        return items
    except Exception as e:
        print(f"  ❌ NewsAPI [{section}]: {e}")
        return []


# ========== Source 3: arXiv (research papers) ==========
def fetch_arxiv(max_items=5):
    """Latest AI/ML/NLP papers from arXiv — only for 'breakthroughs' section"""
    try:
        cat_query = '+OR+'.join([f'cat:{c}' for c in ARXIV_CATEGORIES])
        url = f'http://export.arxiv.org/api/query?search_query={cat_query}&sortBy=submittedDate&sortOrder=descending&max_results={max_items}'
        feed = feedparser.parse(url)

        items = []
        for entry in feed.entries:
            title = entry.title.replace('\n', ' ').strip()
            summary = entry.summary.replace('\n', ' ').strip()[:280]
            authors = [a.name for a in entry.authors[:3]] if hasattr(entry, 'authors') else []
            authors_str = ', '.join(authors) + (' et al.' if len(entry.authors) > 3 else '') if authors else 'arXiv'

            try:
                ts = entry.published
                ts_iso = datetime.strptime(ts, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).isoformat()
            except Exception:
                ts_iso = datetime.now(tz=timezone.utc).isoformat()

            items.append({
                'title': title[:160],
                'source': authors_str[:60],
                'source_type': 'arxiv',
                'section': 'breakthroughs',
                'excerpt': summary,
                'url': entry.link,
                'image': None,
                'timestamp': ts_iso,
                'published_at': ts_iso
            })

        print(f"  📰 arXiv [breakthroughs]: {len(items)} papers")
        return items
    except Exception as e:
        print(f"  ❌ arXiv: {e}")
        return []


# ========== Source 4: Medium RSS ==========
def fetch_medium(section, max_items=3):
    tags = MEDIUM_FEEDS.get(section, [])
    items = []

    for tag in tags:
        if len(items) >= max_items:
            break
        try:
            feed = feedparser.parse(f'https://medium.com/feed/tag/{tag}')

            for entry in feed.entries[:5]:
                if len(items) >= max_items:
                    break

                title = entry.title.replace('\n', ' ').strip()
                # Strip HTML from summary
                summary_raw = entry.get('summary', '')
                summary = re.sub(r'<[^>]+>', '', summary_raw).strip()[:280]

                # Extract image from content if available
                image = None
                if hasattr(entry, 'content') and entry.content:
                    img_match = re.search(r'<img[^>]+src="([^"]+)"', entry.content[0].value)
                    if img_match:
                        image = img_match.group(1)

                author = entry.get('author', 'Medium')

                try:
                    ts_iso = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc).isoformat()
                except Exception:
                    ts_iso = datetime.now(tz=timezone.utc).isoformat()

                item = {
                    'title': title[:160],
                    'source': author[:40],
                    'source_type': 'medium',
                    'section': section,
                    'excerpt': summary,
                    'url': entry.link,
                    'image': image,
                    'timestamp': ts_iso,
                    'published_at': ts_iso
                }
                if is_relevant(item, section):
                    items.append(item)
        except Exception as e:
            print(f"  ⚠️  Medium [{tag}]: {e}")

    print(f"  📰 Medium [{section}]: {len(items)} articles")
    return items


# ========== Dedup ==========
def deduplicate(articles):
    seen_urls = set()
    seen_titles = set()
    unique = []
    for article in articles:
        url = article.get('url', '')
        norm_title = re.sub(r'[^\w\s]', '', (article.get('title') or '').lower()).strip()
        norm_title = re.sub(r'\s+', ' ', norm_title)

        if url in seen_urls or (norm_title and norm_title in seen_titles):
            continue
        seen_urls.add(url)
        if norm_title:
            seen_titles.add(norm_title)
        unique.append(article)
    return unique


# ========== Main ==========
def generate_briefing():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    all_articles = []

    for section in SECTIONS:
        print(f"\n🔍 Section: {section}")
        all_articles.extend(fetch_hackernews(section, max_items=4))
        all_articles.extend(fetch_newsapi(section, max_items=4))
        all_articles.extend(fetch_medium(section, max_items=3))

    # arXiv only for breakthroughs section
    print(f"\n🔬 Research papers")
    all_articles.extend(fetch_arxiv(max_items=5))

    unique = deduplicate(all_articles)
    unique.sort(key=lambda x: x.get('published_at', ''), reverse=True)

    # Cap at 80 articles total
    unique = unique[:80]

    output_file = DATA_DIR / "news.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unique, f, indent=2, ensure_ascii=False)

    print(f"\n📊 Total: {len(unique)} unique AI updates saved")

    # Breakdown by section + source
    by_section = {}
    by_source = {}
    for a in unique:
        s = a.get('section', 'unknown')
        st = a.get('source_type', 'unknown')
        by_section[s] = by_section.get(s, 0) + 1
        by_source[st] = by_source.get(st, 0) + 1

    print("\n📂 By section:")
    for k, v in sorted(by_section.items()):
        print(f"   {k}: {v}")

    print("\n🌐 By source:")
    for k, v in sorted(by_source.items()):
        print(f"   {k}: {v}")

    return unique


if __name__ == "__main__":
    print("🤖 AI Pulse — fetching daily AI updates...")
    generate_briefing()
    print("\n✅ Done!")

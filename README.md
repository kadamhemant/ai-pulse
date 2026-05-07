# AI Pulse

Daily AI learning dashboard. Stay current on Claude, AI coding assistants, AI agents, and AI breakthroughs.

**Live site:** https://kadamhemant.github.io/ai-pulse/

## Sections

- 🤖 **Claude Updates** — Anthropic releases, Claude Code, Sonnet/Opus/Haiku updates
- 💻 **AI Coding Assistants** — GitHub Copilot, Cursor, Windsurf, Codeium, Copilot CLI
- 🚀 **AI Agents** — Hermes, AutoGPT, agentic frameworks, autonomous AI
- 🧠 **Breakthroughs** — GPT/Gemini/Llama updates, frontier models, research papers

## Data Sources

- 🟠 **Hacker News** — Top tech discussions (free, no rate limit)
- 📰 **NewsAPI** — Mainstream news (free tier, ~16 req/day)
- 🔬 **arXiv** — Latest AI research papers (free)
- ✍️ **Medium** — Tutorials and deep-dives via public RSS feeds (free)

## Stack

- Static HTML/CSS/JS frontend (modern dark theme, violet/pink AI accents)
- Python script aggregates from 4 sources
- GitHub Actions runs every 6 hours
- GitHub Pages hosts the site

## Setup

1. Add `NEWS_API_KEY` to repo secrets (get free key at https://newsapi.org)
2. Enable GitHub Pages → Source: GitHub Actions
3. Push to `main` to trigger deploy

## Why a separate site?

Other dashboards in this family:
- [news-agent](https://kadamhemant.github.io/news-agent/) — General news
- [dev-pulse](https://kadamhemant.github.io/dev-pulse/) — Engineering news
- [india-pulse](https://kadamhemant.github.io/india-pulse/) — India geopolitics + USA

AI Pulse is laser-focused on **daily AI learning** — not engineering broadly, not news broadly.

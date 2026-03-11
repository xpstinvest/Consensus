# Consensus AI - Product Requirements Document

## Problem Statement
Application de generation de consensus financiers utilisant l'IA pour rechercher en direct sur le web les consensus les plus pertinents.

## Architecture
- **Frontend**: React with Shadcn/UI, Tailwind CSS
- **Backend**: FastAPI with MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **LLM**: emergentintegrations (EMERGENT_LLM_KEY)
- **Financial Data**: yfinance (real-time prices, metrics, news)
- **Web Search**: duckduckgo-search (live web articles)

## What's Been Implemented

### v1.0-1.2 - Core, Watchlist, Charts, Admin
- [x] All core features, watchlist, stock chart popup, admin panel

### v1.3 - UI Redesign & Uniformity (March 11, 2026)
- [x] Uniform dark/light design system across all pages

### v1.4 - AI Model Comparison (March 11, 2026)
- [x] "Comparer 3 IA" - parallel GPT-5.2, Gemini 3, Claude in 3-column grid

### v1.5 - Live Web Search & Market Data (March 11, 2026)
- [x] yfinance: real-time price, P/E, analyst recs, moving averages, news
- [x] DuckDuckGo: recent articles and analyst opinions
- [x] Applied to ALL endpoints: search, compare, suggestions, watchlist refresh
- [x] Suggestions: fetches major index data + market trend web searches
- [x] "Données en direct" green badge on all result views

## Prioritized Backlog

### P1 (High)
- [ ] Export results to PDF/CSV
- [ ] Price alerts

### P2 (Medium)
- [ ] Portfolio tracking
- [ ] Historical consensus trends
- [ ] User preferences / caching

## Credentials
- Admin: username=consensus, password=728592

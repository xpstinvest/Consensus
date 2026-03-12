# Consensus AI - Product Requirements Document

## Problem Statement
Application de recherche de titres financiers avec le PLUS FORT CONSENSUS À L'ACHAT, utilisant 3 modèles IA (GPT-5.2, Gemini 3, Claude) avec données de marché en temps réel.

## Architecture
- **Frontend**: React, Shadcn/UI, Tailwind CSS
- **Backend**: FastAPI, MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **LLM**: emergentintegrations (EMERGENT_LLM_KEY)
- **Live Data**: yfinance (prix, métriques, news) + duckduckgo-search (articles web)

## Implemented Features

### Core (v1.0-1.2)
- [x] Auth (JWT + Google OAuth), Admin panel, Dashboard, Suggestions, Watchlist, Stock chart popup

### UI Redesign (v1.3 - March 11)
- [x] Dark/light theme, uniform design system

### AI Comparison (v1.4 - March 11)
- [x] "Comparer 3 IA" - parallel GPT-5.2, Gemini 3, Claude in 3-column grid

### Live Web Search (v1.5 - March 11)
- [x] yfinance + DuckDuckGo live data injected into all AI prompts
- [x] "Données en direct" badge on results

### Buy Consensus Scoring (v1.6 - March 12)
- [x] All AI prompts reoriented to evaluate STRENGTH OF BUY CONSENSUS
- [x] Score 1-10 returned on all endpoints (search, compare, suggestions, history, watchlist refresh)
- [x] Color-coded score badge: green (8-10 strong buy), yellow (5-7 moderate), red (1-4 weak)
- [x] Suggestions ranked by strongest buy consensus (highest score first)
- [x] Title: "Top Consensus Acheteur", Button: "Trouver le Top 10"

## Backlog
- [ ] Export PDF/CSV
- [ ] Price alerts
- [ ] Portfolio tracking
- [ ] Historical consensus trends
- [ ] User preferences / caching

## Credentials
- Admin: username=consensus, password=728592

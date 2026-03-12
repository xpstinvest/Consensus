# Consensus AI - Product Requirements Document

## Problem Statement
Application de recherche de titres financiers avec le PLUS FORT CONSENSUS À L'ACHAT, utilisant 3 modèles IA avec données web en temps réel.

## Architecture
- **Frontend**: React, Shadcn/UI, Tailwind CSS
- **Backend**: FastAPI, MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **LLM**: emergentintegrations (EMERGENT_LLM_KEY)
- **Live Data**: yfinance + duckduckgo-search

## Implemented Features
- [x] Core: Auth, Admin, Dashboard, Suggestions, Watchlist, Stock chart popup
- [x] UI: Dark/light theme, uniform design system
- [x] AI Comparison: Parallel GPT-5.2, Gemini 3, Claude in 3-column grid
- [x] Live Data: yfinance + DuckDuckGo injected into all AI prompts
- [x] Buy Consensus Scoring: Score 1-10, color-coded (green 8-10, yellow 5-7, red 1-4)
- [x] Suggestions ranked by strongest buy consensus
- [x] Bug fix: Suggestions endpoint returning empty results (simplified prompt + targeted web search)

## Backlog
- [ ] Export PDF/CSV
- [ ] Price alerts
- [ ] Portfolio tracking
- [ ] Historical consensus trends

## Credentials
- Admin: username=consensus, password=728592

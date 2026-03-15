# Consensus AI - PRD

## Problem Statement
Application en francais permettant de generer une liste de titres financiers en utilisant l'IA pour effectuer des recherches web en direct pour le consensus le plus pertinent. L'application fournit une analyse technique approfondie et note les titres sur la base du sentiment de marche et des indicateurs techniques.

## Core Features
1. **Single Ticker Analysis** - Page d'analyse approfondie par ticker avec IA
2. **Suggestion List** - Generation de 10 titres originaux avec filtres de scores minimum
3. **Watchlist** - Gestion d'une watchlist personnelle
4. **Stock Chart** - Modal popup avec historique de prix
5. **Dual Scoring** - Score Marche (IA) + Score Technique (algorithmique)
6. **Regulated Assets Explorer** - Liste de 1400+ actifs EU/FR avec prix live, variations, tri par colonnes
7. **Mobile Responsive Design**
8. **Column Sorting** - Tri du tableau des actifs: serveur (ticker, nom, type, pays, secteur) + client (prix, variation)

## Auth
- JWT custom auth
- Google Social Login (Emergent-managed)
- Admin: id=consensus, mdp=728592

## AI Models
- GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5 (via Emergent LLM Key)

## Tech Stack
- Frontend: React, Tailwind CSS, Shadcn/UI, Recharts, Lucide React
- Backend: FastAPI, MongoDB (motor), Pydantic
- Financial Data: yfinance, pandas-ta, numpy
- Web Search: ddgs
- Web Scraping: requests, beautifulsoup4

## Architecture
```
/app/backend/server.py       - Main API (auth, consensus, assets, admin)
/app/backend/scraper.py      - Web scraper for stocks/ETFs
/app/frontend/src/pages/     - Dashboard, Suggestions, Assets, Admin, Landing
/app/frontend/src/components/ - Header, Auth, ChartPopup, StockChartPopup
/app/frontend/src/context/   - AuthContext, ThemeContext
```

## DB Schema
- users: email, password, role, watchlist
- consensus_searches: user_id, ticker, result, timestamp
- regulated_assets: ticker, name, type, market, country, sector, index_membership
- suggestions, watchlist, admin_sessions, user_sessions

## Completed Features
- [x] JWT + Google Auth
- [x] Admin Panel
- [x] Single Ticker Analysis with 3 AI models
- [x] Suggestion List with score filters
- [x] Watchlist management
- [x] Stock Chart popup
- [x] Dual Score System (Market + Technical)
- [x] Regulated Assets Page (1400+ assets)
- [x] Web Scraping (stocks + ETFs)
- [x] Live Prices + Variations
- [x] Mobile Responsive
- [x] Column Sorting (2026-03-15) - Server sort for text fields, client sort for price/change

## Backlog
- P1: Export PDF/CSV
- P2: Price Alerts
- P3: Automate data updates (cron)
- P3: Expand scraper sources (Italy, Spain)

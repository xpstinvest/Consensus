# Consensus AI - PRD

## Problem Statement
Application en francais permettant de generer une liste de titres financiers en utilisant l'IA pour effectuer des recherches web en direct pour le consensus le plus pertinent. L'application fournit une analyse technique approfondie et note les titres sur la base du sentiment de marche et des indicateurs techniques.

## Core Features
1. **Single Ticker Analysis** - Page d'analyse approfondie par ticker avec IA
2. **Suggestion List** - Generation de 10 titres originaux avec filtres de scores minimum
3. **Watchlist** - Gestion d'une watchlist personnelle
4. **Stock Chart** - Modal popup avec historique de prix
5. **Dual Scoring** - Score Marche (IA) + Score Technique (algorithmique)
6. **Regulated Assets Explorer** - Liste de 1400+ actifs EU/FR avec prix caches, tri par colonnes
7. **Mobile Responsive Design**
8. **Column Sorting** - Tri serveur MongoDB pour toutes les colonnes
9. **Price Cache** - Prix et variations caches en MongoDB, mis a jour en arriere-plan
10. **Sector Trends** - Analyse sectorielle IA multi-modeles (haussier/baissier) avec recherche web en direct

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
/app/backend/server.py       - Main API (auth, consensus, assets, sectors, admin)
/app/backend/scraper.py      - Web scraper for stocks/ETFs
/app/frontend/src/pages/
  Dashboard.js               - Single ticker analysis
  Suggestions.js             - AI suggestion list
  AssetsPage.js              - Regulated assets explorer
  SectorsPage.js             - Sector trends (NEW)
  Landing.js, Login.js, Register.js, AdminLogin.js, AdminDashboard.js
/app/frontend/src/components/ - Header, Auth, ChartPopup, StockChartPopup
/app/frontend/src/context/   - AuthContext, ThemeContext
```

## DB Schema
- users: email, password, role, watchlist
- consensus_searches: user_id, ticker, result, timestamp
- regulated_assets: ticker, name, type, market, country, sector, index_membership, cached_price, cached_change_*, price_updated_at
- sector_analyses: bullish[], bearish[], summary, models_used, model_raw_results, created_at, user_id

## API Endpoints
### Consensus
- POST /api/consensus/search - AI analysis of a ticker
- POST /api/consensus/compare - Compare all 3 models
- GET /api/consensus/history - User search history
- POST /api/consensus/suggest - Generate suggestion list

### Assets
- GET /api/assets/list - List with filters, sorting, cached prices
- GET /api/assets/price-status - Cache status
- POST /api/assets/update-prices - Trigger price cache update
- GET /api/assets/stats, /api/assets/filters, /api/assets/scrape-*, /api/assets/seed

### Sectors (NEW)
- GET /api/sectors/latest - Get cached sector analysis
- POST /api/sectors/analyze - Start background analysis (3 models + GPT synthesis)
- GET /api/sectors/status - Check if analysis is running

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
- [x] Mobile Responsive
- [x] Column Sorting (2026-03-15)
- [x] Price Cache (2026-03-15)
- [x] Sector Trends Page (2026-03-15)
  - Web search for global sector news (ddgs)
  - 3 AI models analyze in parallel
  - GPT-5.2 synthesizes all results
  - Two-column layout: bullish (green) / bearish (red)
  - Scores, consensus count (x/3), detailed explanations
  - Background task with polling + cache

## Backlog
- P1: Export PDF/CSV
- P2: Price Alerts
- P3: Automate data updates (cron)
- P3: Expand scraper sources (Italy, Spain)

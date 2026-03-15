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
8. **Column Sorting** - Tri serveur MongoDB pour toutes les colonnes (ticker, nom, type, pays, secteur, prix, variation)
9. **Price Cache** - Prix et variations caches en MongoDB, mis a jour en arriere-plan via yfinance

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
/app/backend/server.py       - Main API (auth, consensus, assets, admin, price cache)
/app/backend/scraper.py      - Web scraper for stocks/ETFs
/app/frontend/src/pages/     - Dashboard, Suggestions, Assets, Admin, Landing
/app/frontend/src/components/ - Header, Auth, ChartPopup, StockChartPopup
/app/frontend/src/context/   - AuthContext, ThemeContext
```

## DB Schema
- users: email, password, role, watchlist
- consensus_searches: user_id, ticker, result, timestamp
- regulated_assets: ticker, name, type, market, country, sector, index_membership, cached_price, cached_change_1d, cached_change_5d, cached_change_1mo, cached_change_3mo, cached_change_6mo, cached_change_1y, price_updated_at

## API Endpoints (Assets)
- GET /api/assets/list - List assets with filters, sorting (all server-side), cached prices
- GET /api/assets/price-status - Get cache status (cached_count, total, last_updated)
- POST /api/assets/update-prices - Trigger background price cache update (admin)
- GET /api/assets/stats, /api/assets/filters, /api/assets/scrape-*, /api/assets/seed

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
- [x] Column Sorting - all server-side MongoDB sorting (2026-03-15)
- [x] Price Cache - cached_price and cached_change_* in MongoDB (2026-03-15)
  - Background task fetches prices from yfinance in batches of 50
  - Auto-starts on server boot if no cached prices exist
  - Admin can trigger manual update via "Maj Prix" button
  - Price freshness badge shown in UI
  - Response time: ~0.1s (was 15s+)

## Backlog
- P1: Export PDF/CSV
- P2: Price Alerts
- P3: Automate data updates (cron)
- P3: Expand scraper sources (Italy, Spain)

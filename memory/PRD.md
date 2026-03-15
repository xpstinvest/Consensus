# Consensus AI - Product Requirements Document

## Problem Statement
Application de recherche de titres financiers avec le PLUS FORT CONSENSUS À L'ACHAT, utilisant 3 modèles IA avec données web en temps réel et analyse technique approfondie.

## Architecture
- **Frontend**: React, Shadcn/UI, Tailwind CSS
- **Backend**: FastAPI, MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **LLM**: emergentintegrations (EMERGENT_LLM_KEY) - GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5
- **Live Data**: yfinance + ddgs (DuckDuckGo Search)
- **Technical Analysis**: numpy + yfinance (SMA, EMA, RSI, MACD, Bollinger, ATR, Support/Resistance)

## Core Features

### Implemented Features (100%)
- [x] **Authentication**: JWT + Google OAuth
- [x] **Admin Panel**: Stats, user management (id: consensus, mdp: 728592)
- [x] **Single Ticker Analysis**: Search by ticker with AI consensus
- [x] **Suggestion List**: Generate Top 10 tickers with strongest buy consensus
- [x] **Watchlist**: Save tickers, refresh consensus
- [x] **Stock Chart Popup**: View price history for any ticker
- [x] **Compare 3 IA**: Parallel analysis from GPT-5.2, Gemini 3, Claude
- [x] **Live Web Search**: yfinance + DuckDuckGo data injection
- [x] **DUAL-SCORE SYSTEM** (March 2026):
  - `score_market` (1-10): AI-generated score from market analysis (news, analyst ratings, web search)
  - `score_technical` (1-10): Algorithmic score from technical indicators
- [x] **Technical Analysis Panels**: RSI(14), MACD, SMA 20/50/200, EMA 12/26, Bollinger Bands, Support/Resistance, ATR(14), Volume ratio
- [x] **Score Filters**: Minimum score filters for suggestions list (market & technical)
- [x] **Mobile Responsive**: Optimized layout for mobile devices
- [x] **Regulated Assets Database (EU/FR)**: 1,417 assets via web scraping
  - 1,298 actions (France, Germany, Belgium, Netherlands)
  - 119 ETFs (Amundi, iShares, Vanguard, Xtrackers, Lyxor)
  - Filters: Type, Country, Market, Index, Sector, Search
  - **Live prices with configurable variation period** (1D, 5D, 1M, 3M, 6M, 1Y)
  - Color-coded variation (green positive, red negative)
  - Admin: Scrape actions, Scrape ETFs, Seed database

### UI/UX
- [x] Dark/light theme toggle
- [x] Uniform design system
- [x] Color-coded score badges: green (8-10), yellow (5-7), red (1-4)
- [x] "Données en direct" badge
- [x] Expandable technical analysis panels

## Backlog (Future Tasks)
- [ ] **P1**: Export PDF/CSV for analysis results
- [ ] **P2**: Price alerts for watchlist items
- [ ] Portfolio tracking
- [ ] Historical consensus trends

## Technical Details

### Key Endpoints
- `POST /api/consensus/search` - Single ticker analysis
- `POST /api/consensus/compare` - Compare 3 AI models
- `POST /api/consensus/suggestions` - Generate Top 10 list
- `GET/POST /api/consensus/watchlist` - Watchlist management
- `GET /api/stocks/{symbol}/chart` - Stock chart data

### Data Models
- `ConsensusResult`: id, ticker, asset_type, timeframe, model, consensus, recommendation, confidence, score_market, score_technical, key_points, sources, technical
- `SuggestedTicker`: ticker, name, recommendation, confidence, score_market, score_technical, reason, technical
- `TechnicalIndicators`: sma_20/50/200, ema_12/26, rsi_14, macd, bollinger_*, support, resistance, atr_14, volume_*

### Scoring System
- **Score Marché** (AI-driven): Evaluates buy consensus strength from:
  - Analyst ratings and recommendations
  - News sentiment
  - Price targets vs current price
  - Web search context
- **Score Technique** (Algorithmic): Calculated from:
  - Price position vs SMA 20/50/200
  - RSI (oversold < 30, overbought > 70)
  - MACD histogram direction
  - Bollinger band position
  - Volume ratio

## Credentials
- **Admin**: username=consensus, password=728592
- **Test User**: testuser@example.com / testpass123

## Last Updated
March 15, 2026 - Live prices with configurable variation period (1J/5J/1M/3M/6M/1A)

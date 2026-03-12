# Consensus AI - Product Requirements Document

## Problem Statement
Application de recherche de titres financiers avec le PLUS FORT CONSENSUS À L'ACHAT, utilisant 3 modèles IA avec données web en temps réel et analyse technique.

## Architecture
- **Frontend**: React, Shadcn/UI, Tailwind CSS
- **Backend**: FastAPI, MongoDB
- **Auth**: JWT + Emergent Google OAuth
- **LLM**: emergentintegrations (EMERGENT_LLM_KEY)
- **Live Data**: yfinance + duckduckgo-search
- **Technical Analysis**: numpy + yfinance (SMA, EMA, RSI, MACD, Bollinger, ATR, Support/Resistance)

## Implemented Features
- [x] Core: Auth, Admin, Dashboard, Suggestions, Watchlist, Stock chart popup
- [x] UI: Dark/light theme, uniform design system
- [x] AI Comparison: Parallel GPT-5.2, Gemini 3, Claude in 3-column grid
- [x] Live Data: yfinance + DuckDuckGo injected into all AI prompts
- [x] Buy Consensus Scoring: Score 1-10, color-coded
- [x] Real Technical Analysis: SMA 20/50/200, EMA 12/26, RSI(14), MACD+Signal+Histogram, Bollinger Bands, Support/Resistance, ATR(14), Volume ratio
- [x] Technical indicators displayed in results (3-column layout with visual RSI bar)
- [x] Technical data fed to AI for more informed analysis

## Backlog
- [ ] Export PDF/CSV
- [ ] Price alerts
- [ ] Portfolio tracking
- [ ] Historical consensus trends

## Credentials
- Admin: username=consensus, password=728592

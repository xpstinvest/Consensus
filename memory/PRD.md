# Consensus AI - Product Requirements Document

## Problem Statement
Application de generation de consensus financiers utilisant l'IA pour rechercher en direct sur le web les consensus les plus pertinents. L'utilisateur peut renseigner:
- Le type de titre (actions, ETF, crypto, obligations)
- Le ticker/nom du titre
- Le delai de projection (court/moyen/long terme)
- Le modele IA (GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5)

## Architecture
- **Frontend**: React with Shadcn/UI components, Tailwind CSS
- **Backend**: FastAPI with MongoDB
- **Authentication**: JWT tokens + Emergent Google OAuth
- **LLM Integration**: emergentintegrations library with EMERGENT_LLM_KEY
- **Financial Data**: yfinance library (real-time prices, metrics, news)
- **Web Search**: duckduckgo-search library (live web articles)

## What's Been Implemented

### v1.0 - Core Features
- [x] Landing page, registration/login (JWT + Google OAuth)
- [x] Dashboard with consensus search form (4 asset types, 3 timeframes, 3 AI models)
- [x] Search history, theme toggle (light/dark), responsive design

### v1.1 - Watchlist & Charts
- [x] Personal watchlist (add/view/refresh/remove)
- [x] Stock chart popup (yfinance + recharts)
- [x] Suggestions page (10 recommended securities)

### v1.2 - Admin Panel
- [x] Admin login (id: consensus, mdp: 728592)
- [x] Dashboard stats, user management, recent searches monitoring

### v1.3 - UI Redesign & Uniformity (March 11, 2026)
- [x] Dark/light theme, comprehensive design system in index.css
- [x] Uniform styling across ALL pages

### v1.4 - AI Model Comparison (March 11, 2026)
- [x] "Comparer 3 IA" button - parallel calls to GPT-5.2, Gemini 3, Claude
- [x] 3-column responsive grid with side-by-side results

### v1.5 - Live Web Search & Market Data (March 11, 2026)
- [x] yfinance integration: real-time price, P/E, analyst recs, 52-week range, moving averages, news
- [x] DuckDuckGo web search: recent articles and analyst opinions
- [x] Live context injected into ALL AI prompts (search, compare, watchlist refresh)
- [x] "Données en direct" green badge indicator on results
- [x] AI analyses now cite real numbers and sources

## Prioritized Backlog

### P1 (High)
- [ ] Export results to PDF/CSV
- [ ] Price alerts

### P2 (Medium)
- [ ] Portfolio tracking
- [ ] Historical consensus trends
- [ ] User preferences/settings page
- [ ] Caching for repeated queries

## Credentials
- Admin: username=consensus, password=728592
- Users: register via /register page

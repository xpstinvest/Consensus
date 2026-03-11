# Consensus AI - Product Requirements Document

## Problem Statement
Application de generation de consensus financiers utilisant l'IA pour rechercher en direct sur le web les consensus les plus pertinents. L'utilisateur peut renseigner:
- Le type de titre (actions, ETF, crypto, obligations)
- Le ticker/nom du titre
- Le delai de projection (court/moyen/long terme)
- Le modele IA (GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5)

## User Personas
1. **Investisseur particulier** - Recherche des analyses rapides pour prendre des decisions d'investissement
2. **Trader actif** - Besoin de consensus a court terme pour le trading
3. **Analyste financier** - Utilise l'outil pour completer ses propres analyses

## Core Requirements
- Multi-model AI support (GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5)
- Asset types: Actions, ETF, Crypto, Obligations
- Timeframes: Court terme (1-3 mois), Moyen terme (6-12 mois), Long terme (2-5 ans)
- User authentication (JWT + Google OAuth)
- Theme customization (light/dark)
- Search history per user

## Architecture
- **Frontend**: React with Shadcn/UI components, Tailwind CSS
- **Backend**: FastAPI with MongoDB
- **Authentication**: JWT tokens + Emergent Google OAuth
- **LLM Integration**: emergentintegrations library with EMERGENT_LLM_KEY
- **Financial Data**: yfinance library (no API key required)

## What's Been Implemented

### v1.0 - Core Features
- [x] Landing page with feature showcase
- [x] User registration/login with JWT
- [x] Google OAuth integration via Emergent Auth
- [x] Dashboard with consensus search form
- [x] AI-powered consensus generation (3 models)
- [x] Search history with persistence
- [x] Theme toggle (light/dark)
- [x] All 4 asset types, all 3 timeframes
- [x] Responsive design

### v1.1 - Watchlist & Charts
- [x] Add tickers to personal watchlist
- [x] View/refresh/remove watchlist items
- [x] Stock chart popup using yfinance + recharts
- [x] Suggestions page (generate 10 recommended securities)

### v1.2 - Admin Panel
- [x] Admin login (id: consensus, mdp: 728592)
- [x] Admin dashboard with stats (users, searches, suggestions, watchlist)
- [x] User management (view all, delete)
- [x] Recent searches monitoring

### v1.3 - UI Redesign & Uniformity (March 11, 2026)
- [x] Dark/light theme with tech/finance aesthetic
- [x] Comprehensive design system in index.css
- [x] Uniform styling across ALL pages
- [x] Standardized headers, typography, cards, pills, badges

### v1.4 - AI Model Comparison (March 11, 2026)
- [x] "Comparer 3 IA" button on Dashboard
- [x] Backend /api/consensus/compare endpoint using asyncio.gather for parallel calls
- [x] 3-column responsive grid showing side-by-side results from GPT-5.2, Gemini 3, Claude
- [x] Each card shows: model name, recommendation badge, confidence, consensus, key points, sources
- [x] Error handling per-model (if one model fails, others still show)
- [x] Results stored in search history for each model
- [x] Chart button accessible from comparison view

## Prioritized Backlog

### P1 (High)
- [ ] Export results to PDF/CSV
- [ ] Price alerts integration

### P2 (Medium)
- [ ] Portfolio tracking
- [ ] Historical consensus trends
- [ ] Email notifications
- [ ] User preferences/settings page
- [ ] Caching for repeated queries

## Technical Notes
- EMERGENT_LLM_KEY used for all AI integrations
- MongoDB collections: users, consensus_searches, watchlist, suggestions, user_sessions, admin_sessions
- All API routes prefixed with /api
- yfinance for stock data (no API key needed)
- Compare endpoint uses asyncio.gather for parallel model calls

## Credentials
- Admin: username=consensus, password=728592
- Users: register via /register page

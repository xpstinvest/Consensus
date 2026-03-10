# Consensus AI - Product Requirements Document

## Problem Statement
Application de génération de consensus financiers utilisant l'IA pour rechercher en direct sur le web les consensus les plus pertinents. L'utilisateur peut renseigner:
- Le type de titre (actions, ETF, crypto, obligations)
- Le ticker/nom du titre
- Le délai de projection (court/moyen/long terme)
- Le modèle IA (GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5)

## User Personas
1. **Investisseur particulier** - Recherche des analyses rapides pour prendre des décisions d'investissement
2. **Trader actif** - Besoin de consensus à court terme pour le trading
3. **Analyste financier** - Utilise l'outil pour compléter ses propres analyses

## Core Requirements (Static)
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

## What's Been Implemented (v1.0 - March 10, 2026)
- [x] Landing page with feature showcase
- [x] User registration/login with JWT
- [x] Google OAuth integration via Emergent Auth
- [x] Dashboard with consensus search form
- [x] AI-powered consensus generation
- [x] Search history with persistence
- [x] Theme toggle (light/dark)
- [x] All 3 AI models (GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5)
- [x] All 4 asset types
- [x] All 3 timeframes
- [x] Responsive design

## Prioritized Backlog

### P0 (Critical) - Done
- ✅ Core search functionality
- ✅ Authentication flow
- ✅ Result display

### P1 (High)
- [ ] Export results to PDF/CSV
- [ ] Comparative analysis between models
- [ ] Price alerts integration

### P2 (Medium)
- [ ] Portfolio tracking
- [ ] Historical consensus trends
- [ ] Email notifications

## Next Action Items
1. Add export functionality (PDF/CSV)
2. Implement comparison view between AI models
3. Add more financial data sources
4. Implement caching for repeated queries
5. Add user preferences/settings page

## Technical Notes
- EMERGENT_LLM_KEY used for all AI integrations
- MongoDB collections: users, user_sessions, consensus_searches
- All API routes prefixed with /api

## Update v1.1 - March 10, 2026
### Watchlist Feature Added
- [x] Add tickers to personal watchlist
- [x] View watchlist with last recommendation status
- [x] Refresh individual watchlist items with AI analysis
- [x] Remove items from watchlist
- [x] Auto-update recommendation badges after refresh
- [x] Show last update timestamp

### Technical Changes
- Added MongoDB collection: watchlist
- New endpoints: GET/POST/DELETE /api/consensus/watchlist
- Refresh endpoint: POST /api/consensus/watchlist/{id}/refresh

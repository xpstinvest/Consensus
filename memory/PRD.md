# Consensus AI - PRD

## Problem Statement
Application en francais permettant de generer une liste de titres financiers en utilisant l'IA pour effectuer des recherches web en direct pour le consensus le plus pertinent. Analyse technique approfondie et notation des titres sur la base du sentiment de marche et des indicateurs techniques.

## Core Features
1. **Single Ticker Analysis** - Analyse approfondie par ticker avec IA
2. **Suggestion List** - 10 titres originaux avec filtres de scores minimum
3. **Watchlist** - Gestion personnelle
4. **Stock Chart** - Modal popup avec historique de prix
5. **Dual Scoring** - Score Marche (IA) + Score Technique (algorithmique)
6. **Regulated Assets Explorer** - 1400+ actifs EU + US avec prix caches, tri par colonnes
7. **Mobile Responsive Design**
8. **Column Sorting** - Tri serveur MongoDB pour toutes les colonnes
9. **Price Cache** - Prix caches en MongoDB, mis a jour en arriere-plan
10. **Sector Trends** - Analyse sectorielle IA multi-modeles (haussier/baissier)
11. **Settings Page** - Config IA par fonctionnalite (multi-modeles + combineur), automatismes, preferences
12. **US Assets** - Scraping S&P 500, NASDAQ-100, ETFs US
13. **Automations** - Scan quotidien actifs, MAJ prix, analyse sectorielle auto

## Auth
- JWT custom auth + Google Social Login
- Admin: id=consensus, mdp=728592

## AI Models
- GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5 (via Emergent LLM Key)
- Configurable par fonctionnalite: single model ou combinaison + choix du combineur

## Architecture
```
/app/backend/server.py       - Main API (auth, consensus, assets, sectors, settings, admin)
/app/backend/scraper.py      - Web scraper EU + US (stocks + ETFs)
/app/frontend/src/pages/
  Dashboard.js               - Analyse ticker (historique retire)
  Suggestions.js             - Liste IA
  AssetsPage.js              - Actifs regules EU + US
  SectorsPage.js             - Tendances sectorielles
  SettingsPage.js            - Parametres (NEW)
```

## DB Schema
- users, consensus_searches, suggestions, watchlist
- regulated_assets: ticker, name, type, market, country, sector, index_membership, cached_price, cached_change_*, price_updated_at
- sector_analyses: bullish[], bearish[], summary, models_used, created_at
- user_settings: user_id, ai_config, automations, notifications, language

## Completed Features
- [x] JWT + Google Auth, Admin Panel
- [x] Single Ticker Analysis, Suggestions, Watchlist, Chart
- [x] Dual Score System, Regulated Assets, Web Scraping EU
- [x] Mobile Responsive, Column Sorting, Price Cache
- [x] Sector Trends Page (2026-03-15)
- [x] History panel removed from Dashboard (2026-03-16)
- [x] US Assets scraping endpoint (2026-03-16)
- [x] Settings page with AI config + automations (2026-03-16)
- [x] Automation scheduler system (2026-03-16)
- [x] Settings gear icon on all pages (2026-03-16)
- [x] Commodities Analysis Page (2026-03-21) - 22 matières premières avec scores Marché/Technique, sentiment IA
- [x] Commodities Actions Column (2026-03-21) - Graphique, Recherche, Watchlist ajoutés au tableau matières premières
- [x] Dashboard Trash2 import fix (2026-03-21) - Correction bug import lucide-react

## Backlog
- P1: Export PDF/CSV - Boutons export pour résultats d'analyse et listes d'actifs
- P2: Price Alerts - Alertes de prix sur watchlist
- P3: Expand scraper sources (marchés IT, ES, Asie)

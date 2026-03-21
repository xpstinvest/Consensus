import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  BarChart3,
  Sun,
  Moon,
  LogOut,
  Search,
  Loader2,
  TrendingUp,
  TrendingDown,
  Minus,
  Brain,
  Star,
  User,
  ListOrdered,
  FileSearch,
  LineChart,
  Zap,
  Globe,
  Activity,
  ChevronDown,
  ChevronUp,
  Database,
  Layers,
  Settings,
  Gem
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const Suggestions = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [assetType, setAssetType] = useState('action');
  const [regulation, setRegulation] = useState('tout');
  const [horizon, setHorizon] = useState('1_an');
  const [model, setModel] = useState('gpt-5.2');
  const [minScoreMarket, setMinScoreMarket] = useState(1);
  const [minScoreTechnical, setMinScoreTechnical] = useState(1);
  
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState(null);
  const [chartSymbol, setChartSymbol] = useState(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      navigate('/login');
    }
  }, [authLoading, isAuthenticated, navigate]);

  const getAuthHeaders = () => {
    if (token) {
      return { Authorization: `Bearer ${token}` };
    }
    return {};
  };

  const handleSearch = async () => {
    setLoading(true);
    setSuggestions(null);
    
    try {
      const response = await axios.post(
        `${API}/consensus/suggestions`,
        {
          asset_type: assetType,
          regulation: regulation,
          horizon: horizon,
          model: model,
          min_score_market: minScoreMarket,
          min_score_technical: minScoreTechnical
        },
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      setSuggestions(response.data);
      toast.success('Liste générée avec succès !');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors de la génération');
    } finally {
      setLoading(false);
    }
  };

  const addToWatchlist = async (ticker) => {
    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        {
          ticker: ticker,
          asset_type: assetType,
          timeframe: horizon.replace('_', ' ')
        },
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      toast.success(`${ticker} ajouté à la watchlist !`);
    } catch (error) {
      if (error.response?.status === 400) {
        toast.error('Déjà dans la watchlist');
      } else {
        toast.error('Erreur');
      }
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  const getBadgeClass = (rec) => {
    if (rec?.includes('ACHETER')) return 'badge-success';
    if (rec?.includes('VENDRE')) return 'badge-danger';
    return 'badge-warning';
  };

  const getRecommendationIcon = (rec) => {
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-4 h-4" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-4 h-4" />;
    return <Minus className="w-4 h-4" />;
  };

  const getConfidenceColor = (conf) => {
    if (conf === 'ELEVE') return 'text-green-400';
    if (conf === 'FAIBLE') return 'text-red-400';
    return 'text-yellow-400';
  };

  const getScoreColor = (score) => {
    if (score >= 8) return 'text-green-400 border-green-400/30 bg-green-400/10';
    if (score >= 5) return 'text-yellow-400 border-yellow-400/30 bg-yellow-400/10';
    return 'text-red-400 border-red-400/30 bg-red-400/10';
  };

  const ScoreBadge = ({ value, label, size = 'sm' }) => {
    if (value == null) return null;
    const sizeClasses = size === 'lg' 
      ? 'w-12 h-12 sm:w-14 sm:h-14 text-base sm:text-xl' 
      : 'w-8 h-8 sm:w-10 sm:h-10 text-xs sm:text-sm';
    return (
      <div className={`${sizeClasses} rounded-lg border-2 flex flex-col items-center justify-center ${getScoreColor(value)}`}>
        <span className="font-bold leading-none">{value}</span>
        <span className="text-[6px] sm:text-[8px] uppercase tracking-wider opacity-70">{label}</span>
      </div>
    );
  };

  const [expandedIndex, setExpandedIndex] = useState(null);

  const TechnicalMiniPanel = ({ tech }) => {
    if (!tech) return null;
    
    const rsiStatus = tech.rsi_14 ? (tech.rsi_14 > 70 ? 'SURACHAT' : tech.rsi_14 < 30 ? 'SURVENTE' : 'NEUTRE') : null;
    const rsiColor = tech.rsi_14 > 70 ? 'text-red-400' : tech.rsi_14 < 30 ? 'text-green-400' : 'text-yellow-400';
    const macdBullish = tech.macd_histogram > 0;

    return (
      <div className="bg-secondary/30 rounded-lg p-2.5 sm:p-4 mt-2 sm:mt-3 space-y-2 sm:space-y-3">
        <h4 className="text-caption sm:text-body-sm font-semibold flex items-center gap-2">
          <Activity className="w-3 h-3 sm:w-4 sm:h-4 text-primary" /> Analyse Technique
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 sm:gap-4 text-caption sm:text-body-sm">
          {/* Moyennes Mobiles */}
          <div className="space-y-1 sm:space-y-1.5">
            <span className="text-label text-muted-foreground block">MOYENNES MOBILES</span>
            {tech.sma_20 && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">SMA 20</span>
                <span className={tech.current_price > tech.sma_20 ? 'text-green-400' : 'text-red-400'}>{tech.sma_20}</span>
              </div>
            )}
            {tech.sma_50 && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">SMA 50</span>
                <span className={tech.current_price > tech.sma_50 ? 'text-green-400' : 'text-red-400'}>{tech.sma_50}</span>
              </div>
            )}
            {tech.sma_200 && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">SMA 200</span>
                <span className={tech.current_price > tech.sma_200 ? 'text-green-400' : 'text-red-400'}>{tech.sma_200}</span>
              </div>
            )}
          </div>
          {/* Oscillateurs */}
          <div className="space-y-1 sm:space-y-1.5">
            <span className="text-label text-muted-foreground block">OSCILLATEURS</span>
            {tech.rsi_14 != null && (
              <div className="flex justify-between items-center">
                <span className="text-muted-foreground">RSI (14)</span>
                <div className="flex items-center gap-1 sm:gap-2">
                  <span className={`font-semibold ${rsiColor}`}>{tech.rsi_14}</span>
                  <span className={`text-[9px] sm:text-[10px] px-1 sm:px-1.5 py-0.5 rounded ${rsiColor} bg-current/10`}>{rsiStatus}</span>
                </div>
              </div>
            )}
            {tech.macd != null && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">MACD</span>
                <span className={macdBullish ? 'text-green-400' : 'text-red-400'}>{macdBullish ? '↑' : '↓'}</span>
              </div>
            )}
          </div>
          {/* Niveaux */}
          <div className="space-y-1 sm:space-y-1.5">
            <span className="text-label text-muted-foreground block">NIVEAUX</span>
            {tech.support && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">Support</span>
                <span className="text-green-400">{tech.support}</span>
              </div>
            )}
            {tech.resistance && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">Résistance</span>
                <span className="text-red-400">{tech.resistance}</span>
              </div>
            )}
            {tech.current_price && (
              <div className="flex justify-between">
                <span className="text-muted-foreground">Prix</span>
                <span className="font-semibold">{tech.current_price}</span>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  if (authLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="suggestions-page">
      <div className="fixed inset-0 grid-pattern opacity-40 pointer-events-none" />
      
      {/* Header */}
      <header className="glass border-b border-border sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-3 sm:px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2 sm:gap-3">
            <div className="w-8 h-8 bg-primary/15 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-4 h-4 text-primary" />
            </div>
            <span className="text-body sm:text-h3 font-semibold">Consensus<span className="text-primary">AI</span></span>
          </div>

          <nav className="flex items-center gap-1">
            <Link to="/dashboard">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <FileSearch className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Recherche</span>
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 bg-primary/10 border border-primary/20 text-primary text-caption sm:text-body-sm">
              <ListOrdered className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Liste</span>
            </Button>
            <Link to="/assets">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <Database className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Actifs EU</span>
              </Button>
            </Link>
            <Link to="/secteurs">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <Layers className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Secteurs</span>
              </Button>
            </Link>
            <Link to="/matieres-premieres">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <Gem className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Matières</span>
              </Button>
            </Link>
          </nav>

          <div className="flex items-center gap-1 sm:gap-3">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9" data-testid="theme-toggle">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            <div className="flex items-center gap-1 sm:gap-2 pl-2 sm:pl-3 border-l border-border">
              <div className="w-7 h-7 sm:w-8 sm:h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {user?.picture ? (
                  <img src={user.picture} alt="" className="w-7 h-7 sm:w-8 sm:h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-body-sm hidden lg:block">{user?.name}</span>
              <Link to="/parametres"><Button variant="ghost" size="icon" className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9"><Settings className="w-4 h-4" /></Button></Link>
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9" data-testid="logout-btn">
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-3 sm:px-6 py-4 sm:py-8 relative z-10">
        {/* Search Form */}
        <div className="card-base p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="section-header">
            <div className="section-icon w-8 h-8 sm:w-10 sm:h-10"><ListOrdered className="w-4 h-4 sm:w-5 sm:h-5 text-primary" /></div>
            <div>
              <h2 className="text-body sm:text-h3 font-semibold">Top Consensus Acheteur</h2>
              <p className="text-caption sm:text-body-sm text-muted-foreground">Trouvez les 10 titres avec le plus fort consensus</p>
            </div>
          </div>

          {/* Titres */}
          <div className="mb-4 sm:mb-6">
            <label className="text-label text-muted-foreground block mb-2 sm:mb-3">TITRES</label>
            <div className="flex flex-wrap gap-1.5 sm:gap-2">
              <button onClick={() => setAssetType('action')} className={`${assetType === 'action' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>ACTIONS</button>
              <button onClick={() => setAssetType('etf')} className={`${assetType === 'etf' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>ETFs</button>
            </div>
          </div>

          {/* Régulation */}
          <div className="mb-4 sm:mb-6">
            <label className="text-label text-muted-foreground block mb-2 sm:mb-3">RÉGULATION</label>
            <div className="flex flex-wrap gap-1.5 sm:gap-2">
              <button onClick={() => setRegulation('tout')} className={`${regulation === 'tout' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>TOUT</button>
              <button onClick={() => setRegulation('us')} className={`${regulation === 'us' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>US</button>
              <button onClick={() => setRegulation('eu')} className={`${regulation === 'eu' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>EU</button>
            </div>
          </div>

          {/* Horizon */}
          <div className="mb-4 sm:mb-6">
            <label className="text-label text-muted-foreground block mb-2 sm:mb-3">HORIZON</label>
            <div className="flex flex-wrap gap-1.5 sm:gap-2">
              <button onClick={() => setHorizon('1_mois')} className={`${horizon === '1_mois' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>1 MOIS</button>
              <button onClick={() => setHorizon('3_mois')} className={`${horizon === '3_mois' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>3 MOIS</button>
              <button onClick={() => setHorizon('6_mois')} className={`${horizon === '6_mois' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>6 MOIS</button>
              <button onClick={() => setHorizon('1_an')} className={`${horizon === '1_an' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>1 AN</button>
              <button onClick={() => setHorizon('5_ans')} className={`${horizon === '5_ans' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>5 ANS</button>
              <button onClick={() => setHorizon('10_ans')} className={`${horizon === '10_ans' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-2.5 sm:px-4 py-1.5 sm:py-2`}>10 ANS</button>
            </div>
          </div>

          {/* Moteur IA */}
          <div className="mb-6 sm:mb-8">
            <label className="text-label text-muted-foreground block mb-2 sm:mb-3">MOTEUR IA</label>
            <div className="flex flex-wrap gap-1.5 sm:gap-2">
              <button onClick={() => setModel('gpt-5.2')} className={`${model === 'gpt-5.2' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>GPT-5.2</button>
              <button onClick={() => setModel('gemini-3-flash')} className={`${model === 'gemini-3-flash' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>GEMINI 3</button>
              <button onClick={() => setModel('claude-sonnet-4.5')} className={`${model === 'claude-sonnet-4.5' ? 'pill-active' : 'pill-default'} text-caption sm:text-body-sm px-3 sm:px-4 py-1.5 sm:py-2`}>CLAUDE</button>
            </div>
          </div>

          {/* Score Filters */}
          <div className="mb-6 sm:mb-8">
            <label className="text-label text-muted-foreground block mb-2 sm:mb-3">SCORES MINIMUM</label>
            <div className="grid grid-cols-2 gap-3 sm:gap-4">
              <div className="bg-secondary/50 rounded-lg p-3 sm:p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Score Marché</span>
                  <span className={`text-body sm:text-h3 font-bold ${minScoreMarket >= 8 ? 'text-green-400' : minScoreMarket >= 5 ? 'text-yellow-400' : 'text-red-400'}`}>{minScoreMarket}</span>
                </div>
                <input 
                  type="range" 
                  min="1" 
                  max="10" 
                  value={minScoreMarket} 
                  onChange={(e) => setMinScoreMarket(parseInt(e.target.value))}
                  className="w-full h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
                  data-testid="min-score-market-slider"
                />
                <div className="flex justify-between text-[10px] sm:text-caption text-muted-foreground mt-1">
                  <span>1</span>
                  <span>5</span>
                  <span>10</span>
                </div>
              </div>
              <div className="bg-secondary/50 rounded-lg p-3 sm:p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Score Technique</span>
                  <span className={`text-body sm:text-h3 font-bold ${minScoreTechnical >= 8 ? 'text-green-400' : minScoreTechnical >= 5 ? 'text-yellow-400' : 'text-red-400'}`}>{minScoreTechnical}</span>
                </div>
                <input 
                  type="range" 
                  min="1" 
                  max="10" 
                  value={minScoreTechnical} 
                  onChange={(e) => setMinScoreTechnical(parseInt(e.target.value))}
                  className="w-full h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
                  data-testid="min-score-technical-slider"
                />
                <div className="flex justify-between text-[10px] sm:text-caption text-muted-foreground mt-1">
                  <span>1</span>
                  <span>5</span>
                  <span>10</span>
                </div>
              </div>
            </div>
          </div>

          {/* Search Button */}
          <Button
            onClick={handleSearch}
            disabled={loading}
            className="w-full h-10 sm:h-11 bg-primary hover:bg-primary/90 glow text-body-sm sm:text-body"
            data-testid="search-suggestions-btn"
          >
            {loading ? (
              <><Loader2 className="w-4 h-4 sm:w-5 sm:h-5 animate-spin mr-2" /> Génération...</>
            ) : (
              <><Zap className="w-4 h-4 sm:w-5 sm:h-5 mr-2" /> Trouver le Top 10</>
            )}
          </Button>
        </div>

        {/* Results */}
        {suggestions && (
          <div className="card-base p-3 sm:p-6" data-testid="suggestions-results">
            <div className="section-header flex-wrap gap-2">
              <div className="section-icon w-8 h-8 sm:w-10 sm:h-10"><ListOrdered className="w-4 h-4 sm:w-5 sm:h-5 text-primary" /></div>
              <div className="flex-1 min-w-0">
                <h2 className="text-body sm:text-h3 font-semibold">{suggestions.suggestions.length} titres recommandés</h2>
                <p className="text-caption sm:text-body-sm text-muted-foreground">
                  {assetType === 'action' ? 'Actions' : 'ETFs'} • {regulation.toUpperCase()} • {horizon.replace('_', ' ')}
                </p>
              </div>
              <div className="flex items-center gap-2 sm:gap-3">
                <div className="flex items-center gap-1 sm:gap-1.5 text-green-400 text-[10px] sm:text-mono-sm">
                  <Globe className="w-3 h-3 sm:w-4 sm:h-4" /> <span className="hidden xs:inline">Live</span>
                </div>
                <div className="flex items-center gap-1 sm:gap-2 badge-neutral text-[10px] sm:text-mono-sm">
                  <Brain className="w-3 h-3 sm:w-4 sm:h-4" />
                  <span>{suggestions.model?.split('-')[0]?.toUpperCase()}</span>
                </div>
              </div>
            </div>

            <div className="space-y-2 sm:space-y-3">
              {suggestions.suggestions.map((item, index) => (
                <div 
                  key={index}
                  className="bg-secondary/50 rounded-lg hover:bg-secondary transition-colors"
                  data-testid={`suggestion-item-${index}`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between p-2.5 sm:p-3 gap-2 sm:gap-0">
                    <div className="flex items-center gap-2 sm:gap-3 flex-1 min-w-0">
                      <span className="text-mono-sm text-muted-foreground w-5 sm:w-6 text-center">#{index + 1}</span>
                      <ScoreBadge value={item.score_market} label="MARCHÉ" />
                      <ScoreBadge value={item.score_technical} label="TECH." />
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-1.5 sm:gap-2 flex-wrap">
                          <span className="text-body-sm sm:text-body font-semibold">{item.ticker}</span>
                          <span className="text-caption sm:text-body-sm text-muted-foreground truncate max-w-[100px] sm:max-w-none">{item.name}</span>
                        </div>
                        <div className="flex items-center gap-2 sm:gap-3 mt-0.5 sm:mt-1">
                          <span className={`${getBadgeClass(item.recommendation)} text-[10px] sm:text-mono-sm`}>
                            {getRecommendationIcon(item.recommendation)}
                            {item.recommendation?.replace('_', ' ')}
                          </span>
                          <span className={`text-[10px] sm:text-mono-sm ${getConfidenceColor(item.confidence)}`}>
                            {item.confidence}
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 justify-end sm:ml-4">
                      {item.technical && (
                        <Button 
                          variant="ghost" 
                          size="icon" 
                          className="w-7 h-7 sm:w-8 sm:h-8" 
                          onClick={() => setExpandedIndex(expandedIndex === index ? null : index)}
                          title="Voir l'analyse technique"
                        >
                          {expandedIndex === index ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                        </Button>
                      )}
                      <Button variant="ghost" size="icon" className="w-7 h-7 sm:w-8 sm:h-8" onClick={() => setChartSymbol(item.ticker)} title="Voir le graphique">
                        <LineChart className="w-4 h-4" />
                      </Button>
                      <Button variant="ghost" size="sm" className="h-7 sm:h-8 text-caption sm:text-body-sm px-2 sm:px-3" onClick={() => navigate(`/dashboard?ticker=${item.ticker}`)}>
                        <Search className="w-3 h-3 sm:w-4 sm:h-4 sm:mr-1" /> <span className="hidden sm:inline">Analyser</span>
                      </Button>
                      <Button variant="ghost" size="icon" className="w-7 h-7 sm:w-8 sm:h-8" onClick={() => addToWatchlist(item.ticker)}>
                        <Star className="w-4 h-4 text-yellow-400" />
                      </Button>
                    </div>
                  </div>
                  <p className="text-body-sm text-muted-foreground px-3 pb-3 ml-9">{item.reason}</p>
                  {expandedIndex === index && item.technical && (
                    <div className="px-3 pb-3">
                      <TechnicalMiniPanel tech={item.technical} />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {chartSymbol && <StockChartPopup symbol={chartSymbol} onClose={() => setChartSymbol(null)} />}
    </div>
  );
};

export default Suggestions;

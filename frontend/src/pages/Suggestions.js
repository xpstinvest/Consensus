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
  Zap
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
          model: model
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

  const getRecommendationColor = (rec) => {
    const colors = {
      'ACHETER_FORT': 'text-green-400 bg-green-400/10 border-green-400/30',
      'ACHETER': 'text-green-400 bg-green-400/10 border-green-400/30',
      'CONSERVER': 'text-yellow-400 bg-yellow-400/10 border-yellow-400/30',
      'VENDRE': 'text-red-400 bg-red-400/10 border-red-400/30',
      'VENDRE_FORT': 'text-red-400 bg-red-400/10 border-red-400/30'
    };
    return colors[rec] || 'text-muted-foreground bg-muted border-border';
  };

  const getRecommendationIcon = (rec) => {
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-4 h-4" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-4 h-4" />;
    return <Minus className="w-4 h-4" />;
  };

  const getConfidenceColor = (conf) => {
    const colors = {
      'ELEVE': 'text-green-400',
      'MOYEN': 'text-yellow-400',
      'FAIBLE': 'text-red-400'
    };
    return colors[conf] || 'text-muted-foreground';
  };

  // Pill button component with tech style
  const PillButton = ({ selected, onClick, children }) => (
    <button
      type="button"
      onClick={onClick}
      className={`px-5 py-2.5 rounded-lg border transition-all duration-200 text-sm font-mono tracking-wide ${
        selected
          ? 'bg-primary/20 text-primary border-primary/50 glow-primary'
          : 'bg-card/30 border-border/50 text-muted-foreground hover:border-primary/30 hover:text-foreground'
      }`}
    >
      {children}
    </button>
  );

  if (authLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="suggestions-page">
      {/* Background pattern */}
      <div className="fixed inset-0 grid-pattern opacity-30 pointer-events-none" />
      
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-primary/20 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-primary" />
            </div>
            <span className="font-heading font-bold text-lg">
              Consensus<span className="text-primary">AI</span>
            </span>
          </div>

          <nav className="flex items-center gap-1">
            <Link to="/dashboard">
              <Button variant="ghost" size="sm" className="gap-2 text-muted-foreground hover:text-foreground">
                <FileSearch className="w-4 h-4" />
                <span className="hidden sm:inline">Recherche titre</span>
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="gap-2 bg-primary/10 border border-primary/20 text-primary">
              <ListOrdered className="w-4 h-4" />
              <span className="hidden sm:inline">Liste de titres</span>
            </Button>
          </nav>

          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              className="text-muted-foreground hover:text-foreground"
              data-testid="theme-toggle"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>

            <div className="flex items-center gap-2 pl-3 border-l border-border/40">
              <div className="w-8 h-8 bg-primary/10 border border-primary/20 rounded-full flex items-center justify-center">
                {user?.picture ? (
                  <img src={user.picture} alt="" className="w-8 h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-sm font-medium hidden md:block">{user?.name}</span>
              <Button
                variant="ghost"
                size="icon"
                onClick={handleLogout}
                className="text-muted-foreground hover:text-foreground"
                data-testid="logout-btn"
              >
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-6 py-8 relative z-10">
        {/* Search Form */}
        <div className="bg-card/50 border border-border/50 rounded-xl p-8 mb-8">
          {/* Titres */}
          <div className="mb-8">
            <label className="block text-xs font-mono uppercase tracking-wider text-muted-foreground mb-4">Titres</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={assetType === 'action'} onClick={() => setAssetType('action')}>
                ACTIONS
              </PillButton>
              <PillButton selected={assetType === 'etf'} onClick={() => setAssetType('etf')}>
                ETFs
              </PillButton>
            </div>
            <div className="border-b border-border/30 mt-6"></div>
          </div>

          {/* Régulation */}
          <div className="mb-8">
            <label className="block text-xs font-mono uppercase tracking-wider text-muted-foreground mb-4">Régulation</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={regulation === 'tout'} onClick={() => setRegulation('tout')}>
                TOUT
              </PillButton>
              <PillButton selected={regulation === 'us'} onClick={() => setRegulation('us')}>
                US
              </PillButton>
              <PillButton selected={regulation === 'eu'} onClick={() => setRegulation('eu')}>
                EU
              </PillButton>
            </div>
            <div className="border-b border-border/30 mt-6"></div>
          </div>

          {/* Horizon */}
          <div className="mb-8">
            <label className="block text-xs font-mono uppercase tracking-wider text-muted-foreground mb-4">Horizon</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={horizon === '1_mois'} onClick={() => setHorizon('1_mois')}>
                1 MOIS
              </PillButton>
              <PillButton selected={horizon === '3_mois'} onClick={() => setHorizon('3_mois')}>
                3 MOIS
              </PillButton>
              <PillButton selected={horizon === '6_mois'} onClick={() => setHorizon('6_mois')}>
                6 MOIS
              </PillButton>
              <PillButton selected={horizon === '1_an'} onClick={() => setHorizon('1_an')}>
                1 AN
              </PillButton>
              <PillButton selected={horizon === '5_ans'} onClick={() => setHorizon('5_ans')}>
                5 ANS
              </PillButton>
              <PillButton selected={horizon === '10_ans'} onClick={() => setHorizon('10_ans')}>
                10 ANS
              </PillButton>
            </div>
            <div className="border-b border-border/30 mt-6"></div>
          </div>

          {/* Moteur IA */}
          <div className="mb-10">
            <label className="block text-xs font-mono uppercase tracking-wider text-muted-foreground mb-4">Moteur IA</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={model === 'gpt-5.2'} onClick={() => setModel('gpt-5.2')}>
                GPT-5.2
              </PillButton>
              <PillButton selected={model === 'gemini-3-flash'} onClick={() => setModel('gemini-3-flash')}>
                GEMINI 3
              </PillButton>
              <PillButton selected={model === 'claude-sonnet-4.5'} onClick={() => setModel('claude-sonnet-4.5')}>
                CLAUDE
              </PillButton>
            </div>
          </div>

          {/* Search Button */}
          <div className="flex justify-center">
            <Button
              onClick={handleSearch}
              disabled={loading}
              className="px-12 py-6 text-base rounded-xl bg-primary hover:bg-primary/90 glow-primary btn-scale"
              data-testid="search-suggestions-btn"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin mr-2" />
                  Génération...
                </>
              ) : (
                <>
                  <Zap className="w-5 h-5 mr-2" />
                  Générer 10 Titres
                </>
              )}
            </Button>
          </div>
        </div>

        {/* Results */}
        {suggestions && (
          <div className="bg-card/50 border border-border/50 rounded-xl p-6" data-testid="suggestions-results">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-primary/10 border border-primary/20 rounded-lg flex items-center justify-center">
                  <ListOrdered className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h2 className="font-heading font-semibold text-lg">
                    {suggestions.suggestions.length} titres recommandés
                  </h2>
                  <p className="text-xs text-muted-foreground font-mono uppercase tracking-wider">
                    {assetType === 'action' ? 'Actions' : 'ETFs'} • {regulation.toUpperCase()} • {horizon.replace('_', ' ')}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono px-3 py-1 bg-muted/30 rounded-lg border border-border/30">
                <Brain className="w-4 h-4" />
                {suggestions.model}
              </div>
            </div>

            <div className="space-y-3">
              {suggestions.suggestions.map((item, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-4 bg-background/30 border border-border/30 rounded-xl hover:border-primary/30 transition-colors stagger-item"
                  data-testid={`suggestion-item-${index}`}
                >
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 flex-wrap">
                      <span className="font-mono text-xs text-muted-foreground w-6">#{index + 1}</span>
                      <span className="font-heading font-bold text-lg">{item.ticker}</span>
                      <span className="text-sm text-muted-foreground truncate">{item.name}</span>
                    </div>
                    <div className="flex items-center gap-3 mt-2 ml-9">
                      <span className={`inline-flex items-center gap-1 text-xs font-mono px-2.5 py-1 rounded-lg border ${getRecommendationColor(item.recommendation)}`}>
                        {getRecommendationIcon(item.recommendation)}
                        {item.recommendation?.replace('_', ' ')}
                      </span>
                      <span className={`text-xs font-mono ${getConfidenceColor(item.confidence)}`}>
                        {item.confidence}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground mt-2 ml-9">{item.reason}</p>
                  </div>
                  <div className="flex items-center gap-1 ml-4">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-9 w-9 hover:bg-primary/10"
                      onClick={() => setChartSymbol(item.ticker)}
                      title="Voir le graphique"
                    >
                      <LineChart className="w-4 h-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="hover:bg-primary/10"
                      onClick={() => navigate(`/dashboard?ticker=${item.ticker}`)}
                    >
                      <Search className="w-4 h-4 mr-1" />
                      Analyser
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-9 w-9 hover:bg-yellow-400/10"
                      onClick={() => addToWatchlist(item.ticker)}
                    >
                      <Star className="w-4 h-4 text-yellow-400" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Stock Chart Popup */}
      {chartSymbol && (
        <StockChartPopup 
          symbol={chartSymbol} 
          onClose={() => setChartSymbol(null)} 
        />
      )}
    </div>
  );
};

export default Suggestions;

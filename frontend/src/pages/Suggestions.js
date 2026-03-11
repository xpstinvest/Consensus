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
  LineChart
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const Suggestions = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  // Form state
  const [assetType, setAssetType] = useState('action');
  const [regulation, setRegulation] = useState('tout');
  const [horizon, setHorizon] = useState('1_an');
  const [model, setModel] = useState('gpt-5.2');
  
  // Results state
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
      'ACHETER_FORT': 'text-green-500 bg-green-500/10',
      'ACHETER': 'text-green-400 bg-green-400/10',
      'CONSERVER': 'text-yellow-500 bg-yellow-500/10',
      'VENDRE': 'text-red-400 bg-red-400/10',
      'VENDRE_FORT': 'text-red-500 bg-red-500/10'
    };
    return colors[rec] || 'text-muted-foreground bg-muted';
  };

  const getRecommendationIcon = (rec) => {
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-4 h-4" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-4 h-4" />;
    return <Minus className="w-4 h-4" />;
  };

  const getConfidenceColor = (conf) => {
    const colors = {
      'ELEVE': 'text-green-500',
      'MOYEN': 'text-yellow-500',
      'FAIBLE': 'text-red-500'
    };
    return colors[conf] || 'text-muted-foreground';
  };

  // Pill button component
  const PillButton = ({ selected, onClick, children }) => (
    <button
      type="button"
      onClick={onClick}
      className={`px-5 py-2.5 rounded-full border transition-all duration-200 text-sm font-medium ${
        selected
          ? 'bg-primary text-primary-foreground border-primary'
          : 'bg-card border-border hover:border-primary/50 text-foreground'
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
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary rounded-md flex items-center justify-center">
              <BarChart3 className="w-6 h-6 text-primary-foreground" />
            </div>
            <span className="font-heading font-bold text-xl">Consensus AI</span>
          </div>

          <nav className="flex items-center gap-2">
            <Link to="/dashboard">
              <Button variant="ghost" size="sm" className="gap-2">
                <FileSearch className="w-4 h-4" />
                Recherche titre
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="gap-2">
              <ListOrdered className="w-4 h-4" />
              Liste de titres
            </Button>
          </nav>

          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              data-testid="theme-toggle"
            >
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>

            <div className="flex items-center gap-3 pl-4 border-l border-border">
              <div className="w-8 h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {user?.picture ? (
                  <img src={user.picture} alt="" className="w-8 h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-sm font-medium hidden sm:block">{user?.name}</span>
              <Button
                variant="ghost"
                size="icon"
                onClick={handleLogout}
                data-testid="logout-btn"
              >
                <LogOut className="w-5 h-5" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-6 py-8">
        {/* Search Form - Design from image */}
        <div className="bg-card border border-border rounded-lg p-8 mb-8">
          {/* Titres */}
          <div className="mb-8">
            <label className="block text-sm font-medium text-muted-foreground mb-4">Titres :</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={assetType === 'action'} onClick={() => setAssetType('action')}>
                Actions
              </PillButton>
              <PillButton selected={assetType === 'etf'} onClick={() => setAssetType('etf')}>
                ETFs
              </PillButton>
            </div>
            <div className="border-b border-border mt-6"></div>
          </div>

          {/* Régulation */}
          <div className="mb-8">
            <label className="block text-sm font-medium text-muted-foreground mb-4">Régulation :</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={regulation === 'tout'} onClick={() => setRegulation('tout')}>
                Tout
              </PillButton>
              <PillButton selected={regulation === 'us'} onClick={() => setRegulation('us')}>
                US
              </PillButton>
              <PillButton selected={regulation === 'eu'} onClick={() => setRegulation('eu')}>
                EU
              </PillButton>
            </div>
            <div className="border-b border-border mt-6"></div>
          </div>

          {/* Horizon */}
          <div className="mb-8">
            <label className="block text-sm font-medium text-muted-foreground mb-4">Horizon :</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={horizon === '1_mois'} onClick={() => setHorizon('1_mois')}>
                1 mois
              </PillButton>
              <PillButton selected={horizon === '3_mois'} onClick={() => setHorizon('3_mois')}>
                3 mois
              </PillButton>
              <PillButton selected={horizon === '6_mois'} onClick={() => setHorizon('6_mois')}>
                6 mois
              </PillButton>
              <PillButton selected={horizon === '1_an'} onClick={() => setHorizon('1_an')}>
                1 an
              </PillButton>
              <PillButton selected={horizon === '5_ans'} onClick={() => setHorizon('5_ans')}>
                5 ans
              </PillButton>
              <PillButton selected={horizon === '10_ans'} onClick={() => setHorizon('10_ans')}>
                10 ans
              </PillButton>
            </div>
            <div className="border-b border-border mt-6"></div>
          </div>

          {/* Moteur IA */}
          <div className="mb-10">
            <label className="block text-sm font-medium text-muted-foreground mb-4">Moteur IA :</label>
            <div className="flex flex-wrap gap-3">
              <PillButton selected={model === 'gpt-5.2'} onClick={() => setModel('gpt-5.2')}>
                GPT-5.2
              </PillButton>
              <PillButton selected={model === 'gemini-3-flash'} onClick={() => setModel('gemini-3-flash')}>
                Gemini 3 Flash
              </PillButton>
              <PillButton selected={model === 'claude-sonnet-4.5'} onClick={() => setModel('claude-sonnet-4.5')}>
                Claude Sonnet
              </PillButton>
            </div>
          </div>

          {/* Search Button */}
          <div className="flex justify-center">
            <Button
              onClick={handleSearch}
              disabled={loading}
              className="px-12 py-6 text-lg rounded-full"
              data-testid="search-suggestions-btn"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin mr-2" />
                  Recherche en cours...
                </>
              ) : (
                'Rechercher'
              )}
            </Button>
          </div>
        </div>

        {/* Results */}
        {suggestions && (
          <div className="bg-card border border-border rounded-lg p-6" data-testid="suggestions-results">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-primary/10 rounded-md flex items-center justify-center">
                  <ListOrdered className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h2 className="font-heading font-bold text-lg">
                    {suggestions.suggestions.length} titres recommandés
                  </h2>
                  <p className="text-sm text-muted-foreground">
                    {assetType === 'action' ? 'Actions' : 'ETFs'} • {regulation.toUpperCase()} • {horizon.replace('_', ' ')}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Brain className="w-4 h-4" />
                {suggestions.model}
              </div>
            </div>

            <div className="space-y-3">
              {suggestions.suggestions.map((item, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-4 bg-muted/30 rounded-lg hover:bg-muted/50 transition-colors"
                  data-testid={`suggestion-item-${index}`}
                >
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 flex-wrap">
                      <span className="font-mono text-sm text-muted-foreground w-6">#{index + 1}</span>
                      <span className="font-heading font-bold text-lg">{item.ticker}</span>
                      <span className="text-sm text-muted-foreground">{item.name}</span>
                    </div>
                    <div className="flex items-center gap-3 mt-2 ml-9">
                      <span className={`inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded-full ${getRecommendationColor(item.recommendation)}`}>
                        {getRecommendationIcon(item.recommendation)}
                        {item.recommendation?.replace('_', ' ')}
                      </span>
                      <span className={`text-xs font-medium ${getConfidenceColor(item.confidence)}`}>
                        Confiance: {item.confidence}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground mt-2 ml-9">{item.reason}</p>
                  </div>
                  <div className="flex items-center gap-2 ml-4">
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => setChartSymbol(item.ticker)}
                      title="Voir le graphique"
                    >
                      <LineChart className="w-4 h-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => navigate(`/dashboard?ticker=${item.ticker}`)}
                    >
                      <Search className="w-4 h-4 mr-1" />
                      Analyser
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => addToWatchlist(item.ticker)}
                    >
                      <Star className="w-4 h-4" />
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

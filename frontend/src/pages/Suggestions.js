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
  Globe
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
        <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-primary/15 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-4 h-4 text-primary" />
            </div>
            <span className="text-h3">Consensus<span className="text-primary">AI</span></span>
          </div>

          <nav className="flex items-center gap-1">
            <Link to="/dashboard">
              <Button variant="ghost" size="sm" className="h-9 px-4 text-muted-foreground text-body-sm">
                <FileSearch className="w-4 h-4 mr-2" /> Recherche
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="h-9 px-4 bg-primary/10 border border-primary/20 text-primary text-body-sm">
              <ListOrdered className="w-4 h-4 mr-2" /> Liste
            </Button>
          </nav>

          <div className="flex items-center gap-3">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-9 h-9" data-testid="theme-toggle">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            <div className="flex items-center gap-2 pl-3 border-l border-border">
              <div className="w-8 h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {user?.picture ? (
                  <img src={user.picture} alt="" className="w-8 h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-body-sm hidden md:block">{user?.name}</span>
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-9 h-9" data-testid="logout-btn">
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-8 relative z-10">
        {/* Search Form */}
        <div className="card-base p-6 mb-6">
          <div className="section-header">
            <div className="section-icon"><ListOrdered className="w-5 h-5 text-primary" /></div>
            <div>
              <h2 className="section-title">Top Consensus Acheteur</h2>
              <p className="section-subtitle">Trouvez les 10 titres avec le plus fort consensus à l'achat</p>
            </div>
          </div>

          {/* Titres */}
          <div className="mb-6">
            <label className="text-label text-muted-foreground block mb-3">TITRES</label>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => setAssetType('action')} className={assetType === 'action' ? 'pill-active' : 'pill-default'}>ACTIONS</button>
              <button onClick={() => setAssetType('etf')} className={assetType === 'etf' ? 'pill-active' : 'pill-default'}>ETFs</button>
            </div>
          </div>

          {/* Régulation */}
          <div className="mb-6">
            <label className="text-label text-muted-foreground block mb-3">RÉGULATION</label>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => setRegulation('tout')} className={regulation === 'tout' ? 'pill-active' : 'pill-default'}>TOUT</button>
              <button onClick={() => setRegulation('us')} className={regulation === 'us' ? 'pill-active' : 'pill-default'}>US</button>
              <button onClick={() => setRegulation('eu')} className={regulation === 'eu' ? 'pill-active' : 'pill-default'}>EU</button>
            </div>
          </div>

          {/* Horizon */}
          <div className="mb-6">
            <label className="text-label text-muted-foreground block mb-3">HORIZON</label>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => setHorizon('1_mois')} className={horizon === '1_mois' ? 'pill-active' : 'pill-default'}>1 MOIS</button>
              <button onClick={() => setHorizon('3_mois')} className={horizon === '3_mois' ? 'pill-active' : 'pill-default'}>3 MOIS</button>
              <button onClick={() => setHorizon('6_mois')} className={horizon === '6_mois' ? 'pill-active' : 'pill-default'}>6 MOIS</button>
              <button onClick={() => setHorizon('1_an')} className={horizon === '1_an' ? 'pill-active' : 'pill-default'}>1 AN</button>
              <button onClick={() => setHorizon('5_ans')} className={horizon === '5_ans' ? 'pill-active' : 'pill-default'}>5 ANS</button>
              <button onClick={() => setHorizon('10_ans')} className={horizon === '10_ans' ? 'pill-active' : 'pill-default'}>10 ANS</button>
            </div>
          </div>

          {/* Moteur IA */}
          <div className="mb-8">
            <label className="text-label text-muted-foreground block mb-3">MOTEUR IA</label>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => setModel('gpt-5.2')} className={model === 'gpt-5.2' ? 'pill-active' : 'pill-default'}>GPT-5.2</button>
              <button onClick={() => setModel('gemini-3-flash')} className={model === 'gemini-3-flash' ? 'pill-active' : 'pill-default'}>GEMINI 3</button>
              <button onClick={() => setModel('claude-sonnet-4.5')} className={model === 'claude-sonnet-4.5' ? 'pill-active' : 'pill-default'}>CLAUDE</button>
            </div>
          </div>

          {/* Search Button */}
          <Button
            onClick={handleSearch}
            disabled={loading}
            className="w-full h-11 bg-primary hover:bg-primary/90 glow"
            data-testid="search-suggestions-btn"
          >
            {loading ? (
              <><Loader2 className="w-5 h-5 animate-spin mr-2" /> Génération...</>
            ) : (
              <><Zap className="w-5 h-5 mr-2" /> Trouver le Top 10</>
            )}
          </Button>
        </div>

        {/* Results */}
        {suggestions && (
          <div className="card-base p-6" data-testid="suggestions-results">
            <div className="section-header">
              <div className="section-icon"><ListOrdered className="w-5 h-5 text-primary" /></div>
              <div>
                <h2 className="section-title">{suggestions.suggestions.length} titres recommandés</h2>
                <p className="section-subtitle">
                  {assetType === 'action' ? 'Actions' : 'ETFs'} • {regulation.toUpperCase()} • {horizon.replace('_', ' ')}
                </p>
              </div>
              <div className="ml-auto flex items-center gap-3">
                <div className="flex items-center gap-1.5 text-green-400 text-mono-sm">
                  <Globe className="w-4 h-4" /> Données en direct
                </div>
                <div className="flex items-center gap-2 badge-neutral">
                  <Brain className="w-4 h-4" />
                  <span className="text-mono-sm">{suggestions.model}</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              {suggestions.suggestions.map((item, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg hover:bg-secondary transition-colors"
                  data-testid={`suggestion-item-${index}`}
                >
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 flex-wrap">
                      <span className="text-mono-sm text-muted-foreground w-6">#{index + 1}</span>
                      {item.score != null && (
                        <span className={`inline-flex items-center justify-center w-8 h-8 rounded-lg border text-sm font-bold ${
                          item.score >= 8 ? 'text-green-400 border-green-400/30 bg-green-400/10' :
                          item.score >= 5 ? 'text-yellow-400 border-yellow-400/30 bg-yellow-400/10' :
                          'text-red-400 border-red-400/30 bg-red-400/10'
                        }`}>{item.score}</span>
                      )}
                      <span className="text-body font-semibold">{item.ticker}</span>
                      <span className="text-body-sm text-muted-foreground truncate">{item.name}</span>
                    </div>
                    <div className="flex items-center gap-3 mt-1.5 ml-9">
                      <span className={getBadgeClass(item.recommendation)}>
                        {getRecommendationIcon(item.recommendation)}
                        {item.recommendation?.replace('_', ' ')}
                      </span>
                      <span className={`text-mono-sm ${getConfidenceColor(item.confidence)}`}>
                        {item.confidence}
                      </span>
                    </div>
                    <p className="text-body-sm text-muted-foreground mt-1.5 ml-9">{item.reason}</p>
                  </div>
                  <div className="flex items-center gap-1 ml-4">
                    <Button variant="ghost" size="icon" className="w-8 h-8" onClick={() => setChartSymbol(item.ticker)} title="Voir le graphique">
                      <LineChart className="w-4 h-4" />
                    </Button>
                    <Button variant="ghost" size="sm" className="h-8 text-body-sm" onClick={() => navigate(`/dashboard?ticker=${item.ticker}`)}>
                      <Search className="w-4 h-4 mr-1" /> Analyser
                    </Button>
                    <Button variant="ghost" size="icon" className="w-8 h-8" onClick={() => addToWatchlist(item.ticker)}>
                      <Star className="w-4 h-4 text-yellow-400" />
                    </Button>
                  </div>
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

import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link, useSearchParams } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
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
  History,
  Loader2,
  TrendingUp,
  TrendingDown,
  Minus,
  Clock,
  Brain,
  Sparkles,
  ChevronRight,
  Trash2,
  ExternalLink,
  User,
  Star,
  RefreshCw,
  ListOrdered,
  FileSearch,
  LineChart,
  Zap,
  Activity
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const Dashboard = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [ticker, setTicker] = useState(searchParams.get('ticker') || '');
  const [assetType, setAssetType] = useState('action');
  const [timeframe, setTimeframe] = useState('moyen_terme');
  const [model, setModel] = useState('gpt-5.2');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [watchlist, setWatchlist] = useState([]);
  const [watchlistLoading, setWatchlistLoading] = useState(false);
  const [refreshingId, setRefreshingId] = useState(null);
  const [chartSymbol, setChartSymbol] = useState(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated && !location.state?.user) {
      navigate('/login');
    }
  }, [authLoading, isAuthenticated, navigate, location.state]);

  useEffect(() => {
    if (isAuthenticated || location.state?.user) {
      loadHistory();
      loadWatchlist();
    }
  }, [isAuthenticated, location.state]);

  useEffect(() => {
    const tickerFromUrl = searchParams.get('ticker');
    if (tickerFromUrl && isAuthenticated) {
      setTicker(tickerFromUrl);
    }
  }, [searchParams, isAuthenticated]);

  const getAuthHeaders = () => {
    if (token) {
      return { Authorization: `Bearer ${token}` };
    }
    return {};
  };

  const loadHistory = async () => {
    setHistoryLoading(true);
    try {
      const response = await axios.get(`${API}/consensus/history`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setHistory(response.data);
    } catch (error) {
      console.error('Error loading history:', error);
    } finally {
      setHistoryLoading(false);
    }
  };

  const loadWatchlist = async () => {
    setWatchlistLoading(true);
    try {
      const response = await axios.get(`${API}/consensus/watchlist`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setWatchlist(response.data);
    } catch (error) {
      console.error('Error loading watchlist:', error);
    } finally {
      setWatchlistLoading(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!ticker.trim()) {
      toast.error('Veuillez entrer un ticker ou nom de titre');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post(
        `${API}/consensus/search`,
        {
          ticker: ticker.trim(),
          asset_type: assetType,
          timeframe: timeframe,
          model: model
        },
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      
      setResult(response.data);
      loadHistory();
      toast.success('Analyse générée avec succès !');
    } catch (error) {
      console.error('Search error:', error);
      toast.error(error.response?.data?.detail || 'Erreur lors de la recherche');
    } finally {
      setLoading(false);
    }
  };

  const addToWatchlist = async () => {
    if (!ticker.trim()) {
      toast.error('Veuillez entrer un ticker');
      return;
    }

    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        {
          ticker: ticker.trim(),
          asset_type: assetType,
          timeframe: timeframe
        },
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      toast.success('Ajouté à la watchlist !');
      loadWatchlist();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur');
    }
  };

  const removeFromWatchlist = async (watchlistId) => {
    try {
      await axios.delete(`${API}/consensus/watchlist/${watchlistId}`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setWatchlist(watchlist.filter(w => w.id !== watchlistId));
      toast.success('Retiré de la watchlist');
    } catch (error) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const refreshWatchlistItem = async (watchlistId) => {
    setRefreshingId(watchlistId);
    try {
      const response = await axios.post(
        `${API}/consensus/watchlist/${watchlistId}/refresh?model=${model}`,
        {},
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      setResult(response.data);
      loadWatchlist();
      loadHistory();
      toast.success('Consensus mis à jour !');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur');
    } finally {
      setRefreshingId(null);
    }
  };

  const handleDeleteHistory = async (searchId) => {
    try {
      await axios.delete(`${API}/consensus/search/${searchId}`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setHistory(history.filter(h => h.id !== searchId));
      toast.success('Recherche supprimée');
    } catch (error) {
      toast.error('Erreur lors de la suppression');
    }
  };

  const loadSearchDetail = async (searchId) => {
    try {
      const response = await axios.get(`${API}/consensus/search/${searchId}`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setResult(response.data);
      setShowHistory(false);
    } catch (error) {
      toast.error('Erreur lors du chargement');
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
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-5 h-5" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-5 h-5" />;
    return <Minus className="w-5 h-5" />;
  };

  const getConfidenceColor = (conf) => {
    const colors = {
      'ELEVE': 'text-green-400',
      'MOYEN': 'text-yellow-400',
      'FAIBLE': 'text-red-400'
    };
    return colors[conf] || 'text-muted-foreground';
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const assetTypeLabels = {
    action: 'Action',
    etf: 'ETF',
    crypto: 'Crypto',
    obligation: 'Obligation'
  };

  const timeframeLabels = {
    court_terme: 'Court terme',
    moyen_terme: 'Moyen terme',
    long_terme: 'Long terme'
  };

  const currentUser = user || location.state?.user;

  if (authLoading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="dashboard-page">
      {/* Background pattern */}
      <div className="fixed inset-0 grid-pattern opacity-30 pointer-events-none" />
      
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-full mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-primary/20 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-primary" />
            </div>
            <span className="font-heading font-bold text-lg">
              Consensus<span className="text-primary">AI</span>
            </span>
          </div>

          <nav className="flex items-center gap-1">
            <Button variant="secondary" size="sm" className="gap-2 bg-primary/10 border border-primary/20 text-primary">
              <FileSearch className="w-4 h-4" />
              <span className="hidden sm:inline">Recherche titre</span>
            </Button>
            <Link to="/suggestions">
              <Button variant="ghost" size="sm" className="gap-2 text-muted-foreground hover:text-foreground">
                <ListOrdered className="w-4 h-4" />
                <span className="hidden sm:inline">Liste de titres</span>
              </Button>
            </Link>
          </nav>

          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowHistory(!showHistory)}
              className="gap-2 text-muted-foreground hover:text-foreground"
              data-testid="history-toggle"
            >
              <History className="w-4 h-4" />
              <span className="hidden sm:inline">Historique</span>
            </Button>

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
                {currentUser?.picture ? (
                  <img src={currentUser.picture} alt="" className="w-8 h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-sm font-medium hidden md:block">{currentUser?.name}</span>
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

      <div className="max-w-7xl mx-auto px-6 py-8 relative z-10">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Search Form */}
            <div className="bg-card/50 border border-border/50 rounded-xl p-6">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 bg-primary/10 border border-primary/20 rounded-lg flex items-center justify-center">
                  <Search className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h2 className="font-heading font-semibold text-lg">Recherche par Titre</h2>
                  <p className="text-sm text-muted-foreground">Analysez un titre financier précis</p>
                </div>
              </div>

              <form onSubmit={handleSearch} className="space-y-5">
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-muted-foreground">Ticker / Nom</Label>
                    <Input
                      placeholder="AAPL, Bitcoin, MSCI World..."
                      value={ticker}
                      onChange={(e) => setTicker(e.target.value)}
                      className="h-11 bg-background/50 border-border/50 focus:border-primary/50"
                      data-testid="ticker-input"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-muted-foreground">Type d'actif</Label>
                    <Select value={assetType} onValueChange={setAssetType}>
                      <SelectTrigger className="h-11 bg-background/50 border-border/50" data-testid="asset-type-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="action">Action</SelectItem>
                        <SelectItem value="etf">ETF</SelectItem>
                        <SelectItem value="crypto">Cryptomonnaie</SelectItem>
                        <SelectItem value="obligation">Obligation</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-muted-foreground">Horizon</Label>
                    <Select value={timeframe} onValueChange={setTimeframe}>
                      <SelectTrigger className="h-11 bg-background/50 border-border/50" data-testid="timeframe-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="court_terme">Court terme (1-3 mois)</SelectItem>
                        <SelectItem value="moyen_terme">Moyen terme (6-12 mois)</SelectItem>
                        <SelectItem value="long_terme">Long terme (2-5 ans)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-sm font-medium text-muted-foreground">Modèle IA</Label>
                    <Select value={model} onValueChange={setModel}>
                      <SelectTrigger className="h-11 bg-background/50 border-border/50" data-testid="model-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="gpt-5.2">GPT-5.2</SelectItem>
                        <SelectItem value="gemini-3-flash">Gemini 3 Flash</SelectItem>
                        <SelectItem value="claude-sonnet-4.5">Claude Sonnet 4.5</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="flex gap-3">
                  <Button
                    type="submit"
                    className="flex-1 h-12 btn-scale bg-primary hover:bg-primary/90 glow-primary"
                    disabled={loading}
                    data-testid="search-btn"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="w-5 h-5 animate-spin mr-2" />
                        Analyse en cours...
                      </>
                    ) : (
                      <>
                        <Zap className="w-5 h-5 mr-2" />
                        Analyser
                      </>
                    )}
                  </Button>

                  <Button
                    type="button"
                    variant="outline"
                    className="h-12 border-border/50 hover:border-yellow-400/50 hover:bg-yellow-400/5"
                    onClick={addToWatchlist}
                    disabled={!ticker.trim()}
                    data-testid="add-watchlist-btn"
                  >
                    <Star className="w-5 h-5 text-yellow-400" />
                  </Button>
                </div>
              </form>
            </div>

            {/* Watchlist Section */}
            {watchlist.length > 0 && (
              <div className="bg-card/50 border border-border/50 rounded-xl p-6" data-testid="watchlist-section">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-yellow-400/10 border border-yellow-400/20 rounded-lg flex items-center justify-center">
                      <Star className="w-5 h-5 text-yellow-400" />
                    </div>
                    <div>
                      <h2 className="font-heading font-semibold">Ma Watchlist</h2>
                      <p className="text-xs text-muted-foreground font-mono">{watchlist.length} TITRE{watchlist.length > 1 ? 'S' : ''}</p>
                    </div>
                  </div>
                </div>

                <div className="grid gap-2">
                  {watchlist.map((item) => (
                    <div 
                      key={item.id}
                      className="flex items-center justify-between p-3 bg-background/30 border border-border/30 rounded-lg hover:border-primary/30 transition-colors"
                      data-testid={`watchlist-item-${item.id}`}
                    >
                      <div className="flex-1">
                        <div className="flex items-center gap-3">
                          <span className="font-heading font-bold">{item.ticker}</span>
                          {item.last_recommendation && (
                            <span className={`text-xs font-mono px-2 py-0.5 rounded border ${getRecommendationColor(item.last_recommendation)}`}>
                              {item.last_recommendation?.replace('_', ' ')}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground font-mono">
                          <span>{assetTypeLabels[item.asset_type]}</span>
                          {item.last_updated && (
                            <>
                              <span>•</span>
                              <span>{formatDate(item.last_updated)}</span>
                            </>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-1">
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8 hover:bg-primary/10"
                          onClick={() => setChartSymbol(item.ticker)}
                        >
                          <LineChart className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8 hover:bg-primary/10"
                          onClick={() => refreshWatchlistItem(item.id)}
                          disabled={refreshingId === item.id}
                        >
                          <RefreshCw className={`w-4 h-4 ${refreshingId === item.id ? 'animate-spin' : ''}`} />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8 hover:bg-red-400/10"
                          onClick={() => removeFromWatchlist(item.id)}
                        >
                          <Trash2 className="w-4 h-4 text-red-400" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Results */}
            {result && (
              <div className="bg-card/50 border border-border/50 rounded-xl p-6 space-y-6" data-testid="result-card">
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-mono text-xs uppercase tracking-wider text-muted-foreground px-2 py-0.5 bg-muted/30 rounded">
                        {assetTypeLabels[result.asset_type]}
                      </span>
                      <span className="font-mono text-xs uppercase tracking-wider text-muted-foreground px-2 py-0.5 bg-muted/30 rounded">
                        {timeframeLabels[result.timeframe]}
                      </span>
                    </div>
                    <h3 className="font-heading font-bold text-2xl">{result.ticker}</h3>
                  </div>
                  
                  <div className="flex items-center gap-3">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setChartSymbol(result.ticker)}
                      className="gap-2 border-border/50 hover:border-primary/50"
                      data-testid="view-chart-btn"
                    >
                      <LineChart className="w-4 h-4" />
                      Graphique
                    </Button>
                    <div className={`flex items-center gap-2 px-4 py-2 rounded-lg border ${getRecommendationColor(result.recommendation)}`}>
                      {getRecommendationIcon(result.recommendation)}
                      <span className="font-bold font-mono text-sm">{result.recommendation?.replace('_', ' ')}</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-6 text-sm">
                  <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-muted-foreground" />
                    <span className="text-muted-foreground">Confiance:</span>
                    <span className={`font-bold font-mono ${getConfidenceColor(result.confidence)}`}>
                      {result.confidence}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Brain className="w-4 h-4 text-muted-foreground" />
                    <span className="text-muted-foreground font-mono text-xs">{result.model}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-muted-foreground" />
                    <span className="text-muted-foreground font-mono text-xs">{formatDate(result.created_at)}</span>
                  </div>
                </div>

                <div className="bg-background/30 border border-border/30 rounded-lg p-4">
                  <h4 className="font-heading font-semibold mb-3 flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-primary" />
                    Analyse du Consensus
                  </h4>
                  <p className="text-sm leading-relaxed whitespace-pre-wrap text-muted-foreground">{result.consensus}</p>
                </div>

                {result.key_points?.length > 0 && (
                  <div>
                    <h4 className="font-heading font-semibold mb-3">Points Clés</h4>
                    <ul className="space-y-2">
                      {result.key_points.map((point, index) => (
                        <li key={index} className="flex items-start gap-3">
                          <ChevronRight className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm text-muted-foreground">{point}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.sources?.length > 0 && (
                  <div>
                    <h4 className="font-heading font-semibold mb-3">Sources</h4>
                    <div className="flex flex-wrap gap-2">
                      {result.sources.map((source, index) => (
                        <span 
                          key={index}
                          className="inline-flex items-center gap-1 px-3 py-1 bg-muted/30 border border-border/30 rounded-full text-xs font-mono"
                        >
                          <ExternalLink className="w-3 h-3" />
                          {source}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Sidebar - History */}
          <div className={`${showHistory ? 'block' : 'hidden lg:block'}`}>
            <div className="bg-card/50 border border-border/50 rounded-xl p-5 sticky top-20">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-heading font-semibold">Historique</h3>
                <span className="text-xs text-muted-foreground font-mono px-2 py-0.5 bg-muted/30 rounded">
                  {history.length}
                </span>
              </div>

              {historyLoading ? (
                <div className="flex justify-center py-8">
                  <Loader2 className="w-6 h-6 animate-spin text-primary" />
                </div>
              ) : history.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-8 font-mono">
                  Aucune recherche
                </p>
              ) : (
                <div className="space-y-2 max-h-[60vh] overflow-y-auto">
                  {history.map((item) => (
                    <div 
                      key={item.id}
                      className="group p-3 bg-background/30 border border-border/30 rounded-lg hover:border-primary/30 transition-colors cursor-pointer"
                      onClick={() => loadSearchDetail(item.id)}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <div className="font-mono font-bold text-sm">{item.ticker}</div>
                          <div className="flex items-center gap-2 mt-1">
                            <span className="text-xs text-muted-foreground font-mono">
                              {assetTypeLabels[item.asset_type]}
                            </span>
                            <span className={`text-xs font-mono ${getRecommendationColor(item.recommendation).split(' ')[0]}`}>
                              {item.recommendation?.replace('_', ' ')}
                            </span>
                          </div>
                          <div className="text-xs text-muted-foreground mt-1 font-mono">
                            {formatDate(item.created_at)}
                          </div>
                        </div>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="opacity-0 group-hover:opacity-100 transition-opacity h-7 w-7"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteHistory(item.id);
                          }}
                        >
                          <Trash2 className="w-3 h-3 text-red-400" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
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

export default Dashboard;

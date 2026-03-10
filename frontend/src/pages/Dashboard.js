import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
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
  Plus,
  Eye,
  ListOrdered,
  Lightbulb
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const Dashboard = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [ticker, setTicker] = useState('');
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
  const [activeTab, setActiveTab] = useState('search'); // 'search' | 'watchlist'
  const [suggestions, setSuggestions] = useState(null);
  const [suggestionsLoading, setSuggestionsLoading] = useState(false);

  // Check authentication
  useEffect(() => {
    if (!authLoading && !isAuthenticated && !location.state?.user) {
      navigate('/login');
    }
  }, [authLoading, isAuthenticated, navigate, location.state]);

  // Load history on mount
  useEffect(() => {
    if (isAuthenticated || location.state?.user) {
      loadHistory();
      loadWatchlist();
    }
  }, [isAuthenticated, location.state]);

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

  const generateSuggestions = async () => {
    setSuggestionsLoading(true);
    setSuggestions(null);
    
    try {
      const response = await axios.post(
        `${API}/consensus/suggestions`,
        {
          asset_type: assetType,
          timeframe: timeframe,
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
      setSuggestionsLoading(false);
    }
  };

  const addSuggestionToWatchlist = async (suggestion) => {
    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        {
          ticker: suggestion.ticker,
          asset_type: assetType,
          timeframe: timeframe
        },
        {
          headers: getAuthHeaders(),
          withCredentials: true
        }
      );
      toast.success(`${suggestion.ticker} ajouté à la watchlist !`);
      loadWatchlist();
    } catch (error) {
      if (error.response?.status === 400) {
        toast.error('Déjà dans la watchlist');
      } else {
        toast.error('Erreur');
      }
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
      'ACHETER_FORT': 'text-green-500 bg-green-500/10',
      'ACHETER': 'text-green-400 bg-green-400/10',
      'CONSERVER': 'text-yellow-500 bg-yellow-500/10',
      'VENDRE': 'text-red-400 bg-red-400/10',
      'VENDRE_FORT': 'text-red-500 bg-red-500/10'
    };
    return colors[rec] || 'text-muted-foreground bg-muted';
  };

  const getRecommendationIcon = (rec) => {
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-5 h-5" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-5 h-5" />;
    return <Minus className="w-5 h-5" />;
  };

  const getConfidenceColor = (conf) => {
    const colors = {
      'ELEVE': 'text-green-500',
      'MOYEN': 'text-yellow-500',
      'FAIBLE': 'text-red-500'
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
    <div className="min-h-screen bg-background noise-overlay" data-testid="dashboard-page">
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-full mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary rounded-md flex items-center justify-center">
              <BarChart3 className="w-6 h-6 text-primary-foreground" />
            </div>
            <span className="font-heading font-bold text-xl">Consensus AI</span>
          </div>

          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowHistory(!showHistory)}
              className="gap-2"
              data-testid="history-toggle"
            >
              <History className="w-4 h-4" />
              Historique
            </Button>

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
                {currentUser?.picture ? (
                  <img src={currentUser.picture} alt="" className="w-8 h-8 rounded-full" />
                ) : (
                  <User className="w-4 h-4 text-primary" />
                )}
              </div>
              <span className="text-sm font-medium hidden sm:block">{currentUser?.name}</span>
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

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-8">
            {/* Search Form */}
            <div className="bg-card border border-border rounded-md p-6">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 bg-primary/10 rounded-md flex items-center justify-center">
                  <Search className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h2 className="font-heading font-bold text-lg">Recherche de Consensus</h2>
                  <p className="text-sm text-muted-foreground">Analysez n'importe quel titre financier</p>
                </div>
              </div>

              <form onSubmit={handleSearch} className="space-y-6">
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="ticker">Ticker / Nom du titre</Label>
                    <Input
                      id="ticker"
                      placeholder="AAPL, Bitcoin, MSCI World..."
                      value={ticker}
                      onChange={(e) => setTicker(e.target.value)}
                      className="h-11"
                      data-testid="ticker-input"
                    />
                  </div>

                  <div className="space-y-2">
                    <Label>Type d'actif</Label>
                    <Select value={assetType} onValueChange={setAssetType}>
                      <SelectTrigger className="h-11" data-testid="asset-type-select">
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
                    <Label>Horizon d'investissement</Label>
                    <Select value={timeframe} onValueChange={setTimeframe}>
                      <SelectTrigger className="h-11" data-testid="timeframe-select">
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
                    <Label>Modèle IA</Label>
                    <Select value={model} onValueChange={setModel}>
                      <SelectTrigger className="h-11" data-testid="model-select">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="gpt-5.2">GPT-5.2 (OpenAI)</SelectItem>
                        <SelectItem value="gemini-3-flash">Gemini 3 Flash (Google)</SelectItem>
                        <SelectItem value="claude-sonnet-4.5">Claude Sonnet 4.5 (Anthropic)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <Button
                  type="submit"
                  className="w-full h-12 btn-scale"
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
                      <Sparkles className="w-5 h-5 mr-2" />
                      Générer le Consensus
                    </>
                  )}
                </Button>

                <Button
                  type="button"
                  variant="outline"
                  className="w-full h-10"
                  onClick={addToWatchlist}
                  disabled={!ticker.trim()}
                  data-testid="add-watchlist-btn"
                >
                  <Star className="w-4 h-4 mr-2" />
                  Ajouter à la Watchlist
                </Button>

                <div className="relative">
                  <div className="absolute inset-0 flex items-center">
                    <div className="w-full border-t border-border"></div>
                  </div>
                  <div className="relative flex justify-center text-sm">
                    <span className="bg-card px-4 text-muted-foreground">ou</span>
                  </div>
                </div>

                <Button
                  type="button"
                  variant="secondary"
                  className="w-full h-12"
                  onClick={generateSuggestions}
                  disabled={suggestionsLoading}
                  data-testid="generate-suggestions-btn"
                >
                  {suggestionsLoading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin mr-2" />
                      Génération en cours...
                    </>
                  ) : (
                    <>
                      <Lightbulb className="w-5 h-5 mr-2" />
                      Générer 10 Suggestions
                    </>
                  )}
                </Button>
              </form>
            </div>

            {/* Suggestions Results */}
            {suggestions && (
              <div className="bg-card border border-border rounded-md p-6" data-testid="suggestions-section">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-primary/10 rounded-md flex items-center justify-center">
                      <ListOrdered className="w-5 h-5 text-primary" />
                    </div>
                    <div>
                      <h2 className="font-heading font-bold text-lg">Suggestions IA</h2>
                      <p className="text-sm text-muted-foreground">
                        {assetTypeLabels[suggestions.asset_type]} • {timeframeLabels[suggestions.timeframe]}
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
                      className="flex items-center justify-between p-4 bg-muted/30 rounded-md hover:bg-muted/50 transition-colors"
                      data-testid={`suggestion-item-${index}`}
                    >
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-3 flex-wrap">
                          <span className="font-mono text-sm text-muted-foreground">#{index + 1}</span>
                          <span className="font-heading font-bold">{item.ticker}</span>
                          <span className="text-sm text-muted-foreground truncate">{item.name}</span>
                          <span className={`text-xs font-medium px-2 py-1 rounded ${getRecommendationColor(item.recommendation)}`}>
                            {item.recommendation?.replace('_', ' ')}
                          </span>
                          <span className={`text-xs ${getConfidenceColor(item.confidence)}`}>
                            {item.confidence}
                          </span>
                        </div>
                        <p className="text-sm text-muted-foreground mt-2 line-clamp-2">{item.reason}</p>
                      </div>
                      <div className="flex items-center gap-2 ml-4">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => {
                            setTicker(item.ticker);
                            handleSearch({ preventDefault: () => {} });
                          }}
                          data-testid={`analyze-suggestion-${index}`}
                        >
                          <Search className="w-4 h-4 mr-1" />
                          Analyser
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => addSuggestionToWatchlist(item)}
                          data-testid={`add-suggestion-${index}`}
                        >
                          <Star className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Watchlist Section */}
            {watchlist.length > 0 && (
              <div className="bg-card border border-border rounded-md p-6" data-testid="watchlist-section">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-yellow-500/10 rounded-md flex items-center justify-center">
                      <Star className="w-5 h-5 text-yellow-500" />
                    </div>
                    <div>
                      <h2 className="font-heading font-bold text-lg">Ma Watchlist</h2>
                      <p className="text-sm text-muted-foreground">{watchlist.length} titre{watchlist.length > 1 ? 's' : ''} suivi{watchlist.length > 1 ? 's' : ''}</p>
                    </div>
                  </div>
                </div>

                <div className="grid gap-3">
                  {watchlist.map((item) => (
                    <div 
                      key={item.id}
                      className="flex items-center justify-between p-4 bg-muted/30 rounded-md hover:bg-muted/50 transition-colors"
                      data-testid={`watchlist-item-${item.id}`}
                    >
                      <div className="flex-1">
                        <div className="flex items-center gap-3">
                          <span className="font-heading font-bold text-lg">{item.ticker}</span>
                          {item.last_recommendation && (
                            <span className={`text-xs font-medium px-2 py-1 rounded ${getRecommendationColor(item.last_recommendation)}`}>
                              {item.last_recommendation?.replace('_', ' ')}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground">
                          <span>{assetTypeLabels[item.asset_type]}</span>
                          <span>•</span>
                          <span>{timeframeLabels[item.timeframe]}</span>
                          {item.last_updated && (
                            <>
                              <span>•</span>
                              <span>MAJ: {formatDate(item.last_updated)}</span>
                            </>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => refreshWatchlistItem(item.id)}
                          disabled={refreshingId === item.id}
                          data-testid={`refresh-watchlist-${item.id}`}
                        >
                          <RefreshCw className={`w-4 h-4 ${refreshingId === item.id ? 'animate-spin' : ''}`} />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => removeFromWatchlist(item.id)}
                          data-testid={`remove-watchlist-${item.id}`}
                        >
                          <Trash2 className="w-4 h-4 text-destructive" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Results */}
            {result && (
              <div className="bg-card border border-border rounded-md p-6 space-y-6" data-testid="result-card">
                {/* Header */}
                <div className="flex items-start justify-between">
                  <div>
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
                        {assetTypeLabels[result.asset_type]}
                      </span>
                      <span className="text-muted-foreground">•</span>
                      <span className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
                        {timeframeLabels[result.timeframe]}
                      </span>
                    </div>
                    <h3 className="font-heading font-bold text-2xl">{result.ticker}</h3>
                  </div>
                  
                  <div className={`flex items-center gap-2 px-4 py-2 rounded-md ${getRecommendationColor(result.recommendation)}`}>
                    {getRecommendationIcon(result.recommendation)}
                    <span className="font-bold">{result.recommendation?.replace('_', ' ')}</span>
                  </div>
                </div>

                {/* Confidence & Model */}
                <div className="flex items-center gap-6">
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-muted-foreground">Confiance:</span>
                    <span className={`font-bold ${getConfidenceColor(result.confidence)}`}>
                      {result.confidence}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Brain className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm text-muted-foreground">{result.model}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm text-muted-foreground">{formatDate(result.created_at)}</span>
                  </div>
                </div>

                {/* Consensus Text */}
                <div className="bg-muted/30 rounded-md p-4">
                  <h4 className="font-heading font-bold mb-3">Analyse du Consensus</h4>
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">{result.consensus}</p>
                </div>

                {/* Key Points */}
                {result.key_points?.length > 0 && (
                  <div>
                    <h4 className="font-heading font-bold mb-3">Points Clés</h4>
                    <ul className="space-y-2">
                      {result.key_points.map((point, index) => (
                        <li key={index} className="flex items-start gap-3">
                          <ChevronRight className="w-4 h-4 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-sm">{point}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Sources */}
                {result.sources?.length > 0 && (
                  <div>
                    <h4 className="font-heading font-bold mb-3">Sources</h4>
                    <div className="flex flex-wrap gap-2">
                      {result.sources.map((source, index) => (
                        <span 
                          key={index}
                          className="inline-flex items-center gap-1 px-3 py-1 bg-muted rounded-full text-xs"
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
            <div className="bg-card border border-border rounded-md p-6 sticky top-24">
              <div className="flex items-center justify-between mb-6">
                <h3 className="font-heading font-bold">Historique</h3>
                <span className="text-xs text-muted-foreground font-mono">
                  {history.length} recherches
                </span>
              </div>

              {historyLoading ? (
                <div className="flex justify-center py-8">
                  <Loader2 className="w-6 h-6 animate-spin text-primary" />
                </div>
              ) : history.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-8">
                  Aucune recherche récente
                </p>
              ) : (
                <div className="space-y-3 max-h-[60vh] overflow-y-auto">
                  {history.map((item) => (
                    <div 
                      key={item.id}
                      className="group p-3 bg-muted/30 rounded-md hover:bg-muted/50 transition-colors cursor-pointer"
                      onClick={() => loadSearchDetail(item.id)}
                      data-testid={`history-item-${item.id}`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <div className="font-medium truncate">{item.ticker}</div>
                          <div className="flex items-center gap-2 mt-1">
                            <span className="text-xs text-muted-foreground">
                              {assetTypeLabels[item.asset_type]}
                            </span>
                            <span className="text-muted-foreground">•</span>
                            <span className={`text-xs font-medium ${getRecommendationColor(item.recommendation).split(' ')[0]}`}>
                              {item.recommendation?.replace('_', ' ')}
                            </span>
                          </div>
                          <div className="text-xs text-muted-foreground mt-1">
                            {formatDate(item.created_at)}
                          </div>
                        </div>
                        <Button
                          variant="ghost"
                          size="icon"
                          className="opacity-0 group-hover:opacity-100 transition-opacity h-8 w-8"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteHistory(item.id);
                          }}
                          data-testid={`delete-history-${item.id}`}
                        >
                          <Trash2 className="w-4 h-4 text-destructive" />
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
    </div>
  );
};

export default Dashboard;

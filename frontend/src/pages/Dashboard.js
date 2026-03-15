import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link, useSearchParams } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  BarChart3, Sun, Moon, LogOut, Search, History, Loader2, TrendingUp, TrendingDown, Minus,
  Clock, Brain, ChevronRight, Trash2, ExternalLink, User, Star, RefreshCw, ListOrdered,
  FileSearch, LineChart, Zap, Activity, GitCompare, Globe, Database, Layers
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const MODEL_LABELS = {
  'gpt-5.2': 'GPT-5.2',
  'gemini-3-flash': 'Gemini 3',
  'claude-sonnet-4.5': 'Claude'
};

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
  const [refreshingId, setRefreshingId] = useState(null);
  const [chartSymbol, setChartSymbol] = useState(null);
  const [comparing, setComparing] = useState(false);
  const [compareResults, setCompareResults] = useState(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated && !location.state?.user) navigate('/login');
  }, [authLoading, isAuthenticated, navigate, location.state]);

  useEffect(() => {
    if (isAuthenticated || location.state?.user) { loadHistory(); loadWatchlist(); }
  }, [isAuthenticated, location.state]);

  const getAuthHeaders = () => token ? { Authorization: `Bearer ${token}` } : {};

  const loadHistory = async () => {
    setHistoryLoading(true);
    try {
      const res = await axios.get(`${API}/consensus/history`, { headers: getAuthHeaders(), withCredentials: true });
      setHistory(res.data);
    } catch (e) { console.error(e); }
    finally { setHistoryLoading(false); }
  };

  const loadWatchlist = async () => {
    try {
      const res = await axios.get(`${API}/consensus/watchlist`, { headers: getAuthHeaders(), withCredentials: true });
      setWatchlist(res.data);
    } catch (e) { console.error(e); }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!ticker.trim()) { toast.error('Entrez un ticker'); return; }
    setLoading(true); setResult(null); setCompareResults(null);
    try {
      const res = await axios.post(`${API}/consensus/search`, { ticker: ticker.trim(), asset_type: assetType, timeframe, model }, { headers: getAuthHeaders(), withCredentials: true });
      setResult(res.data); loadHistory(); toast.success('Analyse générée');
    } catch (e) { toast.error(e.response?.data?.detail || 'Erreur'); }
    finally { setLoading(false); }
  };

  const handleCompare = async () => {
    if (!ticker.trim()) { toast.error('Entrez un ticker'); return; }
    setComparing(true); setResult(null); setCompareResults(null);
    try {
      const res = await axios.post(`${API}/consensus/compare`, { ticker: ticker.trim(), asset_type: assetType, timeframe }, { headers: getAuthHeaders(), withCredentials: true });
      setCompareResults(res.data); loadHistory(); toast.success('Comparaison générée');
    } catch (e) { toast.error(e.response?.data?.detail || 'Erreur'); }
    finally { setComparing(false); }
  };

  const addToWatchlist = async () => {
    if (!ticker.trim()) return;
    try {
      await axios.post(`${API}/consensus/watchlist`, { ticker: ticker.trim(), asset_type: assetType, timeframe }, { headers: getAuthHeaders(), withCredentials: true });
      toast.success('Ajouté'); loadWatchlist();
    } catch (e) { toast.error(e.response?.data?.detail || 'Erreur'); }
  };

  const removeFromWatchlist = async (id) => {
    try {
      await axios.delete(`${API}/consensus/watchlist/${id}`, { headers: getAuthHeaders(), withCredentials: true });
      setWatchlist(watchlist.filter(w => w.id !== id)); toast.success('Supprimé');
    } catch (e) { toast.error('Erreur'); }
  };

  const refreshWatchlistItem = async (id) => {
    setRefreshingId(id);
    try {
      const res = await axios.post(`${API}/consensus/watchlist/${id}/refresh?model=${model}`, {}, { headers: getAuthHeaders(), withCredentials: true });
      setResult(res.data); loadWatchlist(); loadHistory(); toast.success('Mis à jour');
    } catch (e) { toast.error('Erreur'); }
    finally { setRefreshingId(null); }
  };

  const deleteHistory = async (id) => {
    try {
      await axios.delete(`${API}/consensus/search/${id}`, { headers: getAuthHeaders(), withCredentials: true });
      setHistory(history.filter(h => h.id !== id));
    } catch (e) { toast.error('Erreur'); }
  };

  const loadSearchDetail = async (id) => {
    try {
      const res = await axios.get(`${API}/consensus/search/${id}`, { headers: getAuthHeaders(), withCredentials: true });
      setResult(res.data); setShowHistory(false);
    } catch (e) { toast.error('Erreur'); }
  };

  const handleLogout = async () => { await logout(); navigate('/'); };

  const getBadgeClass = (rec) => {
    if (rec?.includes('ACHETER')) return 'badge-success';
    if (rec?.includes('VENDRE')) return 'badge-danger';
    return 'badge-warning';
  };

  const getIcon = (rec) => {
    if (rec?.includes('ACHETER')) return <TrendingUp className="w-4 h-4" />;
    if (rec?.includes('VENDRE')) return <TrendingDown className="w-4 h-4" />;
    return <Minus className="w-4 h-4" />;
  };

  const getConfColor = (c) => {
    if (c === 'ELEVE') return 'text-green-400';
    if (c === 'FAIBLE') return 'text-red-400';
    return 'text-yellow-400';
  };

  const getScoreColor = (score) => {
    if (score >= 8) return 'text-green-400 border-green-400/30 bg-green-400/10';
    if (score >= 5) return 'text-yellow-400 border-yellow-400/30 bg-yellow-400/10';
    return 'text-red-400 border-red-400/30 bg-red-400/10';
  };

  const ScoreBadge = ({ value, label, size = 'lg' }) => {
    if (value == null) return null;
    const sizeClasses = size === 'lg' 
      ? 'w-12 h-12 sm:w-16 sm:h-16 text-lg sm:text-2xl' 
      : 'w-10 h-10 sm:w-12 sm:h-12 text-base sm:text-lg';
    return (
      <div className={`${sizeClasses} rounded-lg sm:rounded-xl border-2 flex flex-col items-center justify-center ${getScoreColor(value)}`}>
        <span className="font-bold leading-none">{value}</span>
        <span className="text-[7px] sm:text-[9px] uppercase tracking-wider opacity-70">{label}</span>
      </div>
    );
  };

  const formatDate = (d) => new Date(d).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

  const labels = { action: 'Action', etf: 'ETF', crypto: 'Crypto', obligation: 'Obligation' };
  const timeLabels = { court_terme: 'Court terme', moyen_terme: 'Moyen terme', long_terme: 'Long terme' };
  const currentUser = user || location.state?.user;

  if (authLoading) return <div className="min-h-screen bg-background flex items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;

  const TechnicalPanel = ({ tech }) => {
    const priceVsSma = (sma, label) => {
      if (!sma || !tech.current_price) return null;
      const pct = ((tech.current_price - sma) / sma * 100).toFixed(1);
      const above = tech.current_price > sma;
      return (
        <div className="flex items-center justify-between">
          <span className="text-caption sm:text-body-sm text-muted-foreground">{label}</span>
          <div className="flex items-center gap-1 sm:gap-2">
            <span className="text-mono-sm">{sma}</span>
            <span className={`text-mono-sm ${above ? 'text-green-400' : 'text-red-400'}`}>({above ? '+' : ''}{pct}%)</span>
          </div>
        </div>
      );
    };

    const getRsiStatus = (rsi) => {
      if (rsi > 70) return { label: 'SURACHAT', color: 'text-red-400 bg-red-400/10 border-red-400/30' };
      if (rsi < 30) return { label: 'SURVENTE', color: 'text-green-400 bg-green-400/10 border-green-400/30' };
      return { label: 'NEUTRE', color: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/30' };
    };

    const rsiStatus = tech.rsi_14 ? getRsiStatus(tech.rsi_14) : null;
    const macdBullish = tech.macd_histogram > 0;
    const volRatio = tech.volume_avg_20 ? (tech.volume_current / tech.volume_avg_20).toFixed(1) : null;

    return (
      <div className="bg-secondary/30 rounded-lg p-3 sm:p-5 space-y-3 sm:space-y-4" data-testid="technical-panel">
        <h4 className="text-body-sm sm:text-body font-semibold flex items-center gap-2">
          <Activity className="w-4 h-4 text-primary" /> Analyse Technique
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 sm:gap-4">
          <div className="space-y-1.5 sm:space-y-2">
            <span className="text-label text-muted-foreground block">MOYENNES MOBILES</span>
            {priceVsSma(tech.sma_20, 'SMA 20')}
            {priceVsSma(tech.sma_50, 'SMA 50')}
            {priceVsSma(tech.sma_200, 'SMA 200')}
            {priceVsSma(tech.ema_12, 'EMA 12')}
            {priceVsSma(tech.ema_26, 'EMA 26')}
          </div>
          <div className="space-y-2 sm:space-y-3">
            <span className="text-label text-muted-foreground block">OSCILLATEURS</span>
            {tech.rsi_14 != null && (
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">RSI (14)</span>
                  <div className="flex items-center gap-1 sm:gap-2">
                    <span className="text-mono-sm font-semibold">{tech.rsi_14}</span>
                    {rsiStatus && <span className={`text-[9px] sm:text-[10px] px-1 sm:px-1.5 py-0.5 rounded border ${rsiStatus.color}`}>{rsiStatus.label}</span>}
                  </div>
                </div>
                <div className="w-full h-1 sm:h-1.5 bg-secondary rounded-full overflow-hidden">
                  <div className="h-full rounded-full" style={{ width: `${tech.rsi_14}%`, background: tech.rsi_14 > 70 ? '#f87171' : tech.rsi_14 < 30 ? '#4ade80' : '#facc15' }} />
                </div>
              </div>
            )}
            {tech.macd != null && (
              <div className="space-y-1">
                <div className="flex items-center justify-between">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">MACD</span>
                  <span className={`text-mono-sm ${macdBullish ? 'text-green-400' : 'text-red-400'}`}>{tech.macd > 0 ? '+' : ''}{tech.macd}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Signal</span>
                  <span className="text-mono-sm">{tech.macd_signal}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Hist.</span>
                  <span className={`text-mono-sm font-semibold ${macdBullish ? 'text-green-400' : 'text-red-400'}`}>{macdBullish ? '↑' : '↓'} {tech.macd_histogram > 0 ? '+' : ''}{tech.macd_histogram}</span>
                </div>
              </div>
            )}
          </div>
          <div className="space-y-1.5 sm:space-y-2">
            <span className="text-label text-muted-foreground block">NIVEAUX & VOLUME</span>
            {tech.bollinger_upper && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Boll. Haut</span>
                  <span className="text-mono-sm">{tech.bollinger_upper}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-caption sm:text-body-sm text-muted-foreground">Boll. Bas</span>
                  <span className="text-mono-sm">{tech.bollinger_lower}</span>
                </div>
              </>
            )}
            <div className="flex items-center justify-between">
              <span className="text-caption sm:text-body-sm text-muted-foreground">Support</span>
              <span className="text-mono-sm text-green-400">{tech.support}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-caption sm:text-body-sm text-muted-foreground">Résistance</span>
              <span className="text-mono-sm text-red-400">{tech.resistance}</span>
            </div>
            {tech.atr_14 && (
              <div className="flex items-center justify-between">
                <span className="text-caption sm:text-body-sm text-muted-foreground">ATR (14)</span>
                <span className="text-mono-sm">{tech.atr_14}</span>
              </div>
            )}
            {volRatio && (
              <div className="flex items-center justify-between">
                <span className="text-caption sm:text-body-sm text-muted-foreground">Vol. vs Moy.</span>
                <span className={`text-mono-sm font-semibold ${parseFloat(volRatio) > 1.2 ? 'text-green-400' : parseFloat(volRatio) < 0.8 ? 'text-red-400' : 'text-muted-foreground'}`}>{volRatio}x</span>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-background" data-testid="dashboard-page">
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
            <Button variant="secondary" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 bg-primary/10 border border-primary/20 text-primary text-caption sm:text-body-sm">
              <FileSearch className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Recherche</span>
            </Button>
            <Link to="/suggestions">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <ListOrdered className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Liste</span>
              </Button>
            </Link>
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
          </nav>

          <div className="flex items-center gap-1 sm:gap-3">
            <Button variant="ghost" size="sm" onClick={() => setShowHistory(!showHistory)} className="h-8 sm:h-9 px-2 sm:px-3 text-muted-foreground text-caption sm:text-body-sm">
              <History className="w-4 h-4 sm:mr-2" /> <span className="hidden md:inline">Historique</span>
            </Button>
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            <div className="flex items-center gap-1 sm:gap-2 pl-2 sm:pl-3 border-l border-border">
              <div className="w-7 h-7 sm:w-8 sm:h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {currentUser?.picture ? <img src={currentUser.picture} alt="" className="w-7 h-7 sm:w-8 sm:h-8 rounded-full" /> : <User className="w-4 h-4 text-primary" />}
              </div>
              <span className="text-body-sm hidden lg:block">{currentUser?.name}</span>
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-3 sm:px-6 py-4 sm:py-8 relative z-10">
        <div className="grid lg:grid-cols-3 gap-4 sm:gap-6">
          {/* Main */}
          <div className="lg:col-span-2 space-y-4 sm:space-y-6">
            {/* Search */}
            <div className="card-base p-4 sm:p-6">
              <div className="section-header">
                <div className="section-icon w-8 h-8 sm:w-10 sm:h-10"><Search className="w-4 h-4 sm:w-5 sm:h-5 text-primary" /></div>
                <div>
                  <h2 className="text-body sm:text-h3 font-semibold">Recherche par Titre</h2>
                  <p className="text-caption sm:text-body-sm text-muted-foreground">Analysez un titre financier</p>
                </div>
              </div>

              <form onSubmit={handleSearch} className="space-y-3 sm:space-y-4">
                <div className="grid grid-cols-2 gap-3 sm:gap-4">
                  <div className="col-span-2 sm:col-span-1">
                    <label className="text-label text-muted-foreground block mb-1.5 sm:mb-2">TICKER / NOM</label>
                    <Input placeholder="AAPL, Bitcoin..." value={ticker} onChange={(e) => setTicker(e.target.value)} className="h-10 sm:h-11" data-testid="ticker-input" />
                  </div>
                  <div className="col-span-2 sm:col-span-1">
                    <label className="text-label text-muted-foreground block mb-1.5 sm:mb-2">TYPE</label>
                    <Select value={assetType} onValueChange={setAssetType}>
                      <SelectTrigger className="h-10 sm:h-11" data-testid="asset-type-select"><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="action">Action</SelectItem>
                        <SelectItem value="etf">ETF</SelectItem>
                        <SelectItem value="crypto">Crypto</SelectItem>
                        <SelectItem value="obligation">Obligation</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <label className="text-label text-muted-foreground block mb-1.5 sm:mb-2">HORIZON</label>
                    <Select value={timeframe} onValueChange={setTimeframe}>
                      <SelectTrigger className="h-10 sm:h-11" data-testid="timeframe-select"><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="court_terme">Court terme</SelectItem>
                        <SelectItem value="moyen_terme">Moyen terme</SelectItem>
                        <SelectItem value="long_terme">Long terme</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <label className="text-label text-muted-foreground block mb-1.5 sm:mb-2">MODÈLE IA</label>
                    <Select value={model} onValueChange={setModel}>
                      <SelectTrigger className="h-10 sm:h-11" data-testid="model-select"><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="gpt-5.2">GPT-5.2</SelectItem>
                        <SelectItem value="gemini-3-flash">Gemini 3</SelectItem>
                        <SelectItem value="claude-sonnet-4.5">Claude</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row gap-2 sm:gap-3 pt-2">
                  <Button type="submit" className="flex-1 h-10 sm:h-11 bg-primary hover:bg-primary/90 glow text-body-sm sm:text-body" disabled={loading || comparing} data-testid="search-btn">
                    {loading ? <><Loader2 className="w-4 h-4 sm:w-5 sm:h-5 animate-spin mr-2" /> Analyse...</> : <><Zap className="w-4 h-4 sm:w-5 sm:h-5 mr-2" /> Analyser</>}
                  </Button>
                  <div className="flex gap-2 sm:gap-3">
                    <Button type="button" variant="outline" className="flex-1 sm:flex-none h-10 sm:h-11 px-3 sm:px-4 text-body-sm" onClick={handleCompare} disabled={!ticker.trim() || loading || comparing} data-testid="compare-btn">
                      {comparing ? <Loader2 className="w-4 h-4 sm:w-5 sm:h-5 animate-spin" /> : <><GitCompare className="w-4 h-4 sm:w-5 sm:h-5 mr-1 sm:mr-2" /> <span className="hidden xs:inline">Comparer</span> 3 IA</>}
                    </Button>
                    <Button type="button" variant="outline" className="h-10 sm:h-11 w-10 sm:w-11 p-0" onClick={addToWatchlist} disabled={!ticker.trim()} data-testid="add-watchlist-btn">
                      <Star className="w-4 h-4 sm:w-5 sm:h-5 text-yellow-400" />
                    </Button>
                  </div>
                </div>
              </form>
            </div>

            {/* Watchlist */}
            {watchlist.length > 0 && (
              <div className="card-base p-6" data-testid="watchlist-section">
                <div className="section-header">
                  <div className="w-10 h-10 rounded-lg flex items-center justify-center bg-yellow-500/10 border border-yellow-500/20">
                    <Star className="w-5 h-5 text-yellow-400" />
                  </div>
                  <div>
                    <h2 className="section-title">Watchlist</h2>
                    <p className="section-subtitle">{watchlist.length} titre{watchlist.length > 1 ? 's' : ''}</p>
                  </div>
                </div>

                <div className="space-y-2">
                  {watchlist.map((item) => (
                    <div key={item.id} className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg">
                      <div>
                        <div className="flex items-center gap-3">
                          <span className="text-body font-semibold">{item.ticker}</span>
                          {item.last_recommendation && <span className={getBadgeClass(item.last_recommendation)}>{getIcon(item.last_recommendation)} {item.last_recommendation?.replace('_', ' ')}</span>}
                        </div>
                        <div className="text-mono-sm text-muted-foreground mt-1">{labels[item.asset_type]} {item.last_updated && `• ${formatDate(item.last_updated)}`}</div>
                      </div>
                      <div className="flex items-center gap-1">
                        <Button variant="ghost" size="icon" className="w-8 h-8" onClick={() => setChartSymbol(item.ticker)}><LineChart className="w-4 h-4" /></Button>
                        <Button variant="ghost" size="icon" className="w-8 h-8" onClick={() => refreshWatchlistItem(item.id)} disabled={refreshingId === item.id}>
                          <RefreshCw className={`w-4 h-4 ${refreshingId === item.id ? 'animate-spin' : ''}`} />
                        </Button>
                        <Button variant="ghost" size="icon" className="w-8 h-8" onClick={() => removeFromWatchlist(item.id)}><Trash2 className="w-4 h-4 text-red-400" /></Button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Results */}
            {result && (
              <div className="card-base p-4 sm:p-6 space-y-4 sm:space-y-6" data-testid="result-card">
                <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
                  <div className="flex items-center gap-2 sm:gap-3">
                    <ScoreBadge value={result.score_market} label="MARCHÉ" />
                    <ScoreBadge value={result.score_technical} label="TECH." />
                    <div>
                      <div className="flex gap-1.5 sm:gap-2 mb-1 sm:mb-2 flex-wrap">
                        <span className="badge-neutral text-[10px] sm:text-mono-sm">{labels[result.asset_type]}</span>
                        <span className="badge-neutral text-[10px] sm:text-mono-sm">{timeLabels[result.timeframe]}</span>
                      </div>
                      <h3 className="text-h2 sm:text-h1">{result.ticker}</h3>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 sm:gap-3">
                    <Button variant="outline" size="sm" onClick={() => setChartSymbol(result.ticker)} className="h-8 sm:h-9 text-caption sm:text-body-sm" data-testid="view-chart-btn">
                      <LineChart className="w-4 h-4 mr-1 sm:mr-2" /> <span className="hidden xs:inline">Graphique</span>
                    </Button>
                    <span className={`${getBadgeClass(result.recommendation)} text-[10px] sm:text-mono-sm`}>{getIcon(result.recommendation)} {result.recommendation?.replace('_', ' ')}</span>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-3 sm:gap-6 text-caption sm:text-body-sm">
                  <div className="flex items-center gap-1.5 sm:gap-2">
                    <Activity className="w-3 h-3 sm:w-4 sm:h-4 text-muted-foreground" />
                    <span className="text-muted-foreground">Confiance:</span>
                    <span className={`font-semibold ${getConfColor(result.confidence)}`}>{result.confidence}</span>
                  </div>
                  <div className="flex items-center gap-1.5 sm:gap-2 text-muted-foreground">
                    <Brain className="w-3 h-3 sm:w-4 sm:h-4" /> <span className="text-mono-sm">{result.model}</span>
                  </div>
                  <div className="flex items-center gap-1 sm:gap-1.5 text-green-400">
                    <Globe className="w-3 h-3 sm:w-4 sm:h-4" /> <span className="text-mono-sm hidden xs:inline">Données en direct</span><span className="text-mono-sm xs:hidden">Live</span>
                  </div>
                  <div className="flex items-center gap-1.5 sm:gap-2 text-muted-foreground">
                    <Clock className="w-3 h-3 sm:w-4 sm:h-4" /> <span className="text-mono-sm">{formatDate(result.created_at)}</span>
                  </div>
                </div>

                <div className="bg-secondary/50 rounded-lg p-3 sm:p-4">
                  <h4 className="text-body-sm sm:text-body font-semibold mb-2 sm:mb-3">Analyse du Consensus</h4>
                  <p className="text-caption sm:text-body-sm text-muted-foreground whitespace-pre-wrap">{result.consensus}</p>
                </div>

                {result.key_points?.length > 0 && (
                  <div>
                    <h4 className="text-body-sm sm:text-body font-semibold mb-2 sm:mb-3">Points Clés</h4>
                    <ul className="space-y-1.5 sm:space-y-2">
                      {result.key_points.map((p, i) => (
                        <li key={i} className="flex items-start gap-2 sm:gap-3">
                          <ChevronRight className="w-3 h-3 sm:w-4 sm:h-4 text-primary mt-0.5 flex-shrink-0" />
                          <span className="text-caption sm:text-body-sm text-muted-foreground">{p}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.sources?.length > 0 && (
                  <div>
                    <h4 className="text-body-sm sm:text-body font-semibold mb-2 sm:mb-3">Sources</h4>
                    <div className="flex flex-wrap gap-1.5 sm:gap-2">
                      {result.sources.map((s, i) => (
                        <span key={i} className="badge-neutral text-[10px] sm:text-mono-sm"><ExternalLink className="w-3 h-3" /> {s}</span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Technical Analysis */}
                {result.technical && <TechnicalPanel tech={result.technical} />}
              </div>
            )}

            {/* Compare Results */}
            {compareResults && (
              <div className="space-y-4 sm:space-y-6" data-testid="compare-results">
                <div className="card-base p-4 sm:p-6">
                  <div className="section-header flex-wrap gap-2">
                    <div className="w-8 h-8 sm:w-10 sm:h-10 rounded-lg flex items-center justify-center bg-blue-500/10 border border-blue-500/20">
                      <GitCompare className="w-4 h-4 sm:w-5 sm:h-5 text-blue-400" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h2 className="text-body sm:text-h3 font-semibold">Comparaison — {compareResults.ticker}</h2>
                      <p className="text-caption sm:text-body-sm text-muted-foreground flex items-center gap-1 sm:gap-2 flex-wrap">{labels[compareResults.asset_type]} • {timeLabels[compareResults.timeframe]} • 3 IA <span className="inline-flex items-center gap-1 text-green-400"><Globe className="w-3 h-3" /> Live</span></p>
                    </div>
                    <Button variant="outline" size="sm" onClick={() => setChartSymbol(compareResults.ticker)} className="h-8 sm:h-9 text-caption sm:text-body-sm" data-testid="compare-chart-btn">
                      <LineChart className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Graphique</span>
                    </Button>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-3 sm:gap-4">
                  {compareResults.results.map((r, i) => (
                    <div key={i} className="card-base p-3 sm:p-5 space-y-3 sm:space-y-4" data-testid={`compare-card-${r.model}`}>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-1.5 sm:gap-2">
                          <Brain className="w-4 h-4 text-primary" />
                          <span className="text-body-sm sm:text-body font-semibold">{MODEL_LABELS[r.model] || r.model}</span>
                        </div>
                        <span className={`${getBadgeClass(r.recommendation)} text-[10px] sm:text-mono-sm`}>
                          {getIcon(r.recommendation)} {r.recommendation?.replace('_', ' ')}
                        </span>
                      </div>

                      {r.error ? (
                        <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-2 sm:p-3">
                          <p className="text-caption sm:text-body-sm text-red-400">Erreur: {r.error}</p>
                        </div>
                      ) : (
                        <>
                          <div className="flex flex-wrap items-center gap-2 sm:gap-3">
                            <ScoreBadge value={r.score_market} label="MARCHÉ" size="sm" />
                            {compareResults.score_technical != null && <ScoreBadge value={compareResults.score_technical} label="TECH." size="sm" />}
                            <div className="flex items-center gap-1.5 sm:gap-2 text-caption sm:text-body-sm">
                              <Activity className="w-3 h-3 sm:w-4 sm:h-4 text-muted-foreground" />
                              <span className={`font-semibold ${getConfColor(r.confidence)}`}>{r.confidence}</span>
                            </div>
                          </div>

                          <div className="bg-secondary/50 rounded-lg p-2 sm:p-3">
                            <p className="text-caption sm:text-body-sm text-muted-foreground whitespace-pre-wrap line-clamp-4 sm:line-clamp-none">{r.consensus}</p>
                          </div>

                          {r.key_points?.length > 0 && (
                            <div>
                              <h4 className="text-label text-muted-foreground mb-1.5 sm:mb-2">Points Clés</h4>
                              <ul className="space-y-1">
                                {r.key_points.slice(0, 3).map((p, j) => (
                                  <li key={j} className="flex items-start gap-1.5 sm:gap-2">
                                    <ChevronRight className="w-3 h-3 text-primary mt-0.5 flex-shrink-0" />
                                    <span className="text-caption sm:text-body-sm text-muted-foreground line-clamp-2">{p}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {r.sources?.length > 0 && (
                            <div className="flex flex-wrap gap-1">
                              {r.sources.slice(0, 2).map((s, j) => (
                                <span key={j} className="text-[10px] sm:text-mono-sm text-muted-foreground bg-secondary/50 px-1.5 sm:px-2 py-0.5 rounded">{s}</span>
                              ))}
                            </div>
                          )}
                        </>
                      )}
                    </div>
                  ))}
                </div>

                {/* Technical Analysis for Compare */}
                {compareResults.technical && <TechnicalPanel tech={compareResults.technical} />}
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className={showHistory ? 'block' : 'hidden lg:block'}>
            <div className="card-base p-5 sticky top-20">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-body font-semibold">Historique</h3>
                <span className="badge-neutral">{history.length}</span>
              </div>

              {historyLoading ? (
                <div className="flex justify-center py-8"><Loader2 className="w-6 h-6 animate-spin text-primary" /></div>
              ) : history.length === 0 ? (
                <p className="text-body-sm text-muted-foreground text-center py-8">Aucune recherche</p>
              ) : (
                <div className="space-y-2 max-h-[60vh] overflow-y-auto">
                  {history.map((item) => (
                    <div key={item.id} className="group p-3 bg-secondary/50 rounded-lg hover:bg-secondary cursor-pointer transition-colors" onClick={() => loadSearchDetail(item.id)}>
                      <div className="flex items-start justify-between">
                        <div>
                          <div className="text-body font-semibold">{item.ticker}</div>
                          <div className="text-mono-sm text-muted-foreground mt-1">{labels[item.asset_type]}</div>
                          <div className="text-mono-sm text-muted-foreground">{formatDate(item.created_at)}</div>
                        </div>
                        <Button variant="ghost" size="icon" className="w-7 h-7 opacity-0 group-hover:opacity-100" onClick={(e) => { e.stopPropagation(); deleteHistory(item.id); }}>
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

      {chartSymbol && <StockChartPopup symbol={chartSymbol} onClose={() => setChartSymbol(null)} />}
    </div>
  );
};

export default Dashboard;

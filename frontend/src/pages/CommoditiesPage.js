import { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  BarChart3, Sun, Moon, LogOut, Loader2, User, Settings,
  FileSearch, ListOrdered, Database, Layers, Gem,
  TrendingUp, TrendingDown, Minus, RefreshCw, Clock,
  ArrowUpDown, ArrowUp, ArrowDown, Sparkles, Search,
  LineChart, Star
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const CATEGORIES = [
  { value: 'all', label: 'Toutes' },
  { value: 'Métaux précieux', label: 'Métaux précieux' },
  { value: 'Énergie', label: 'Énergie' },
  { value: 'Métaux industriels', label: 'Métaux industriels' },
  { value: 'Agriculture', label: 'Agriculture' },
];

const PERIODS = [
  { value: '1d', label: '1J' }, { value: '5d', label: '5J' },
  { value: '1mo', label: '1M' }, { value: '3mo', label: '3M' },
  { value: '6mo', label: '6M' }, { value: '1y', label: '1A' },
];

const CommoditiesPage = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [commodities, setCommodities] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [seeding, setSeeding] = useState(false);
  const [category, setCategory] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [variationPeriod, setVariationPeriod] = useState('1d');
  const [sortBy, setSortBy] = useState('name');
  const [sortOrder, setSortOrder] = useState('asc');
  const [priceUpdatedAt, setPriceUpdatedAt] = useState(null);
  const [chartSymbol, setChartSymbol] = useState(null);

  const getAuthHeaders = () => ({ Authorization: `Bearer ${token}` });

  useEffect(() => {
    if (!authLoading && !isAuthenticated) navigate('/login');
  }, [authLoading, isAuthenticated, navigate]);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (category && category !== 'all') params.append('category', category);
      if (searchTerm) params.append('search', searchTerm);
      params.append('sort_by', sortBy);
      params.append('sort_order', sortOrder);
      params.append('variation_period', variationPeriod);

      const res = await axios.get(`${API}/commodities/list?${params}`, {
        headers: getAuthHeaders(), withCredentials: true
      });
      setCommodities(res.data.commodities);
      setTotal(res.data.total);
      if (res.data.price_updated_at) setPriceUpdatedAt(res.data.price_updated_at);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  }, [category, searchTerm, sortBy, sortOrder, variationPeriod, token]);

  useEffect(() => {
    if (isAuthenticated) fetchData();
  }, [isAuthenticated, fetchData]);

  const handleSeed = async () => {
    setSeeding(true);
    toast.info('Initialisation des matières premières...');
    try {
      const res = await axios.post(`${API}/commodities/seed`, {}, {
        headers: getAuthHeaders(), withCredentials: true, timeout: 60000
      });
      toast.success(res.data.message);
      // Also update prices
      await axios.post(`${API}/commodities/update-prices`, {}, {
        headers: getAuthHeaders(), withCredentials: true, timeout: 120000
      });
      toast.success('Prix mis à jour');
      fetchData();
    } catch (error) {
      toast.error('Erreur lors de l\'initialisation');
    } finally {
      setSeeding(false);
    }
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    toast.info('Analyse IA en cours... 3 modèles + synthèse GPT-5.2');
    try {
      await axios.post(`${API}/commodities/analyze`, {}, {
        headers: getAuthHeaders(), withCredentials: true
      });
      const poll = setInterval(async () => {
        try {
          const s = await axios.get(`${API}/commodities/analysis-status`, {
            headers: getAuthHeaders(), withCredentials: true
          });
          if (!s.data.running) {
            clearInterval(poll);
            setAnalyzing(false);
            toast.success('Analyse terminée !');
            fetchData();
          }
        } catch { /* ignore */ }
      }, 5000);
    } catch (error) {
      toast.error('Erreur');
      setAnalyzing(false);
    }
  };

  const handleSort = (col) => {
    if (sortBy === col) {
      setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(col);
      setSortOrder(col === 'price' || col === 'change' || col === 'score_market' || col === 'score_technical' ? 'desc' : 'asc');
    }
  };

  const SortIcon = ({ col }) => {
    if (sortBy !== col) return <ArrowUpDown className="w-3 h-3 opacity-40" />;
    return sortOrder === 'asc' ? <ArrowUp className="w-3 h-3" /> : <ArrowDown className="w-3 h-3" />;
  };

  const handleLogout = () => { logout(); navigate('/login'); };

  const addToWatchlist = async (ticker, name) => {
    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        { 
          ticker, 
          name: name || ticker,
          asset_type: 'commodity',
          timeframe: 'moyen terme'
        },
        { headers: getAuthHeaders(), withCredentials: true }
      );
      toast.success(`${name || ticker} ajouté à la watchlist`);
    } catch (error) {
      if (error.response?.status === 400 && error.response?.data?.detail?.includes?.('déjà')) {
        toast.info('Déjà dans la watchlist');
      } else {
        const detail = error.response?.data?.detail;
        const msg = typeof detail === 'string' ? detail : 'Erreur lors de l\'ajout';
        toast.error(msg);
      }
    }
  };

  const ScoreBadge = ({ score, type }) => {
    if (!score && score !== 0) return <span className="text-muted-foreground">-</span>;
    const colors = score >= 7 ? 'bg-emerald-500/15 text-emerald-500 border-emerald-500/30'
      : score >= 5 ? 'bg-amber-500/15 text-amber-500 border-amber-500/30'
      : 'bg-red-500/15 text-red-500 border-red-500/30';
    return (
      <span className={`inline-flex items-center px-2 py-0.5 rounded text-mono-sm font-bold border ${colors}`} data-testid={`${type}-score`}>
        {score}/10
      </span>
    );
  };

  if (authLoading) return <div className="min-h-screen flex items-center justify-center bg-background"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>;

  return (
    <div className="min-h-screen bg-background" data-testid="commodities-page">
      {chartSymbol && (
        <StockChartPopup symbol={chartSymbol} onClose={() => setChartSymbol(null)} />
      )}
      <header className="glass border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-3 sm:px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2 sm:gap-3">
            <div className="w-8 h-8 bg-primary/15 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-4 h-4 text-primary" />
            </div>
            <span className="text-body sm:text-h3 font-semibold">Consensus<span className="text-primary">AI</span></span>
          </div>
          <nav className="flex items-center gap-1">
            <Link to="/dashboard"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><FileSearch className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Recherche</span></Button></Link>
            <Link to="/suggestions"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><ListOrdered className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Liste</span></Button></Link>
            <Link to="/assets"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><Database className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Actifs</span></Button></Link>
            <Link to="/secteurs"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><Layers className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Secteurs</span></Button></Link>
            <Button variant="secondary" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 bg-primary/10 border border-primary/20 text-primary text-caption sm:text-body-sm"><Gem className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Matières</span></Button>
          </nav>
          <div className="flex items-center gap-1 sm:gap-3">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            <div className="flex items-center gap-1 sm:gap-2 pl-2 sm:pl-3 border-l border-border">
              <div className="w-7 h-7 sm:w-8 sm:h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {user?.picture ? <img src={user.picture} alt="" className="w-7 h-7 sm:w-8 sm:h-8 rounded-full" /> : <User className="w-4 h-4 text-primary" />}
              </div>
              <Link to="/parametres"><Button variant="ghost" size="icon" className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9"><Settings className="w-4 h-4" /></Button></Link>
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9"><LogOut className="w-4 h-4" /></Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-3 sm:px-6 py-4 sm:py-8">
        {/* Title bar */}
        <div className="card-base p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="section-icon w-10 h-10 sm:w-12 sm:h-12"><Gem className="w-5 h-5 sm:w-6 sm:h-6 text-primary" /></div>
              <div>
                <h1 className="text-h3 sm:text-h2 font-semibold" data-testid="commodities-title">Matières Premières</h1>
                <p className="text-caption sm:text-body-sm text-muted-foreground">{total} matières - Cours, variations et analyse IA</p>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              {priceUpdatedAt && (
                <span className="text-caption text-muted-foreground flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {new Date(priceUpdatedAt).toLocaleString('fr-FR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}
                </span>
              )}
              {total === 0 ? (
                <Button onClick={handleSeed} disabled={seeding} className="bg-primary text-primary-foreground" data-testid="seed-commodities-btn">
                  {seeding ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Gem className="w-4 h-4 mr-2" />}
                  Initialiser
                </Button>
              ) : (
                <Button onClick={handleAnalyze} disabled={analyzing} className="bg-primary text-primary-foreground" data-testid="analyze-commodities-btn">
                  {analyzing ? <><Loader2 className="w-4 h-4 animate-spin mr-2" /> Analyse en cours...</> : <><Sparkles className="w-4 h-4 mr-2" /> Analyser</>}
                </Button>
              )}
            </div>
          </div>

          {/* Filters */}
          {total > 0 && (
            <div className="flex flex-wrap items-center gap-2 mt-4">
              <div className="relative flex-1 min-w-[150px] max-w-[250px]">
                <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
                <input
                  value={searchTerm}
                  onChange={e => setSearchTerm(e.target.value)}
                  placeholder="Rechercher..."
                  className="w-full pl-9 pr-3 h-8 rounded-lg bg-muted/50 border border-border text-caption focus:outline-none focus:border-primary/50"
                  data-testid="commodity-search"
                />
              </div>
              <Select value={category} onValueChange={setCategory}>
                <SelectTrigger className="w-44 h-8 text-caption" data-testid="category-filter">
                  <SelectValue placeholder="Catégorie" />
                </SelectTrigger>
                <SelectContent>
                  {CATEGORIES.map(c => <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>)}
                </SelectContent>
              </Select>
              <div className="flex gap-1">
                {PERIODS.map(p => (
                  <button
                    key={p.value}
                    onClick={() => setVariationPeriod(p.value)}
                    className={`px-2 py-1 rounded text-caption font-medium transition-colors ${
                      variationPeriod === p.value ? 'bg-primary/15 text-primary border border-primary/30' : 'bg-muted/50 text-muted-foreground border border-transparent hover:border-border'
                    }`}
                    data-testid={`period-${p.value}`}
                  >
                    {p.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Table */}
        {loading && commodities.length === 0 ? (
          <div className="flex items-center justify-center py-12"><Loader2 className="w-8 h-8 animate-spin text-primary" /></div>
        ) : commodities.length === 0 ? (
          <div className="card-base p-8 text-center">
            <Gem className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-body text-muted-foreground mb-4">Aucune matière première. Initialisez la base.</p>
            <Button onClick={handleSeed} disabled={seeding} className="bg-primary text-primary-foreground" data-testid="seed-commodities-empty-btn">
              {seeding ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Gem className="w-4 h-4 mr-2" />}Initialiser
            </Button>
          </div>
        ) : (
          <div className="card-base overflow-hidden">
            <div className="overflow-x-auto relative">
              {loading && (
                <div className="absolute inset-0 bg-background/60 z-10 flex items-center justify-center">
                  <Loader2 className="w-6 h-6 animate-spin text-primary" />
                </div>
              )}
              <table className="w-full" data-testid="commodities-table">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-2 px-3 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('name')} data-testid="sort-name">
                      <span className="inline-flex items-center gap-1">NOM <SortIcon col="name" /></span>
                    </th>
                    <th className="text-left py-2 px-3 text-label text-muted-foreground hidden sm:table-cell cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('category')} data-testid="sort-category">
                      <span className="inline-flex items-center gap-1">CATÉGORIE <SortIcon col="category" /></span>
                    </th>
                    <th className="text-right py-2 px-3 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('price')} data-testid="sort-price">
                      <span className="inline-flex items-center gap-1 justify-end">COURS <SortIcon col="price" /></span>
                    </th>
                    <th className="text-right py-2 px-3 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('change')} data-testid="sort-change">
                      <span className="inline-flex items-center gap-1 justify-end">VAR. {PERIODS.find(p => p.value === variationPeriod)?.label} <SortIcon col="change" /></span>
                    </th>
                    <th className="text-center py-2 px-3 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('score_market')} data-testid="sort-score-market">
                      <span className="inline-flex items-center gap-1 justify-center">MARCHÉ <SortIcon col="score_market" /></span>
                    </th>
                    <th className="text-center py-2 px-3 text-label text-muted-foreground hidden md:table-cell cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('score_technical')} data-testid="sort-score-tech">
                      <span className="inline-flex items-center gap-1 justify-center">TECHNIQUE <SortIcon col="score_technical" /></span>
                    </th>
                    <th className="text-left py-2 px-3 text-label text-muted-foreground hidden lg:table-cell">SENTIMENT</th>
                    <th className="text-right py-2 px-3 text-label text-muted-foreground">ACTIONS</th>
                  </tr>
                </thead>
                <tbody>
                  {commodities.map((item, idx) => (
                    <tr key={item.ticker || idx} className="border-b border-border/50 hover:bg-muted/30 transition-colors" data-testid={`commodity-row-${idx}`}>
                      <td className="py-2.5 px-3">
                        <div className="font-medium text-body-sm">{item.name}</div>
                        <div className="text-mono-sm text-muted-foreground">{item.ticker}</div>
                      </td>
                      <td className="py-2.5 px-3 hidden sm:table-cell">
                        <span className="badge-neutral text-[10px]">{item.category}</span>
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        <span className="text-body-sm font-mono font-medium">
                          {item.current_price != null ? `${item.current_price.toLocaleString('fr-FR', { minimumFractionDigits: 2 })}` : '-'}
                        </span>
                        {item.unit && <div className="text-[10px] text-muted-foreground">{item.unit}</div>}
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        {item.change_percent != null ? (
                          <span className={`inline-flex items-center gap-1 text-body-sm font-medium ${item.change_percent >= 0 ? 'text-emerald-500' : 'text-red-500'}`}>
                            {item.change_percent >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                            {item.change_percent >= 0 ? '+' : ''}{item.change_percent.toFixed(2)}%
                          </span>
                        ) : <span className="text-muted-foreground">-</span>}
                      </td>
                      <td className="py-2.5 px-3 text-center">
                        <ScoreBadge score={item.score_market} type="market" />
                      </td>
                      <td className="py-2.5 px-3 text-center hidden md:table-cell">
                        <ScoreBadge score={item.score_technical} type="technical" />
                      </td>
                      <td className="py-2.5 px-3 hidden lg:table-cell">
                        {item.sentiment ? (
                          <div>
                            <span className={`text-caption font-medium ${
                              item.sentiment === 'Haussier' ? 'text-emerald-500' : item.sentiment === 'Baissier' ? 'text-red-500' : 'text-amber-500'
                            }`}>
                              {item.sentiment === 'Haussier' ? <TrendingUp className="w-3 h-3 inline mr-1" /> : item.sentiment === 'Baissier' ? <TrendingDown className="w-3 h-3 inline mr-1" /> : <Minus className="w-3 h-3 inline mr-1" />}
                              {item.sentiment}
                            </span>
                            {item.sentiment_reason && (
                              <p className="text-[10px] text-muted-foreground mt-0.5 line-clamp-2 max-w-[250px]">{item.sentiment_reason}</p>
                            )}
                          </div>
                        ) : <span className="text-muted-foreground text-caption">-</span>}
                      </td>
                      <td className="py-2.5 px-3">
                        <div className="flex items-center justify-end gap-1">
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => setChartSymbol(item.ticker)}
                            title="Voir le graphique"
                            data-testid={`chart-btn-${item.ticker}`}
                          >
                            <LineChart className="w-4 h-4" />
                          </Button>
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => navigate(`/dashboard?ticker=${item.ticker}`)}
                            title="Analyser en détail"
                            data-testid={`analyze-btn-${item.ticker}`}
                          >
                            <Search className="w-4 h-4" />
                          </Button>
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => addToWatchlist(item.ticker, item.name)}
                            title="Ajouter à la watchlist"
                            data-testid={`watchlist-btn-${item.ticker}`}
                          >
                            <Star className="w-4 h-4 text-yellow-400" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CommoditiesPage;

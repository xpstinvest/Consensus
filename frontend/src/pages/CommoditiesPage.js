import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { useAuth } from '../context/AuthContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  Loader2,
  Gem,
  TrendingUp,
  TrendingDown,
  Minus,
  Clock,
  ArrowUpDown,
  ArrowUp,
  ArrowDown,
  Sparkles,
  Search,
  LineChart,
  Star
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';
import AppHeader from '../components/AppHeader';
import usePolling from '../hooks/usePolling';
import { API, authHeaders, getErrorMessage } from '../lib/api';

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
  const { token, isAuthenticated, loading: authLoading } = useAuth();
  const startPolling = usePolling();

  const [commodities, setCommodities] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [seeding, setSeeding] = useState(false);
  const [category, setCategory] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [variationPeriod, setVariationPeriod] = useState('1d');
  const [sortBy, setSortBy] = useState('name');
  const [sortOrder, setSortOrder] = useState('asc');
  const [priceUpdatedAt, setPriceUpdatedAt] = useState(null);
  const [chartSymbol, setChartSymbol] = useState(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) navigate('/login');
  }, [authLoading, isAuthenticated, navigate]);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (category && category !== 'all') params.append('category', category);
      if (debouncedSearch) params.append('search', debouncedSearch);
      params.append('sort_by', sortBy);
      params.append('sort_order', sortOrder);
      params.append('variation_period', variationPeriod);

      const res = await axios.get(`${API}/commodities/list?${params}`, {
        headers: authHeaders(token), withCredentials: true
      });
      setCommodities(res.data.commodities);
      setTotal(res.data.total);
      if (res.data.price_updated_at) setPriceUpdatedAt(res.data.price_updated_at);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  }, [category, debouncedSearch, sortBy, sortOrder, variationPeriod, token]);

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(searchTerm.trim()), 300);
    return () => clearTimeout(t);
  }, [searchTerm]);

  useEffect(() => {
    if (isAuthenticated) fetchData();
  }, [isAuthenticated, fetchData]);

  const handleSeed = async () => {
    setSeeding(true);
    toast.info('Initialisation des matières premières...');
    try {
      const res = await axios.post(`${API}/commodities/seed`, {}, {
        headers: authHeaders(token), withCredentials: true, timeout: 60000
      });
      toast.success(res.data.message);
      // Also update prices
      await axios.post(`${API}/commodities/update-prices`, {}, {
        headers: authHeaders(token), withCredentials: true, timeout: 120000
      });
      toast.success('Prix mis à jour');
      fetchData();
    } catch {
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
        headers: authHeaders(token), withCredentials: true
      });
      const poll = startPolling(async () => {
        try {
          const s = await axios.get(`${API}/commodities/analysis-status`, {
            headers: authHeaders(token), withCredentials: true
          });
          if (!s.data.running) {
            clearInterval(poll);
            setAnalyzing(false);
            toast.success('Analyse terminée !');
            fetchData();
          }
        } catch { /* ignore */ }
      }, 5000);
    } catch {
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

  const addToWatchlist = async (ticker, name) => {
    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        { 
          ticker, 
          name: name || ticker,
          asset_type: 'commodity',
          timeframe: 'moyen_terme'
        },
        { headers: authHeaders(token), withCredentials: true }
      );
      toast.success(`${name || ticker} ajouté à la watchlist`);
    } catch (error) {
      if (error.response?.status === 400) {
        toast.info('Déjà dans la watchlist');
      } else {
        toast.error(getErrorMessage(error, "Erreur lors de l'ajout"));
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
      <div className="app-backdrop" />
      <AppHeader />

      <div className="max-w-7xl mx-auto px-3 sm:px-6 py-5 sm:py-10 relative z-10">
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

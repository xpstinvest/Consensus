import { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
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
  Star,
  User,
  ListOrdered,
  FileSearch,
  LineChart,
  Globe,
  Filter,
  RefreshCw,
  Building2,
  ChevronLeft,
  ChevronRight,
  Database,
  X,
  ArrowUpDown,
  ArrowUp,
  ArrowDown,
  Layers,
  Settings,
  Gem
} from 'lucide-react';
import StockChartPopup from '../components/StockChartPopup';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const AssetsPage = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  // Filters
  const [search, setSearch] = useState('');
  const [type, setType] = useState('');
  const [market, setMarket] = useState('');
  const [country, setCountry] = useState('');
  const [sector, setSector] = useState('');
  const [index, setIndex] = useState('');
  const [variationPeriod, setVariationPeriod] = useState('1d');
  
  // Sorting
  const [sortBy, setSortBy] = useState('ticker');
  const [sortOrder, setSortOrder] = useState('asc');

  // Data
  const [assets, setAssets] = useState([]);
  const [filters, setFilters] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [seeding, setSeeding] = useState(false);
  const [scraping, setScraping] = useState(false);
  const [scrapingEtfs, setScrapingEtfs] = useState(false);
  const [scrapingUs, setScrapingUs] = useState(false);
  const [chartSymbol, setChartSymbol] = useState(null);
  const [updatingPrices, setUpdatingPrices] = useState(false);
  const [priceStatus, setPriceStatus] = useState(null);
  
  // Pagination
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const perPage = 30;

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

  const fetchFilters = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/assets/filters`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setFilters(response.data);
    } catch (error) {
      console.error('Error fetching filters:', error);
    }
  }, [token]);

  const fetchStats = useCallback(async () => {
    try {
      const response = await axios.get(`${API}/assets/stats/summary`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  }, [token]);

  const fetchAssets = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (search) params.append('search', search);
      if (type) params.append('type', type);
      if (market) params.append('market', market);
      if (country) params.append('country', country);
      if (sector) params.append('sector', sector);
      if (index) params.append('index', index);
      params.append('page', page);
      params.append('per_page', perPage);
      params.append('variation_period', variationPeriod);
      params.append('sort_by', sortBy);
      params.append('sort_order', sortOrder);

      const response = await axios.get(`${API}/assets/list?${params.toString()}`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      
      setAssets(response.data.assets);
      setTotal(response.data.total);
      if (response.data.price_updated_at) {
        setPriceStatus(prev => ({ ...prev, last_updated: response.data.price_updated_at }));
      }
    } catch (error) {
      console.error('Error fetching assets:', error);
      toast.error('Erreur lors du chargement des actifs');
    } finally {
      setLoading(false);
    }
  }, [search, type, market, country, sector, index, page, variationPeriod, sortBy, sortOrder, token]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchFilters();
      fetchStats();
    }
  }, [isAuthenticated, fetchFilters, fetchStats]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchAssets();
    }
  }, [isAuthenticated, fetchAssets]);

  const handleSearch = (e) => {
    e.preventDefault();
    setPage(1);
    fetchAssets();
  };

  const handleSeed = async () => {
    setSeeding(true);
    try {
      const response = await axios.get(`${API}/assets/seed`, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      toast.success(response.data.message);
      fetchAssets();
      fetchStats();
      fetchFilters();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors du seed');
    } finally {
      setSeeding(false);
    }
  };

  const handleScrape = async () => {
    setScraping(true);
    toast.info('Scraping des actions en cours... Cela peut prendre plusieurs minutes.');
    try {
      const response = await axios.get(`${API}/assets/scrape`, {
        headers: getAuthHeaders(),
        withCredentials: true,
        timeout: 300000 // 5 minutes timeout
      });
      toast.success(`${response.data.message} (${response.data.total_scraped} actions)`);
      fetchAssets();
      fetchStats();
      fetchFilters();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors du scraping');
    } finally {
      setScraping(false);
    }
  };

  const handleScrapeEtfs = async () => {
    setScrapingEtfs(true);
    toast.info('Scraping des ETFs en cours... Cela peut prendre 1-2 minutes.');
    try {
      const response = await axios.get(`${API}/assets/scrape-etfs`, {
        headers: getAuthHeaders(),
        withCredentials: true,
        timeout: 300000 // 5 minutes timeout
      });
      toast.success(`${response.data.message} (${response.data.total_scraped} ETFs)`);
      fetchAssets();
      fetchStats();
      fetchFilters();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors du scraping ETFs');
    } finally {
      setScrapingEtfs(false);
    }
  };

  const handleUpdatePrices = async () => {
    setUpdatingPrices(true);
    toast.info('Mise à jour des prix en arrière-plan...');
    try {
      await axios.post(`${API}/assets/update-prices`, {}, {
        headers: getAuthHeaders(),
        withCredentials: true
      });
      toast.success('Mise à jour des prix lancée ! Rechargez dans quelques minutes.');
      // Poll for status
      const pollInterval = setInterval(async () => {
        try {
          const res = await axios.get(`${API}/assets/price-status`, {
            headers: getAuthHeaders(),
            withCredentials: true
          });
          setPriceStatus(res.data);
          if (!res.data.update_running) {
            clearInterval(pollInterval);
            setUpdatingPrices(false);
            toast.success(`Prix mis à jour pour ${res.data.cached_count} actifs`);
            fetchAssets();
          }
        } catch { /* ignore polling errors */ }
      }, 5000);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors de la mise à jour des prix');
      setUpdatingPrices(false);
    }
  };

  const handleScrapeUs = async () => {
    setScrapingUs(true);
    toast.info('Scraping des actifs US en cours...');
    try {
      const response = await axios.get(`${API}/assets/scrape-us`, {
        headers: getAuthHeaders(), withCredentials: true, timeout: 300000
      });
      toast.success(`${response.data.message} (${response.data.stocks} actions, ${response.data.etfs} ETFs)`);
      fetchAssets(); fetchStats(); fetchFilters();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors du scraping US');
    } finally {
      setScrapingUs(false);
    }
  };

  const addToWatchlist = async (ticker) => {
    try {
      await axios.post(
        `${API}/consensus/watchlist`,
        { ticker },
        { headers: getAuthHeaders(), withCredentials: true }
      );
      toast.success(`${ticker} ajouté à la watchlist`);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur');
    }
  };

  const clearFilters = () => {
    setSearch('');
    setType('');
    setMarket('');
    setCountry('');
    setSector('');
    setIndex('');
    setPage(1);
  };

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('asc');
    }
    setPage(1);
  };

  const SortIcon = ({ column }) => {
    if (sortBy !== column) return <ArrowUpDown className="w-3 h-3 opacity-40" />;
    return sortOrder === 'asc' ? <ArrowUp className="w-3 h-3" /> : <ArrowDown className="w-3 h-3" />;
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const totalPages = Math.ceil(total / perPage);

  const getChangeColor = (change) => {
    if (change > 0) return 'text-green-400';
    if (change < 0) return 'text-red-400';
    return 'text-muted-foreground';
  };

  const getChangeIcon = (change) => {
    if (change > 0) return <TrendingUp className="w-3 h-3" />;
    if (change < 0) return <TrendingDown className="w-3 h-3" />;
    return <Minus className="w-3 h-3" />;
  };

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {chartSymbol && (
        <StockChartPopup symbol={chartSymbol} onClose={() => setChartSymbol(null)} />
      )}

      {/* Header */}
      <header className="glass border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-3 sm:px-6 h-14 flex items-center justify-between">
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
            <Link to="/suggestions">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <ListOrdered className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Liste</span>
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 bg-primary/10 border border-primary/20 text-primary text-caption sm:text-body-sm">
              <Database className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Actifs EU</span>
            </Button>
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
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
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
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-3 sm:px-6 py-4 sm:py-8">
        {/* Title & Stats */}
        <div className="card-base p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="section-icon w-10 h-10 sm:w-12 sm:h-12">
                <Building2 className="w-5 h-5 sm:w-6 sm:h-6 text-primary" />
              </div>
              <div>
                <h1 className="text-h3 sm:text-h2 font-semibold">Actifs Régulés EU/FR</h1>
                <p className="text-caption sm:text-body-sm text-muted-foreground">
                  {stats ? `${stats.total} actifs • CAC 40, SBF 120, DAX, AEX, BEL 20` : 'Chargement...'}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              {user?.role === 'admin' && (
                <>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleSeed}
                    disabled={seeding}
                    className="text-caption sm:text-body-sm"
                    data-testid="seed-btn"
                  >
                    {seeding ? <Loader2 className="w-4 h-4 animate-spin mr-1" /> : <RefreshCw className="w-4 h-4 mr-1" />}
                    Seed
                  </Button>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleScrape}
                    disabled={scraping}
                    className="text-caption sm:text-body-sm"
                    data-testid="scrape-btn"
                  >
                    {scraping ? <Loader2 className="w-4 h-4 animate-spin mr-1" /> : <Globe className="w-4 h-4 mr-1" />}
                    Actions
                  </Button>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleScrapeEtfs}
                    disabled={scrapingEtfs}
                    className="text-caption sm:text-body-sm"
                    data-testid="scrape-etfs-btn"
                  >
                    {scrapingEtfs ? <Loader2 className="w-4 h-4 animate-spin mr-1" /> : <TrendingUp className="w-4 h-4 mr-1" />}
                    ETFs
                  </Button>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleScrapeUs}
                    disabled={scrapingUs}
                    className="text-caption sm:text-body-sm"
                    data-testid="scrape-us-btn"
                  >
                    {scrapingUs ? <Loader2 className="w-4 h-4 animate-spin mr-1" /> : <Globe className="w-4 h-4 mr-1" />}
                    US
                  </Button>
                  <Button 
                    variant="outline" 
                    size="sm" 
                    onClick={handleUpdatePrices}
                    disabled={updatingPrices}
                    className="text-caption sm:text-body-sm border-primary/30 text-primary"
                    data-testid="update-prices-btn"
                  >
                    {updatingPrices ? <Loader2 className="w-4 h-4 animate-spin mr-1" /> : <RefreshCw className="w-4 h-4 mr-1" />}
                    {updatingPrices && priceStatus ? `Prix ${priceStatus.progress}/${priceStatus.total}` : 'Maj Prix'}
                  </Button>
                </>
              )}
            </div>
          </div>

          {/* Stats badges + price freshness */}
          {stats && (
            <div className="flex flex-wrap items-center gap-2 mt-4">
              {Object.entries(stats.by_country || {}).map(([key, value]) => (
                <span key={key} className="badge-neutral text-[10px] sm:text-mono-sm">
                  {key}: {value}
                </span>
              ))}
              {priceStatus?.last_updated && (
                <span className="badge-neutral text-[10px] sm:text-mono-sm border-primary/20 text-primary">
                  Prix: {new Date(priceStatus.last_updated).toLocaleString('fr-FR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}
                </span>
              )}
            </div>
          )}
        </div>

        {/* Filters */}
        <div className="card-base p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex items-center gap-2 mb-4">
            <Filter className="w-4 h-4 text-muted-foreground" />
            <span className="text-body-sm font-semibold">Filtres</span>
            {(search || type || market || country || sector || index) && (
              <Button variant="ghost" size="sm" onClick={clearFilters} className="ml-auto h-7 text-caption">
                <X className="w-3 h-3 mr-1" /> Effacer
              </Button>
            )}
          </div>

          <form onSubmit={handleSearch} className="space-y-4">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              <div className="col-span-2 sm:col-span-3 lg:col-span-2">
                <Input
                  placeholder="Rechercher (ticker, nom)..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="h-9 sm:h-10"
                  data-testid="search-input"
                />
              </div>
              
              <Select value={type || "all"} onValueChange={(v) => setType(v === "all" ? "" : v)}>
                <SelectTrigger className="h-9 sm:h-10" data-testid="type-filter">
                  <SelectValue placeholder="Type" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tous types</SelectItem>
                  {filters?.types?.map(t => (
                    <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={country || "all"} onValueChange={(v) => setCountry(v === "all" ? "" : v)}>
                <SelectTrigger className="h-9 sm:h-10" data-testid="country-filter">
                  <SelectValue placeholder="Pays" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tous pays</SelectItem>
                  {filters?.countries?.map(c => (
                    <SelectItem key={c.value} value={c.value}>{c.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={market || "all"} onValueChange={(v) => setMarket(v === "all" ? "" : v)}>
                <SelectTrigger className="h-9 sm:h-10" data-testid="market-filter">
                  <SelectValue placeholder="Marché" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tous marchés</SelectItem>
                  {filters?.markets?.map(m => (
                    <SelectItem key={m.value} value={m.value}>{m.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={index || "all"} onValueChange={(v) => setIndex(v === "all" ? "" : v)}>
                <SelectTrigger className="h-9 sm:h-10" data-testid="index-filter">
                  <SelectValue placeholder="Indice" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tous indices</SelectItem>
                  {filters?.indices?.map(i => (
                    <SelectItem key={i} value={i}>{i}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Variation Period Selector */}
            <div className="flex items-center gap-3 flex-wrap">
              <span className="text-body-sm text-muted-foreground">Variation sur :</span>
              <div className="flex gap-1.5">
                {[
                  { value: '1d', label: '1J' },
                  { value: '5d', label: '5J' },
                  { value: '1mo', label: '1M' },
                  { value: '3mo', label: '3M' },
                  { value: '6mo', label: '6M' },
                  { value: '1y', label: '1A' },
                ].map(({ value, label }) => (
                  <button
                    key={value}
                    type="button"
                    onClick={() => setVariationPeriod(value)}
                    className={`px-2.5 py-1 rounded text-caption sm:text-body-sm transition-colors ${
                      variationPeriod === value 
                        ? 'bg-primary text-primary-foreground' 
                        : 'bg-secondary/50 text-muted-foreground hover:bg-secondary'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <Button type="submit" disabled={loading} className="w-full sm:w-auto h-9 sm:h-10" data-testid="apply-filters-btn">
              {loading ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Search className="w-4 h-4 mr-2" />}
              Rechercher
            </Button>
          </form>
        </div>

        {/* Results */}
        <div className="card-base p-4 sm:p-6">
          <div className="flex items-center justify-between mb-4">
            <span className="text-body-sm text-muted-foreground">
              {total} actif{total > 1 ? 's' : ''} trouvé{total > 1 ? 's' : ''}
            </span>
            <div className="flex items-center gap-2">
              <Button
                variant="ghost"
                size="icon"
                disabled={page === 1}
                onClick={() => setPage(p => p - 1)}
                className="w-8 h-8"
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <span className="text-mono-sm">{page} / {totalPages || 1}</span>
              <Button
                variant="ghost"
                size="icon"
                disabled={page >= totalPages}
                onClick={() => setPage(p => p + 1)}
                className="w-8 h-8"
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>

          {loading && assets.length === 0 ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="w-8 h-8 animate-spin text-primary" />
            </div>
          ) : assets.length === 0 ? (
            <div className="text-center py-12">
              <Database className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <p className="text-body text-muted-foreground">Aucun actif trouvé</p>
              {user?.role === 'admin' && (
                <Button variant="outline" className="mt-4" onClick={handleSeed}>
                  <RefreshCw className="w-4 h-4 mr-2" /> Initialiser la base
                </Button>
              )}
            </div>
          ) : (
            <div className="overflow-x-auto relative">
              {loading && (
                <div className="absolute inset-0 bg-background/60 z-10 flex items-center justify-center">
                  <Loader2 className="w-6 h-6 animate-spin text-primary" />
                </div>
              )}
              <table className="w-full" data-testid="assets-table">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-2 px-2 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('ticker')} data-testid="sort-ticker">
                      <span className="inline-flex items-center gap-1">TICKER <SortIcon column="ticker" /></span>
                    </th>
                    <th className="text-left py-2 px-2 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('name')} data-testid="sort-name">
                      <span className="inline-flex items-center gap-1">NOM <SortIcon column="name" /></span>
                    </th>
                    <th className="text-left py-2 px-2 text-label text-muted-foreground hidden sm:table-cell cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('type')} data-testid="sort-type">
                      <span className="inline-flex items-center gap-1">TYPE <SortIcon column="type" /></span>
                    </th>
                    <th className="text-left py-2 px-2 text-label text-muted-foreground hidden md:table-cell cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('country')} data-testid="sort-country">
                      <span className="inline-flex items-center gap-1">PAYS <SortIcon column="country" /></span>
                    </th>
                    <th className="text-left py-2 px-2 text-label text-muted-foreground hidden lg:table-cell cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('sector')} data-testid="sort-sector">
                      <span className="inline-flex items-center gap-1">SECTEUR <SortIcon column="sector" /></span>
                    </th>
                    <th className="text-right py-2 px-2 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('price')} data-testid="sort-price">
                      <span className="inline-flex items-center gap-1 justify-end">PRIX <SortIcon column="price" /></span>
                    </th>
                    <th className="text-right py-2 px-2 text-label text-muted-foreground cursor-pointer hover:text-foreground transition-colors select-none" onClick={() => handleSort('change')} data-testid="sort-change">
                      <span className="inline-flex items-center gap-1 justify-end">
                        VAR. {variationPeriod === '1d' ? '1J' : variationPeriod === '5d' ? '5J' : variationPeriod === '1mo' ? '1M' : variationPeriod === '3mo' ? '3M' : variationPeriod === '6mo' ? '6M' : '1A'}
                        <SortIcon column="change" />
                      </span>
                    </th>
                    <th className="text-right py-2 px-2 text-label text-muted-foreground">ACTIONS</th>
                  </tr>
                </thead>
                <tbody>
                  {assets.map((asset, idx) => (
                    <tr 
                      key={asset.id || idx} 
                      className="border-b border-border/50 hover:bg-secondary/30 transition-colors"
                      data-testid={`asset-row-${asset.ticker}`}
                    >
                      <td className="py-2.5 px-2">
                        <span className="text-body-sm font-semibold text-primary">{asset.ticker}</span>
                      </td>
                      <td className="py-2.5 px-2">
                        <div>
                          <span className="text-body-sm block truncate max-w-[150px] sm:max-w-none">{asset.name}</span>
                          {asset.index_membership?.length > 0 && (
                            <div className="flex gap-1 mt-0.5">
                              {asset.index_membership.slice(0, 2).map(i => (
                                <span key={i} className="text-[9px] px-1 py-0.5 rounded bg-primary/10 text-primary">{i}</span>
                              ))}
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="py-2.5 px-2 hidden sm:table-cell">
                        <span className="badge-neutral text-[10px]">{asset.type?.toUpperCase()}</span>
                      </td>
                      <td className="py-2.5 px-2 hidden md:table-cell">
                        <span className="text-body-sm text-muted-foreground">{asset.country}</span>
                      </td>
                      <td className="py-2.5 px-2 hidden lg:table-cell">
                        <span className="text-caption text-muted-foreground truncate max-w-[120px] block">{asset.sector || '-'}</span>
                      </td>
                      <td className="py-2.5 px-2 text-right">
                        <span className="text-mono-sm font-semibold">
                          {asset.current_price ? `${asset.current_price} ${asset.currency}` : <span className="text-muted-foreground">-</span>}
                        </span>
                      </td>
                      <td className="py-2.5 px-2 text-right">
                        {asset.change_percent != null ? (
                          <span className={`text-mono-sm flex items-center justify-end gap-1 ${getChangeColor(asset.change_percent)}`}>
                            {getChangeIcon(asset.change_percent)}
                            {asset.change_percent > 0 ? '+' : ''}{asset.change_percent}%
                          </span>
                        ) : (
                          <span className="text-mono-sm text-muted-foreground">-</span>
                        )}
                      </td>
                      <td className="py-2.5 px-2">
                        <div className="flex items-center justify-end gap-1">
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => setChartSymbol(asset.ticker)}
                            title="Graphique"
                          >
                            <LineChart className="w-4 h-4" />
                          </Button>
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => navigate(`/dashboard?ticker=${asset.ticker}`)}
                            title="Analyser"
                          >
                            <Search className="w-4 h-4" />
                          </Button>
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="w-7 h-7"
                            onClick={() => addToWatchlist(asset.ticker)}
                            title="Ajouter à la watchlist"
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
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-6">
              <Button
                variant="outline"
                size="sm"
                disabled={page === 1}
                onClick={() => setPage(1)}
              >
                Première
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page === 1}
                onClick={() => setPage(p => p - 1)}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <span className="text-body-sm px-4">
                Page {page} sur {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage(p => p + 1)}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => setPage(totalPages)}
              >
                Dernière
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AssetsPage;

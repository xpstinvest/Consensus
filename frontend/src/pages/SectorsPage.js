import { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  BarChart3, Sun, Moon, LogOut, Loader2, User,
  TrendingUp, TrendingDown, RefreshCw, FileSearch,
  ListOrdered, Database, Layers, ArrowUpRight, ArrowDownRight,
  Clock, Sparkles, AlertCircle, Settings, Gem
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const SectorsPage = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  const getAuthHeaders = () => ({ Authorization: `Bearer ${token}` });

  useEffect(() => {
    if (!authLoading && !isAuthenticated) navigate('/login');
  }, [authLoading, isAuthenticated, navigate]);

  const fetchLatest = useCallback(async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API}/sectors/latest`, {
        headers: getAuthHeaders(), withCredentials: true
      });
      if (res.data.data) setAnalysis(res.data.data);
    } catch (error) {
      console.error('Error fetching sectors:', error);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    if (isAuthenticated) fetchLatest();
  }, [isAuthenticated, fetchLatest]);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    toast.info('Analyse sectorielle en cours... 3 modèles IA + synthèse GPT-5.2');
    try {
      await axios.post(`${API}/sectors/analyze`, {}, {
        headers: getAuthHeaders(), withCredentials: true
      });
      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const statusRes = await axios.get(`${API}/sectors/status`, {
            headers: getAuthHeaders(), withCredentials: true
          });
          if (!statusRes.data.running) {
            clearInterval(pollInterval);
            // Fetch the new result
            const res = await axios.get(`${API}/sectors/latest`, {
              headers: getAuthHeaders(), withCredentials: true
            });
            if (res.data.data) {
              setAnalysis(res.data.data);
              toast.success('Analyse sectorielle terminée !');
            }
            setAnalyzing(false);
          }
        } catch { /* ignore polling errors */ }
      }, 4000);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors de l\'analyse');
      setAnalyzing(false);
    }
  };

  const handleLogout = () => { logout(); navigate('/login'); };

  const formatDate = (dateStr) => {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    return d.toLocaleString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  };

  if (authLoading) return (
    <div className="min-h-screen flex items-center justify-center">
      <Loader2 className="w-8 h-8 animate-spin text-primary" />
    </div>
  );

  return (
    <div className="min-h-screen bg-background" data-testid="sectors-page">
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
            <Link to="/assets">
              <Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm">
                <Database className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Actifs EU</span>
              </Button>
            </Link>
            <Button variant="secondary" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 bg-primary/10 border border-primary/20 text-primary text-caption sm:text-body-sm">
              <Layers className="w-4 h-4 sm:mr-2" /> <span className="hidden sm:inline">Secteurs</span>
            </Button>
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
                {user?.picture ? <img src={user.picture} alt="" className="w-7 h-7 sm:w-8 sm:h-8 rounded-full" /> : <User className="w-4 h-4 text-primary" />}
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
        {/* Title + Action */}
        <div className="card-base p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="section-icon w-10 h-10 sm:w-12 sm:h-12">
                <Layers className="w-5 h-5 sm:w-6 sm:h-6 text-primary" />
              </div>
              <div>
                <h1 className="text-h3 sm:text-h2 font-semibold" data-testid="sectors-title">Tendances Sectorielles</h1>
                <p className="text-caption sm:text-body-sm text-muted-foreground">
                  Analyse IA multi-modèles des secteurs haussiers et baissiers
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {analysis?.created_at && (
                <span className="text-caption text-muted-foreground flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {formatDate(analysis.created_at)}
                </span>
              )}
              <Button
                onClick={handleAnalyze}
                disabled={analyzing}
                className="bg-primary text-primary-foreground"
                data-testid="analyze-sectors-btn"
              >
                {analyzing ? (
                  <><Loader2 className="w-4 h-4 animate-spin mr-2" /> Analyse en cours...</>
                ) : (
                  <><RefreshCw className="w-4 h-4 mr-2" /> {analysis ? 'Rafraîchir' : 'Lancer l\'analyse'}</>
                )}
              </Button>
            </div>
          </div>
          {analysis?.summary && (
            <div className="mt-4 p-3 rounded-lg bg-muted/50 border border-border" data-testid="sectors-summary">
              <div className="flex items-start gap-2">
                <Sparkles className="w-4 h-4 text-primary mt-0.5 shrink-0" />
                <p className="text-body-sm">{analysis.summary}</p>
              </div>
            </div>
          )}
          {analysis?.models_used && (
            <div className="mt-3 flex flex-wrap gap-2">
              {analysis.models_used.map(m => (
                <span key={m} className="badge-neutral text-[10px] sm:text-mono-sm">{m}</span>
              ))}
              <span className="badge-neutral text-[10px] sm:text-mono-sm border-primary/20 text-primary">
                Synthèse: GPT-5.2
              </span>
            </div>
          )}
        </div>

        {/* Loading */}
        {loading && !analysis ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 animate-spin text-primary" />
          </div>
        ) : !analysis ? (
          /* No data */
          <div className="card-base p-8 sm:p-12 text-center">
            <AlertCircle className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
            <h2 className="text-h3 font-semibold mb-2">Aucune analyse disponible</h2>
            <p className="text-body-sm text-muted-foreground mb-6">
              Lancez une analyse pour découvrir les secteurs haussiers et baissiers du moment.
            </p>
            <Button onClick={handleAnalyze} disabled={analyzing} className="bg-primary text-primary-foreground" data-testid="analyze-sectors-empty-btn">
              {analyzing ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Sparkles className="w-4 h-4 mr-2" />}
              Analyser les secteurs
            </Button>
          </div>
        ) : (
          /* Two columns */
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-6" data-testid="sectors-grid">
            {/* Bullish column */}
            <div>
              <div className="flex items-center gap-2 mb-3">
                <div className="w-8 h-8 rounded-lg bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-emerald-500" />
                </div>
                <h2 className="text-body sm:text-h3 font-semibold text-emerald-500" data-testid="bullish-title">
                  Secteurs Haussiers
                </h2>
                <span className="badge-neutral text-[10px] bg-emerald-500/10 text-emerald-500 border-emerald-500/20">
                  {analysis.bullish?.length || 0}
                </span>
              </div>
              <div className="space-y-3" data-testid="bullish-list">
                {(analysis.bullish || []).map((item, idx) => (
                  <div key={idx} className="card-base p-4 border-l-4 border-l-emerald-500/60 hover:border-l-emerald-500 transition-colors" data-testid={`bullish-sector-${idx}`}>
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <div className="flex items-center gap-2">
                        <ArrowUpRight className="w-4 h-4 text-emerald-500 shrink-0" />
                        <h3 className="text-body font-semibold">{item.sector}</h3>
                      </div>
                      <div className="flex items-center gap-1.5 shrink-0">
                        {item.score && (
                          <span className="text-mono-sm font-bold text-emerald-500 bg-emerald-500/10 px-2 py-0.5 rounded">
                            {item.score}/10
                          </span>
                        )}
                        {item.sources_count && (
                          <span className="text-[10px] text-muted-foreground bg-muted px-1.5 py-0.5 rounded">
                            {item.sources_count}/3
                          </span>
                        )}
                      </div>
                    </div>
                    <p className="text-body-sm text-muted-foreground leading-relaxed">{item.reason}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Bearish column */}
            <div>
              <div className="flex items-center gap-2 mb-3">
                <div className="w-8 h-8 rounded-lg bg-red-500/15 border border-red-500/30 flex items-center justify-center">
                  <TrendingDown className="w-4 h-4 text-red-500" />
                </div>
                <h2 className="text-body sm:text-h3 font-semibold text-red-500" data-testid="bearish-title">
                  Secteurs Baissiers
                </h2>
                <span className="badge-neutral text-[10px] bg-red-500/10 text-red-500 border-red-500/20">
                  {analysis.bearish?.length || 0}
                </span>
              </div>
              <div className="space-y-3" data-testid="bearish-list">
                {(analysis.bearish || []).map((item, idx) => (
                  <div key={idx} className="card-base p-4 border-l-4 border-l-red-500/60 hover:border-l-red-500 transition-colors" data-testid={`bearish-sector-${idx}`}>
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <div className="flex items-center gap-2">
                        <ArrowDownRight className="w-4 h-4 text-red-500 shrink-0" />
                        <h3 className="text-body font-semibold">{item.sector}</h3>
                      </div>
                      <div className="flex items-center gap-1.5 shrink-0">
                        {item.score && (
                          <span className="text-mono-sm font-bold text-red-500 bg-red-500/10 px-2 py-0.5 rounded">
                            {item.score}/10
                          </span>
                        )}
                        {item.sources_count && (
                          <span className="text-[10px] text-muted-foreground bg-muted px-1.5 py-0.5 rounded">
                            {item.sources_count}/3
                          </span>
                        )}
                      </div>
                    </div>
                    <p className="text-body-sm text-muted-foreground leading-relaxed">{item.reason}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default SectorsPage;

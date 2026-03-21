import { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Switch } from '../components/ui/switch';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import axios from 'axios';
import {
  BarChart3, Sun, Moon, LogOut, Settings, User, Loader2,
  FileSearch, ListOrdered, Database, Layers, Bot, Zap,
  Clock, Check, X, RefreshCw, ChevronRight, Plus, Minus, Gem
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const AI_MODELS = [
  { value: 'gpt-5.2', label: 'GPT-5.2' },
  { value: 'gemini-3-flash', label: 'Gemini 3 Flash' },
  { value: 'claude-sonnet-4.5', label: 'Claude Sonnet 4.5' }
];

const FEATURES = [
  { key: 'recherche', label: 'Recherche par ticker', desc: 'Analyse approfondie d\'un titre' },
  { key: 'suggestions', label: 'Liste de suggestions', desc: 'Génération de titres recommandés' },
  { key: 'secteurs', label: 'Analyse sectorielle', desc: 'Tendances haussières/baissières' }
];

const FREQ_OPTIONS = [
  { value: '1h', label: 'Toutes les heures' },
  { value: '6h', label: 'Toutes les 6 heures' },
  { value: '12h', label: 'Toutes les 12 heures' },
  { value: 'daily', label: 'Quotidien' },
  { value: 'weekly', label: 'Hebdomadaire' }
];

const AUTOMATION_INFO = {
  scan_assets: { label: 'Scan des actifs', desc: 'Recherche automatique de nouveaux actifs (EU + US)', icon: Database },
  update_prices: { label: 'Mise à jour des prix', desc: 'Rafraîchir le cache des prix et variations', icon: RefreshCw },
  sector_analysis: { label: 'Analyse sectorielle', desc: 'Analyser les tendances sectorielles', icon: Layers },
  commodity_analysis: { label: 'Analyse matières premières', desc: 'Analyse IA + technique des matières premières', icon: Gem }
};

const SettingsPage = () => {
  const navigate = useNavigate();
  const { user, logout, token, isAuthenticated, loading: authLoading } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [runningAuto, setRunningAuto] = useState({});

  const getAuthHeaders = () => ({ Authorization: `Bearer ${token}` });

  useEffect(() => {
    if (!authLoading && !isAuthenticated) navigate('/login');
  }, [authLoading, isAuthenticated, navigate]);

  const fetchSettings = useCallback(async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API}/settings/`, {
        headers: getAuthHeaders(), withCredentials: true
      });
      setSettings(res.data);
    } catch (error) {
      console.error('Error fetching settings:', error);
      toast.error('Erreur lors du chargement des paramètres');
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    if (isAuthenticated) fetchSettings();
  }, [isAuthenticated, fetchSettings]);

  const toggleModel = (feature, model) => {
    setSettings(prev => {
      const config = { ...prev.ai_config };
      const feat = { ...config[feature] };
      const models = [...(feat.models || [])];
      if (models.includes(model)) {
        if (models.length > 1) {
          feat.models = models.filter(m => m !== model);
          if (feat.combiner === model) feat.combiner = feat.models[0];
        }
      } else {
        feat.models = [...models, model];
      }
      config[feature] = feat;
      return { ...prev, ai_config: config };
    });
  };

  const setCombiner = (feature, model) => {
    setSettings(prev => {
      const config = { ...prev.ai_config };
      config[feature] = { ...config[feature], combiner: model };
      return { ...prev, ai_config: config };
    });
  };

  const toggleAutomation = (name) => {
    setSettings(prev => {
      const autos = { ...prev.automations };
      autos[name] = { ...autos[name], enabled: !autos[name]?.enabled };
      return { ...prev, automations: autos };
    });
  };

  const setAutoFrequency = (name, freq) => {
    setSettings(prev => {
      const autos = { ...prev.automations };
      autos[name] = { ...autos[name], frequency: freq };
      return { ...prev, automations: autos };
    });
  };

  const saveAll = async () => {
    setSaving(true);
    try {
      await Promise.all([
        axios.put(`${API}/settings/ai-config`, settings.ai_config, { headers: getAuthHeaders(), withCredentials: true }),
        axios.put(`${API}/settings/automations`, settings.automations, { headers: getAuthHeaders(), withCredentials: true }),
        axios.put(`${API}/settings/preferences`, {
          notifications: settings.notifications,
          language: settings.language
        }, { headers: getAuthHeaders(), withCredentials: true })
      ]);
      toast.success('Paramètres enregistrés');
    } catch (error) {
      toast.error('Erreur lors de l\'enregistrement');
    } finally {
      setSaving(false);
    }
  };

  const runAutomation = async (name) => {
    setRunningAuto(prev => ({ ...prev, [name]: true }));
    const labels = { scan_assets: 'Scan des actifs', update_prices: 'Mise à jour des prix', sector_analysis: 'Analyse sectorielle' };
    toast.info(`${labels[name]} lancé...`);
    try {
      await axios.post(`${API}/settings/run-automation/${name}`, {}, {
        headers: getAuthHeaders(), withCredentials: true
      });
      // Poll for completion via automation logs
      const pollInterval = setInterval(async () => {
        try {
          const res = await axios.get(`${API}/settings/automation-logs`, {
            headers: getAuthHeaders(), withCredentials: true
          });
          const logs = res.data.logs?.[name] || [];
          const last = logs[logs.length - 1];
          if (last && last.finished_at) {
            clearInterval(pollInterval);
            setRunningAuto(prev => ({ ...prev, [name]: false }));
            if (last.success) {
              toast.success(`${labels[name]} terminé : ${last.result}`);
            } else {
              toast.error(`${labels[name]} échoué : ${last.result}`);
            }
            // Refresh settings to get updated last_run
            fetchSettings();
          }
        } catch { /* ignore */ }
      }, 5000);
      // Timeout after 5 minutes
      setTimeout(() => {
        setRunningAuto(prev => ({ ...prev, [name]: false }));
      }, 300000);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur');
      setRunningAuto(prev => ({ ...prev, [name]: false }));
    }
  };

  const handleLogout = () => { logout(); navigate('/login'); };

  const formatDate = (d) => d ? new Date(d).toLocaleString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'Jamais';

  if (authLoading || loading) return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <Loader2 className="w-8 h-8 animate-spin text-primary" />
    </div>
  );

  return (
    <div className="min-h-screen bg-background" data-testid="settings-page">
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
            <Link to="/dashboard"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><FileSearch className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Recherche</span></Button></Link>
            <Link to="/suggestions"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><ListOrdered className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Liste</span></Button></Link>
            <Link to="/assets"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><Database className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Actifs</span></Button></Link>
            <Link to="/secteurs"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><Layers className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Secteurs</span></Button></Link>
            <Link to="/matieres-premieres"><Button variant="ghost" size="sm" className="h-8 sm:h-9 px-2 sm:px-4 text-muted-foreground text-caption sm:text-body-sm"><Gem className="w-4 h-4 sm:mr-2" /><span className="hidden sm:inline">Matières</span></Button></Link>
          </nav>
          <div className="flex items-center gap-1 sm:gap-3">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            <div className="flex items-center gap-1 sm:gap-2 pl-2 sm:pl-3 border-l border-border">
              <div className="w-7 h-7 sm:w-8 sm:h-8 bg-primary/10 rounded-full flex items-center justify-center">
                {user?.picture ? <img src={user.picture} alt="" className="w-7 h-7 sm:w-8 sm:h-8 rounded-full" /> : <User className="w-4 h-4 text-primary" />}
              </div>
              <Button variant="ghost" size="icon" onClick={handleLogout} className="text-muted-foreground w-8 h-8 sm:w-9 sm:h-9"><LogOut className="w-4 h-4" /></Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-3 sm:px-6 py-4 sm:py-8">
        {/* Title */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="section-icon w-10 h-10 sm:w-12 sm:h-12">
              <Settings className="w-5 h-5 sm:w-6 sm:h-6 text-primary" />
            </div>
            <div>
              <h1 className="text-h3 sm:text-h2 font-semibold" data-testid="settings-title">Paramètres</h1>
              <p className="text-caption sm:text-body-sm text-muted-foreground">{user?.email}</p>
            </div>
          </div>
          <Button onClick={saveAll} disabled={saving} className="bg-primary text-primary-foreground" data-testid="save-settings-btn">
            {saving ? <Loader2 className="w-4 h-4 animate-spin mr-2" /> : <Check className="w-4 h-4 mr-2" />}
            Enregistrer
          </Button>
        </div>

        {settings && (
          <div className="space-y-6">
            {/* General Preferences */}
            <div className="card-base p-4 sm:p-6" data-testid="preferences-section">
              <h2 className="text-body sm:text-h3 font-semibold mb-4 flex items-center gap-2">
                <User className="w-4 h-4 text-primary" /> Préférences générales
              </h2>
              <div className="space-y-4">
                <div className="flex items-center justify-between py-2">
                  <div>
                    <p className="text-body-sm font-medium">Notifications</p>
                    <p className="text-caption text-muted-foreground">Recevoir les alertes et notifications</p>
                  </div>
                  <Switch
                    checked={settings.notifications}
                    onCheckedChange={(v) => setSettings(prev => ({ ...prev, notifications: v }))}
                    data-testid="notifications-switch"
                  />
                </div>
                <div className="flex items-center justify-between py-2">
                  <div>
                    <p className="text-body-sm font-medium">Thème</p>
                    <p className="text-caption text-muted-foreground">{theme === 'dark' ? 'Mode sombre' : 'Mode clair'}</p>
                  </div>
                  <Button variant="outline" size="sm" onClick={toggleTheme} data-testid="theme-switch">
                    {theme === 'dark' ? <Sun className="w-4 h-4 mr-2" /> : <Moon className="w-4 h-4 mr-2" />}
                    {theme === 'dark' ? 'Clair' : 'Sombre'}
                  </Button>
                </div>
              </div>
            </div>

            {/* AI Configuration */}
            <div className="card-base p-4 sm:p-6" data-testid="ai-config-section">
              <h2 className="text-body sm:text-h3 font-semibold mb-4 flex items-center gap-2">
                <Bot className="w-4 h-4 text-primary" /> Configuration IA par fonctionnalité
              </h2>
              <p className="text-caption text-muted-foreground mb-4">
                Choisissez les modèles utilisés pour chaque fonctionnalité. Sélectionnez plusieurs modèles et le modèle qui combine les résultats.
              </p>
              <div className="space-y-6">
                {FEATURES.map(feat => {
                  const config = settings.ai_config?.[feat.key] || { models: ['gpt-5.2'], combiner: 'gpt-5.2' };
                  return (
                    <div key={feat.key} className="p-4 rounded-lg bg-muted/30 border border-border" data-testid={`ai-config-${feat.key}`}>
                      <div className="mb-3">
                        <p className="text-body-sm font-medium">{feat.label}</p>
                        <p className="text-caption text-muted-foreground">{feat.desc}</p>
                      </div>
                      <div className="space-y-3">
                        <div>
                          <p className="text-caption text-muted-foreground mb-2">Modèles actifs :</p>
                          <div className="flex flex-wrap gap-2">
                            {AI_MODELS.map(m => {
                              const isActive = config.models?.includes(m.value);
                              return (
                                <button
                                  key={m.value}
                                  onClick={() => toggleModel(feat.key, m.value)}
                                  className={`px-3 py-1.5 rounded-lg text-caption font-medium transition-all ${
                                    isActive
                                      ? 'bg-primary/15 border border-primary/40 text-primary'
                                      : 'bg-muted/50 border border-border text-muted-foreground hover:border-primary/30'
                                  }`}
                                  data-testid={`model-toggle-${feat.key}-${m.value}`}
                                >
                                  {isActive ? <Check className="w-3 h-3 inline mr-1" /> : <Plus className="w-3 h-3 inline mr-1" />}
                                  {m.label}
                                </button>
                              );
                            })}
                          </div>
                        </div>
                        {config.models?.length > 1 && (
                          <div>
                            <p className="text-caption text-muted-foreground mb-2">Modèle de synthèse :</p>
                            <Select value={config.combiner} onValueChange={(v) => setCombiner(feat.key, v)}>
                              <SelectTrigger className="w-48 h-8 text-caption" data-testid={`combiner-${feat.key}`}>
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                {config.models.map(mv => (
                                  <SelectItem key={mv} value={mv}>{AI_MODELS.find(m => m.value === mv)?.label}</SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Automations */}
            <div className="card-base p-4 sm:p-6" data-testid="automations-section">
              <h2 className="text-body sm:text-h3 font-semibold mb-4 flex items-center gap-2">
                <Zap className="w-4 h-4 text-primary" /> Automatismes
              </h2>
              <p className="text-caption text-muted-foreground mb-4">
                Configurez les tâches automatiques et consultez leur dernière synchronisation.
              </p>
              <div className="space-y-4">
                {Object.entries(AUTOMATION_INFO).map(([key, info]) => {
                  const auto = settings.automations?.[key] || { enabled: false, frequency: 'daily' };
                  const Icon = info.icon;
                  return (
                    <div key={key} className={`p-4 rounded-lg border transition-colors ${
                      auto.enabled ? 'bg-primary/5 border-primary/30' : 'bg-muted/30 border-border'
                    }`} data-testid={`automation-${key}`}>
                      <div className="flex items-start justify-between gap-3">
                        <div className="flex items-start gap-3">
                          <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${
                            auto.enabled ? 'bg-primary/15' : 'bg-muted'
                          }`}>
                            <Icon className={`w-4 h-4 ${auto.enabled ? 'text-primary' : 'text-muted-foreground'}`} />
                          </div>
                          <div>
                            <p className="text-body-sm font-medium">{info.label}</p>
                            <p className="text-caption text-muted-foreground">{info.desc}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => runAutomation(key)}
                            disabled={runningAuto[key]}
                            className="h-7 px-2 text-caption"
                            data-testid={`run-automation-${key}`}
                          >
                            {runningAuto[key] ? <Loader2 className="w-3 h-3 animate-spin mr-1" /> : <RefreshCw className="w-3 h-3 mr-1" />}
                            {runningAuto[key] ? 'En cours...' : 'Lancer'}
                          </Button>
                          <Switch
                            checked={auto.enabled}
                            onCheckedChange={() => toggleAutomation(key)}
                            data-testid={`automation-toggle-${key}`}
                          />
                        </div>
                      </div>
                      {auto.enabled && (
                        <div className="mt-3 pl-11 space-y-2">
                          <div className="flex items-center gap-2">
                            <p className="text-caption text-muted-foreground">Fréquence :</p>
                            <Select value={auto.frequency} onValueChange={(v) => setAutoFrequency(key, v)}>
                              <SelectTrigger className="w-48 h-7 text-caption" data-testid={`freq-${key}`}>
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                {FREQ_OPTIONS.map(f => (
                                  <SelectItem key={f.value} value={f.value}>{f.label}</SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                          <div className="flex items-center gap-2 text-caption text-muted-foreground">
                            <Clock className="w-3 h-3" />
                            <span>Dernière sync : {formatDate(auto.last_run)}</span>
                          </div>
                          {auto.last_result && (
                            <div className="flex items-center gap-2 text-caption">
                              <ChevronRight className="w-3 h-3 text-primary" />
                              <span className="text-muted-foreground">{auto.last_result}</span>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default SettingsPage;

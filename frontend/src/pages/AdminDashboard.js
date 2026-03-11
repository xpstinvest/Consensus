import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { toast } from 'sonner';
import axios from 'axios';
import {
  Shield,
  Users,
  Search,
  Star,
  Lightbulb,
  LogOut,
  Trash2,
  RefreshCw,
  BarChart3,
  Clock,
  TrendingUp
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [recentUsers, setRecentUsers] = useState([]);
  const [recentSearches, setRecentSearches] = useState([]);
  const [allUsers, setAllUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAllUsers, setShowAllUsers] = useState(false);

  const adminToken = localStorage.getItem('admin_token');

  useEffect(() => {
    if (!adminToken) {
      navigate('/admin');
      return;
    }
    loadStats();
  }, [adminToken, navigate]);

  const getAuthHeaders = () => ({
    Authorization: `Bearer ${adminToken}`
  });

  const loadStats = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/auth/admin/stats`, {
        headers: getAuthHeaders()
      });
      setStats(response.data.stats);
      setRecentUsers(response.data.recent_users);
      setRecentSearches(response.data.recent_searches);
    } catch (error) {
      if (error.response?.status === 401) {
        localStorage.removeItem('admin_token');
        navigate('/admin');
      }
      toast.error('Erreur de chargement');
    } finally {
      setLoading(false);
    }
  };

  const loadAllUsers = async () => {
    try {
      const response = await axios.get(`${API}/auth/admin/users`, {
        headers: getAuthHeaders()
      });
      setAllUsers(response.data.users);
      setShowAllUsers(true);
    } catch (error) {
      toast.error('Erreur de chargement');
    }
  };

  const deleteUser = async (userId, userName) => {
    if (!window.confirm(`Supprimer l'utilisateur ${userName} et toutes ses données ?`)) {
      return;
    }
    
    try {
      await axios.delete(`${API}/auth/admin/users/${userId}`, {
        headers: getAuthHeaders()
      });
      toast.success('Utilisateur supprimé');
      loadStats();
      if (showAllUsers) loadAllUsers();
    } catch (error) {
      toast.error('Erreur de suppression');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    navigate('/admin');
  };

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    return new Date(dateStr).toLocaleDateString('fr-FR', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <RefreshCw className="w-8 h-8 animate-spin text-red-500" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background" data-testid="admin-dashboard">
      {/* Header */}
      <header className="bg-red-500 text-white">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Shield className="w-8 h-8" />
            <div>
              <h1 className="font-heading font-bold text-xl">Administration</h1>
              <p className="text-red-100 text-sm">Consensus AI</p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              onClick={loadStats}
              className="text-white hover:bg-red-600"
            >
              <RefreshCw className="w-4 h-4 mr-2" />
              Actualiser
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={handleLogout}
              className="text-white hover:bg-red-600"
              data-testid="admin-logout-btn"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Déconnexion
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-card border border-border rounded-md p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-blue-500/10 rounded-md flex items-center justify-center">
                <Users className="w-5 h-5 text-blue-500" />
              </div>
              <span className="text-sm text-muted-foreground">Utilisateurs</span>
            </div>
            <div className="font-heading font-bold text-3xl">{stats?.total_users || 0}</div>
          </div>

          <div className="bg-card border border-border rounded-md p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-green-500/10 rounded-md flex items-center justify-center">
                <Search className="w-5 h-5 text-green-500" />
              </div>
              <span className="text-sm text-muted-foreground">Recherches</span>
            </div>
            <div className="font-heading font-bold text-3xl">{stats?.total_searches || 0}</div>
          </div>

          <div className="bg-card border border-border rounded-md p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-yellow-500/10 rounded-md flex items-center justify-center">
                <Lightbulb className="w-5 h-5 text-yellow-500" />
              </div>
              <span className="text-sm text-muted-foreground">Suggestions</span>
            </div>
            <div className="font-heading font-bold text-3xl">{stats?.total_suggestions || 0}</div>
          </div>

          <div className="bg-card border border-border rounded-md p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-purple-500/10 rounded-md flex items-center justify-center">
                <Star className="w-5 h-5 text-purple-500" />
              </div>
              <span className="text-sm text-muted-foreground">Watchlist</span>
            </div>
            <div className="font-heading font-bold text-3xl">{stats?.total_watchlist_items || 0}</div>
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Recent Users */}
          <div className="bg-card border border-border rounded-md p-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="font-heading font-bold text-lg flex items-center gap-2">
                <Users className="w-5 h-5 text-blue-500" />
                Utilisateurs récents
              </h2>
              <Button
                variant="outline"
                size="sm"
                onClick={loadAllUsers}
              >
                Voir tous
              </Button>
            </div>

            <div className="space-y-3">
              {recentUsers.map((user, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-3 bg-muted/30 rounded-md"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                      {user.picture ? (
                        <img src={user.picture} alt="" className="w-10 h-10 rounded-full" />
                      ) : (
                        <Users className="w-5 h-5 text-primary" />
                      )}
                    </div>
                    <div>
                      <div className="font-medium">{user.name}</div>
                      <div className="text-xs text-muted-foreground">{user.email}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-muted-foreground">
                      {formatDate(user.created_at)}
                    </span>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => deleteUser(user.user_id, user.name)}
                      className="h-8 w-8 text-destructive hover:text-destructive"
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              ))}
              {recentUsers.length === 0 && (
                <p className="text-muted-foreground text-center py-4">Aucun utilisateur</p>
              )}
            </div>
          </div>

          {/* Recent Searches */}
          <div className="bg-card border border-border rounded-md p-6">
            <h2 className="font-heading font-bold text-lg flex items-center gap-2 mb-6">
              <TrendingUp className="w-5 h-5 text-green-500" />
              Recherches récentes
            </h2>

            <div className="space-y-3 max-h-[400px] overflow-y-auto">
              {recentSearches.map((search, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-3 bg-muted/30 rounded-md"
                >
                  <div>
                    <div className="font-mono font-bold">{search.ticker}</div>
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <span>{search.asset_type}</span>
                      <span>•</span>
                      <span>{search.model}</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className={`text-xs font-medium px-2 py-1 rounded ${
                      search.recommendation?.includes('ACHETER') ? 'bg-green-500/10 text-green-500' :
                      search.recommendation?.includes('VENDRE') ? 'bg-red-500/10 text-red-500' :
                      'bg-yellow-500/10 text-yellow-500'
                    }`}>
                      {search.recommendation?.replace('_', ' ')}
                    </span>
                    <div className="text-xs text-muted-foreground mt-1">
                      {formatDate(search.created_at)}
                    </div>
                  </div>
                </div>
              ))}
              {recentSearches.length === 0 && (
                <p className="text-muted-foreground text-center py-4">Aucune recherche</p>
              )}
            </div>
          </div>
        </div>

        {/* All Users Modal */}
        {showAllUsers && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <div className="bg-card border border-border rounded-md p-6 max-w-2xl w-full max-h-[80vh] overflow-hidden">
              <div className="flex items-center justify-between mb-6">
                <h2 className="font-heading font-bold text-lg">
                  Tous les utilisateurs ({allUsers.length})
                </h2>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowAllUsers(false)}
                >
                  Fermer
                </Button>
              </div>

              <div className="space-y-3 max-h-[60vh] overflow-y-auto">
                {allUsers.map((user, index) => (
                  <div 
                    key={index}
                    className="flex items-center justify-between p-3 bg-muted/30 rounded-md"
                  >
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-primary/10 rounded-full flex items-center justify-center">
                        {user.picture ? (
                          <img src={user.picture} alt="" className="w-10 h-10 rounded-full" />
                        ) : (
                          <Users className="w-5 h-5 text-primary" />
                        )}
                      </div>
                      <div>
                        <div className="font-medium">{user.name}</div>
                        <div className="text-xs text-muted-foreground">{user.email}</div>
                        <div className="text-xs text-muted-foreground font-mono">{user.user_id}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground">
                        {formatDate(user.created_at)}
                      </span>
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => deleteUser(user.user_id, user.name)}
                        className="h-8 w-8 text-destructive hover:text-destructive"
                      >
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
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

export default AdminDashboard;

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { toast } from 'sonner';
import axios from 'axios';
import { Shield, Users, Search, Star, Lightbulb, LogOut, Trash2, RefreshCw, TrendingUp } from 'lucide-react';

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
    // eslint-disable-next-line react-hooks/exhaustive-deps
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
    } catch {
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
    } catch {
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
      <div className="fixed inset-0 grid-pattern opacity-40 pointer-events-none" />

      {/* Header */}
      <header className="glass border-b border-red-500/30 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-red-500/15 border border-red-500/30 rounded-lg flex items-center justify-center">
              <Shield className="w-4 h-4 text-red-500" />
            </div>
            <div>
              <span className="text-h3">Admin<span className="text-red-500">Panel</span></span>
            </div>
          </div>
          
          <div className="flex items-center gap-3">
            <Button variant="ghost" size="sm" onClick={loadStats} className="h-9 text-muted-foreground text-body-sm">
              <RefreshCw className="w-4 h-4 mr-2" /> Actualiser
            </Button>
            <Button variant="ghost" size="sm" onClick={handleLogout} className="h-9 text-red-400 text-body-sm" data-testid="admin-logout-btn">
              <LogOut className="w-4 h-4 mr-2" /> Déconnexion
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-8 relative z-10">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="card-base p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-blue-500/10 border border-blue-500/20 rounded-lg flex items-center justify-center">
                <Users className="w-5 h-5 text-blue-500" />
              </div>
              <span className="text-body-sm text-muted-foreground">Utilisateurs</span>
            </div>
            <div className="text-h1 text-foreground">{stats?.total_users || 0}</div>
          </div>

          <div className="card-base p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-green-500/10 border border-green-500/20 rounded-lg flex items-center justify-center">
                <Search className="w-5 h-5 text-green-500" />
              </div>
              <span className="text-body-sm text-muted-foreground">Recherches</span>
            </div>
            <div className="text-h1 text-foreground">{stats?.total_searches || 0}</div>
          </div>

          <div className="card-base p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-yellow-500/10 border border-yellow-500/20 rounded-lg flex items-center justify-center">
                <Lightbulb className="w-5 h-5 text-yellow-500" />
              </div>
              <span className="text-body-sm text-muted-foreground">Suggestions</span>
            </div>
            <div className="text-h1 text-foreground">{stats?.total_suggestions || 0}</div>
          </div>

          <div className="card-base p-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-purple-500/10 border border-purple-500/20 rounded-lg flex items-center justify-center">
                <Star className="w-5 h-5 text-purple-500" />
              </div>
              <span className="text-body-sm text-muted-foreground">Watchlist</span>
            </div>
            <div className="text-h1 text-foreground">{stats?.total_watchlist_items || 0}</div>
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          {/* Recent Users */}
          <div className="card-base p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-body font-semibold flex items-center gap-2">
                <Users className="w-4 h-4 text-blue-500" />
                Utilisateurs récents
              </h2>
              <Button variant="outline" size="sm" className="h-8 text-body-sm" onClick={loadAllUsers}>
                Voir tous
              </Button>
            </div>

            <div className="space-y-2">
              {recentUsers.map((user, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-primary/10 rounded-full flex items-center justify-center">
                      {user.picture ? (
                        <img src={user.picture} alt="" className="w-8 h-8 rounded-full" />
                      ) : (
                        <Users className="w-4 h-4 text-primary" />
                      )}
                    </div>
                    <div>
                      <div className="text-body font-medium">{user.name}</div>
                      <div className="text-caption text-muted-foreground">{user.email}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-mono-sm text-muted-foreground">{formatDate(user.created_at)}</span>
                    <Button variant="ghost" size="icon" onClick={() => deleteUser(user.user_id, user.name)} className="w-7 h-7 text-red-400">
                      <Trash2 className="w-3 h-3" />
                    </Button>
                  </div>
                </div>
              ))}
              {recentUsers.length === 0 && (
                <p className="text-body-sm text-muted-foreground text-center py-8">Aucun utilisateur</p>
              )}
            </div>
          </div>

          {/* Recent Searches */}
          <div className="card-base p-6">
            <h2 className="text-body font-semibold flex items-center gap-2 mb-4">
              <TrendingUp className="w-4 h-4 text-green-500" />
              Recherches récentes
            </h2>

            <div className="space-y-2 max-h-[400px] overflow-y-auto">
              {recentSearches.map((search, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg">
                  <div>
                    <div className="text-body font-semibold">{search.ticker}</div>
                    <div className="text-mono-sm text-muted-foreground mt-0.5">
                      {search.asset_type} • {search.model}
                    </div>
                  </div>
                  <div className="text-right">
                    <span className={
                      search.recommendation?.includes('ACHETER') ? 'badge-success' :
                      search.recommendation?.includes('VENDRE') ? 'badge-danger' :
                      'badge-warning'
                    }>
                      {search.recommendation?.replace('_', ' ')}
                    </span>
                    <div className="text-mono-sm text-muted-foreground mt-1">
                      {formatDate(search.created_at)}
                    </div>
                  </div>
                </div>
              ))}
              {recentSearches.length === 0 && (
                <p className="text-body-sm text-muted-foreground text-center py-8">Aucune recherche</p>
              )}
            </div>
          </div>
        </div>

        {/* All Users Modal */}
        {showAllUsers && (
          <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-50 p-4">
            <div className="card-base p-6 max-w-2xl w-full max-h-[80vh] overflow-hidden">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-h3">Tous les utilisateurs ({allUsers.length})</h2>
                <Button variant="ghost" size="sm" className="h-8 text-body-sm" onClick={() => setShowAllUsers(false)}>
                  Fermer
                </Button>
              </div>

              <div className="space-y-2 max-h-[60vh] overflow-y-auto">
                {allUsers.map((user, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-secondary/50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 bg-primary/10 rounded-full flex items-center justify-center">
                        {user.picture ? (
                          <img src={user.picture} alt="" className="w-8 h-8 rounded-full" />
                        ) : (
                          <Users className="w-4 h-4 text-primary" />
                        )}
                      </div>
                      <div>
                        <div className="text-body font-medium">{user.name}</div>
                        <div className="text-caption text-muted-foreground">{user.email}</div>
                        <div className="text-mono-sm text-muted-foreground">{user.user_id}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-mono-sm text-muted-foreground">{formatDate(user.created_at)}</span>
                      <Button variant="ghost" size="icon" onClick={() => deleteUser(user.user_id, user.name)} className="w-7 h-7 text-red-400">
                        <Trash2 className="w-3 h-3" />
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

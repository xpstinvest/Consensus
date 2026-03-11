import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { toast } from 'sonner';
import axios from 'axios';
import { 
  Shield, 
  User, 
  Lock, 
  Loader2,
  Eye,
  EyeOff
} from 'lucide-react';

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

const AdminLogin = () => {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await axios.post(`${API}/auth/admin/login`, {
        username,
        password
      });
      
      localStorage.setItem('admin_token', response.data.token);
      toast.success('Connexion admin réussie');
      navigate('/admin/dashboard');
    } catch (error) {
      toast.error('Identifiants admin incorrects');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-6" data-testid="admin-login-page">
      <div className="fixed inset-0 grid-pattern opacity-40 pointer-events-none" />
      <div className="w-full max-w-sm relative z-10">
        <div className="card-base p-8">
          <div className="flex items-center justify-center mb-8">
            <div className="w-14 h-14 bg-red-500/10 border border-red-500/20 rounded-lg flex items-center justify-center">
              <Shield className="w-7 h-7 text-red-500" />
            </div>
          </div>
          
          <h1 className="text-h1 text-center mb-2">Administration</h1>
          <p className="text-body text-muted-foreground text-center mb-8">
            Accès réservé aux administrateurs
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="text-label text-muted-foreground block mb-2">IDENTIFIANT</label>
              <div className="relative">
                <User className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  id="username"
                  type="text"
                  placeholder="Identifiant admin"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="h-11 pl-11"
                  required
                  data-testid="admin-username-input"
                />
              </div>
            </div>

            <div>
              <label className="text-label text-muted-foreground block mb-2">MOT DE PASSE</label>
              <div className="relative">
                <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="h-11 pl-11 pr-11"
                  required
                  data-testid="admin-password-input"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <Button
              type="submit"
              className="w-full h-11 bg-red-500 hover:bg-red-600 mt-6"
              disabled={loading}
              data-testid="admin-submit-btn"
            >
              {loading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  <Shield className="w-5 h-5 mr-2" />
                  Connexion Admin
                </>
              )}
            </Button>
          </form>

          <p className="text-center text-body-sm text-muted-foreground mt-8">
            <a href="/" className="text-primary hover:underline">
              Retour à l'accueil
            </a>
          </p>
        </div>
      </div>
    </div>
  );
};

export default AdminLogin;

import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { toast } from 'sonner';
import { BarChart3, Mail, Lock, User, Eye, EyeOff, Loader2, Sun, Moon, ArrowLeft, Zap } from 'lucide-react';

const Register = () => {
  const navigate = useNavigate();
  const { register, loginWithGoogle } = useAuth();
  const { theme, toggleTheme } = useTheme();
  
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (password.length < 6) {
      toast.error('Minimum 6 caractères');
      return;
    }
    setLoading(true);
    try {
      const userData = await register(email, password, name);
      toast.success('Compte créé');
      navigate('/dashboard', { state: { user: userData }, replace: true });
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex" data-testid="register-page">
      <div className="fixed inset-0 grid-pattern opacity-40 pointer-events-none" />
      
      {/* Form Panel */}
      <div className="flex-1 flex flex-col justify-center px-6 lg:px-16 relative z-10">
        <div className="max-w-sm w-full mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-12">
            <Link to="/" className="flex items-center gap-2 text-muted-foreground hover:text-primary transition-colors">
              <ArrowLeft className="w-4 h-4" />
              <span className="text-body-sm">Retour</span>
            </Link>
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground">
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>
          </div>

          {/* Logo */}
          <div className="flex items-center gap-3 mb-8">
            <div className="w-10 h-10 bg-primary/15 border border-primary/30 rounded-lg flex items-center justify-center glow">
              <BarChart3 className="w-5 h-5 text-primary" />
            </div>
            <span className="text-h2">Consensus<span className="text-primary">AI</span></span>
          </div>

          <h1 className="text-h1 mb-2">Créer un compte</h1>
          <p className="text-body text-muted-foreground mb-8">Rejoignez-nous</p>

          {/* Google */}
          <Button variant="outline" className="w-full h-11 mb-6" onClick={loginWithGoogle}>
            <svg className="w-5 h-5 mr-3" viewBox="0 0 24 24">
              <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
            Continuer avec Google
          </Button>

          <div className="relative mb-6">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-border"></div>
            </div>
            <div className="relative flex justify-center">
              <span className="bg-background px-4 text-label text-muted-foreground">OU</span>
            </div>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="text-label text-muted-foreground block mb-2">NOM</label>
              <div className="relative">
                <User className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  type="text"
                  placeholder="Jean Dupont"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="h-11 pl-11"
                  required
                  data-testid="name-input"
                />
              </div>
            </div>

            <div>
              <label className="text-label text-muted-foreground block mb-2">EMAIL</label>
              <div className="relative">
                <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  type="email"
                  placeholder="votre@email.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="h-11 pl-11"
                  required
                  data-testid="email-input"
                />
              </div>
            </div>

            <div>
              <label className="text-label text-muted-foreground block mb-2">MOT DE PASSE</label>
              <div className="relative">
                <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  type={showPassword ? 'text' : 'password'}
                  placeholder="Minimum 6 caractères"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="h-11 pl-11 pr-11"
                  required
                  minLength={6}
                  data-testid="password-input"
                />
                <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground">
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <Button type="submit" className="w-full h-11 bg-primary hover:bg-primary/90 glow mt-6" disabled={loading} data-testid="submit-register-btn">
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <><Zap className="w-5 h-5 mr-2" /> Créer mon compte</>}
            </Button>
          </form>

          <p className="text-center text-body-sm text-muted-foreground mt-8">
            Déjà un compte ? <Link to="/login" className="text-primary hover:underline">Se connecter</Link>
          </p>
        </div>
      </div>

      {/* Visual Panel */}
      <div className="hidden lg:flex flex-1 bg-card border-l border-border items-center justify-center p-12 relative">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-80 h-80 bg-primary/10 rounded-full blur-3xl" />
        <div className="text-center relative">
          <div className="w-20 h-20 bg-primary/15 border border-primary/30 rounded-xl flex items-center justify-center mx-auto mb-8 glow">
            <BarChart3 className="w-10 h-10 text-primary" />
          </div>
          <h2 className="text-h2 mb-4">Commencez gratuitement</h2>
          <p className="text-body text-muted-foreground max-w-xs">
            Créez votre compte et accédez aux analyses de consensus.
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;

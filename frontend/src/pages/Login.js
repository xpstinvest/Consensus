import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { useAuth } from '../context/AuthContext';
import { toast } from 'sonner';
import { Mail, Lock, Eye, EyeOff, Loader2, ArrowRight } from 'lucide-react';
import AuthLayout, { GoogleIcon, OrDivider } from '../components/AuthLayout';
import { getErrorMessage } from '../lib/api';

const Login = () => {
  const navigate = useNavigate();
  const { login, loginWithGoogle } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const userData = await login(email, password);
      toast.success('Connexion réussie');
      navigate('/dashboard', { state: { user: userData }, replace: true });
    } catch (error) {
      toast.error(getErrorMessage(error, 'Erreur de connexion'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout
      testId="login-page"
      title="Bon retour 👋"
      subtitle="Connectez-vous pour accéder à vos analyses."
      footer={<>Pas encore de compte ? <Link to="/register" className="text-primary font-medium hover:underline">Créer un compte</Link></>}
    >
      <Button variant="outline" className="w-full h-11 rounded-xl gap-3" onClick={loginWithGoogle}>
        <GoogleIcon /> Continuer avec Google
      </Button>

      <OrDivider />

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="email" className="text-body-sm font-medium block mb-2">Email</label>
          <div className="relative">
            <Mail className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="vous@exemple.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="h-11 pl-10 rounded-xl"
              required
              data-testid="email-input"
            />
          </div>
        </div>

        <div>
          <label htmlFor="password" className="text-body-sm font-medium block mb-2">Mot de passe</label>
          <div className="relative">
            <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              id="password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="h-11 pl-10 pr-10 rounded-xl"
              required
              data-testid="password-input"
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
              aria-label={showPassword ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}
            >
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        <Button type="submit" className="w-full h-11 rounded-xl glow mt-2 gap-2" disabled={loading} data-testid="submit-login-btn">
          {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <>Se connecter <ArrowRight className="w-4 h-4" /></>}
        </Button>
      </form>
    </AuthLayout>
  );
};

export default Login;

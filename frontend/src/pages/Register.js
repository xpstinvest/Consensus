import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { useAuth } from '../context/AuthContext';
import { toast } from 'sonner';
import { Mail, Lock, User, Eye, EyeOff, Loader2, ArrowRight } from 'lucide-react';
import AuthLayout, { GoogleIcon, OrDivider } from '../components/AuthLayout';
import { getErrorMessage } from '../lib/api';

const Register = () => {
  const navigate = useNavigate();
  const { register, loginWithGoogle } = useAuth();

  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (password.length < 6) {
      toast.error('Le mot de passe doit contenir au moins 6 caractères');
      return;
    }
    setLoading(true);
    try {
      const userData = await register(email, password, name.trim());
      toast.success('Compte créé');
      navigate('/dashboard', { state: { user: userData }, replace: true });
    } catch (error) {
      toast.error(getErrorMessage(error, 'Impossible de créer le compte'));
    } finally {
      setLoading(false);
    }
  };

  const strength = password.length === 0 ? 0 : password.length < 6 ? 1 : password.length < 10 ? 2 : 3;
  const strengthLabel = ['', 'Trop court', 'Correct', 'Solide'][strength];
  const strengthColor = ['', 'bg-red-500', 'bg-amber-500', 'bg-emerald-500'][strength];

  return (
    <AuthLayout
      testId="register-page"
      title="Créer un compte"
      subtitle="Gratuit, en moins d'une minute."
      footer={<>Déjà un compte ? <Link to="/login" className="text-primary font-medium hover:underline">Se connecter</Link></>}
    >
      <Button variant="outline" className="w-full h-11 rounded-xl gap-3" onClick={loginWithGoogle}>
        <GoogleIcon /> Continuer avec Google
      </Button>

      <OrDivider />

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="name" className="text-body-sm font-medium block mb-2">Nom</label>
          <div className="relative">
            <User className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              id="name"
              type="text"
              autoComplete="name"
              placeholder="Jean Dupont"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="h-11 pl-10 rounded-xl"
              required
              data-testid="name-input"
            />
          </div>
        </div>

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
              autoComplete="new-password"
              placeholder="Minimum 6 caractères"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="h-11 pl-10 pr-10 rounded-xl"
              required
              minLength={6}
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
          {strength > 0 && (
            <div className="flex items-center gap-3 mt-2">
              <div className="flex-1 grid grid-cols-3 gap-1">
                {[1, 2, 3].map((i) => (
                  <div key={i} className={`h-1 rounded-full ${i <= strength ? strengthColor : 'bg-secondary'}`} />
                ))}
              </div>
              <span className="text-caption text-muted-foreground font-normal w-16 text-right">{strengthLabel}</span>
            </div>
          )}
        </div>

        <Button type="submit" className="w-full h-11 rounded-xl glow mt-2 gap-2" disabled={loading} data-testid="submit-register-btn">
          {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <>Créer mon compte <ArrowRight className="w-4 h-4" /></>}
        </Button>
      </form>
    </AuthLayout>
  );
};

export default Register;

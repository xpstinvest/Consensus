import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { 
  TrendingUp, 
  Brain, 
  Clock, 
  Shield,
  ChevronRight,
  Sun,
  Moon,
  Zap,
  BarChart3,
  Globe,
  Activity,
  Target,
  Cpu
} from 'lucide-react';

const Landing = () => {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  const features = [
    {
      icon: Brain,
      title: "Multi-IA",
      description: "GPT-5.2, Gemini 3 Flash, Claude Sonnet 4.5"
    },
    {
      icon: Globe,
      title: "Recherche Live",
      description: "Consensus en temps réel sur le web"
    },
    {
      icon: Activity,
      title: "Multi-Assets",
      description: "Actions, ETF, Crypto, Obligations"
    },
    {
      icon: Target,
      title: "Horizons Flexibles",
      description: "De 1 mois à 10 ans"
    }
  ];

  const stats = [
    { value: "3", label: "MODÈLES IA", suffix: "" },
    { value: "10", label: "SUGGESTIONS", suffix: "+" },
    { value: "24", label: "DISPONIBILITÉ", suffix: "/7" },
    { value: "0", label: "FRAIS CACHÉS", suffix: "" }
  ];

  return (
    <div className="min-h-screen bg-background dark" data-testid="landing-page">
      {/* Animated background */}
      <div className="fixed inset-0 grid-pattern opacity-50 pointer-events-none" />
      
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary/20 border border-primary/30 rounded-lg flex items-center justify-center glow-primary">
              <BarChart3 className="w-5 h-5 text-primary" />
            </div>
            <span className="font-heading font-bold text-xl tracking-tight">
              Consensus<span className="text-primary">AI</span>
            </span>
          </div>
          
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              className="text-muted-foreground hover:text-foreground"
              data-testid="theme-toggle"
            >
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>
            
            {isAuthenticated ? (
              <Button 
                onClick={() => navigate('/dashboard')}
                className="btn-scale bg-primary hover:bg-primary/90 glow-primary"
                data-testid="go-to-dashboard-btn"
              >
                Dashboard
                <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            ) : (
              <div className="flex items-center gap-3">
                <Button 
                  variant="ghost"
                  onClick={() => navigate('/login')}
                  className="text-muted-foreground hover:text-foreground"
                  data-testid="login-btn"
                >
                  Connexion
                </Button>
                <Button 
                  onClick={() => navigate('/register')}
                  className="btn-scale bg-primary hover:bg-primary/90 glow-primary"
                  data-testid="register-btn"
                >
                  <Zap className="w-4 h-4 mr-2" />
                  Commencer
                </Button>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 lg:py-32 relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div className="space-y-8">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 border border-primary/20 text-primary rounded-full font-mono text-xs uppercase tracking-widest">
                <span className="w-2 h-2 bg-primary rounded-full pulse-live" />
                Analyse en temps réel
              </div>
              
              <h1 className="font-heading font-bold text-4xl sm:text-5xl lg:text-6xl leading-[1.1] tracking-tight">
                Consensus Financiers
                <br />
                <span className="text-primary glow-text">Alimentés par l'IA</span>
              </h1>
              
              <p className="text-lg text-muted-foreground max-w-lg leading-relaxed">
                Générez des analyses de consensus instantanées sur n'importe quel titre financier 
                grâce à l'intelligence artificielle et la recherche web en direct.
              </p>
              
              <div className="flex flex-wrap gap-4 pt-4">
                <Button 
                  size="lg"
                  onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
                  className="btn-scale h-14 px-8 bg-primary hover:bg-primary/90 glow-primary text-base"
                  data-testid="hero-cta-btn"
                >
                  <Cpu className="w-5 h-5 mr-2" />
                  {isAuthenticated ? 'Accéder au Dashboard' : 'Démarrer Gratuitement'}
                </Button>
                <Button 
                  variant="outline" 
                  size="lg"
                  onClick={() => navigate('/login')}
                  className="h-14 px-8 border-border/50 hover:border-primary/50 hover:bg-primary/5 text-base"
                  data-testid="hero-login-btn"
                >
                  Voir la démo
                </Button>
              </div>
            </div>
            
            {/* Stats Grid */}
            <div className="grid grid-cols-2 gap-4">
              {stats.map((stat, index) => (
                <div 
                  key={index}
                  className="stat-card bg-card/50 border border-border/50 p-6 rounded-xl card-hover"
                >
                  <div className="font-heading font-bold text-4xl lg:text-5xl text-primary glow-text mb-2">
                    {stat.value}<span className="text-2xl">{stat.suffix}</span>
                  </div>
                  <div className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">
                    {stat.label}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="font-heading font-bold text-3xl lg:text-4xl mb-4">
              Technologies <span className="text-primary">Avancées</span>
            </h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Une suite complète d'outils pour analyser les consensus de marché
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <div 
                key={index}
                className="group bg-card/30 border border-border/50 p-6 rounded-xl card-hover"
              >
                <div className="w-12 h-12 bg-primary/10 border border-primary/20 rounded-lg flex items-center justify-center mb-4 group-hover:glow-primary transition-all duration-300">
                  <feature.icon className="w-6 h-6 text-primary" />
                </div>
                <h3 className="font-heading font-semibold text-lg mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="relative bg-card/30 border border-border/50 rounded-2xl p-12 text-center overflow-hidden">
            {/* Background glow */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-primary/10 rounded-full blur-3xl pointer-events-none" />
            
            <div className="relative">
              <div className="w-16 h-16 bg-primary/10 border border-primary/20 rounded-xl flex items-center justify-center mx-auto mb-6 glow-primary">
                <Shield className="w-8 h-8 text-primary" />
              </div>
              <h2 className="font-heading font-bold text-3xl mb-4">
                Prêt à <span className="text-primary">Commencer</span> ?
              </h2>
              <p className="text-muted-foreground max-w-xl mx-auto mb-8">
                Rejoignez les investisseurs qui utilisent l'IA pour prendre des décisions éclairées.
              </p>
              <Button 
                size="lg"
                onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
                className="btn-scale h-14 px-10 bg-primary hover:bg-primary/90 glow-primary text-base"
                data-testid="cta-btn"
              >
                <Zap className="w-5 h-5 mr-2" />
                {isAuthenticated ? 'Aller au Dashboard' : 'Créer un Compte Gratuit'}
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border/40 py-8">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-primary" />
            <span className="font-heading font-semibold">Consensus<span className="text-primary">AI</span></span>
          </div>
          <p className="text-sm text-muted-foreground font-mono">
            © 2024 ConsensusAI. Tous droits réservés.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;

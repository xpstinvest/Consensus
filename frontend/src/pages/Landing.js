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
  Globe
} from 'lucide-react';

const Landing = () => {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  const features = [
    {
      icon: Brain,
      title: "Multi-IA Analysis",
      description: "Choisissez entre GPT-5.2, Gemini 3 Flash ou Claude Sonnet 4.5 pour vos analyses"
    },
    {
      icon: Globe,
      title: "Recherche Web en Direct",
      description: "Accédez aux consensus les plus récents grâce à la recherche web en temps réel"
    },
    {
      icon: TrendingUp,
      title: "Tous Types d'Actifs",
      description: "Actions, ETF, Crypto, Obligations - analysez n'importe quel titre financier"
    },
    {
      icon: Clock,
      title: "Horizons Flexibles",
      description: "Court, moyen ou long terme - adaptez l'analyse à votre stratégie"
    }
  ];

  const stats = [
    { value: "3", label: "Modèles IA" },
    { value: "4", label: "Types d'Actifs" },
    { value: "3", label: "Horizons" },
    { value: "24/7", label: "Disponibilité" }
  ];

  return (
    <div className="min-h-screen bg-background noise-overlay" data-testid="landing-page">
      {/* Header */}
      <header className="glass border-b border-border/40 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 bg-primary rounded-md flex items-center justify-center">
              <BarChart3 className="w-6 h-6 text-primary-foreground" />
            </div>
            <span className="font-heading font-bold text-xl">Consensus AI</span>
          </div>
          
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleTheme}
              data-testid="theme-toggle"
            >
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>
            
            {isAuthenticated ? (
              <Button 
                onClick={() => navigate('/dashboard')}
                className="btn-scale"
                data-testid="go-to-dashboard-btn"
              >
                Dashboard
                <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            ) : (
              <div className="flex items-center gap-2">
                <Button 
                  variant="ghost"
                  onClick={() => navigate('/login')}
                  data-testid="login-btn"
                >
                  Connexion
                </Button>
                <Button 
                  onClick={() => navigate('/register')}
                  className="btn-scale"
                  data-testid="register-btn"
                >
                  Commencer
                  <ChevronRight className="w-4 h-4 ml-1" />
                </Button>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-24 lg:py-32">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div className="space-y-8">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary rounded-full font-mono text-sm uppercase tracking-widest">
                <Zap className="w-4 h-4" />
                Analyse IA en temps réel
              </div>
              
              <h1 className="font-heading font-black text-4xl sm:text-5xl lg:text-6xl leading-tight">
                Consensus Financiers
                <span className="text-primary"> Intelligents</span>
              </h1>
              
              <p className="text-lg text-muted-foreground max-w-lg">
                Générez des analyses de consensus instantanées sur n'importe quel titre financier 
                grâce à l'intelligence artificielle et la recherche web en direct.
              </p>
              
              <div className="flex flex-wrap gap-4">
                <Button 
                  size="lg"
                  onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
                  className="btn-scale h-12 px-8"
                  data-testid="hero-cta-btn"
                >
                  {isAuthenticated ? 'Accéder au Dashboard' : 'Essayer Gratuitement'}
                  <ChevronRight className="w-5 h-5 ml-2" />
                </Button>
                <Button 
                  variant="outline" 
                  size="lg"
                  onClick={() => navigate('/login')}
                  className="h-12 px-8"
                  data-testid="hero-login-btn"
                >
                  En savoir plus
                </Button>
              </div>
            </div>
            
            {/* Stats Grid */}
            <div className="grid grid-cols-2 gap-4">
              {stats.map((stat, index) => (
                <div 
                  key={index}
                  className="bg-card border border-border p-6 rounded-md hover:border-primary/50 transition-colors duration-300"
                >
                  <div className="font-heading font-black text-4xl text-primary mb-2">
                    {stat.value}
                  </div>
                  <div className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
                    {stat.label}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-muted/30">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="font-heading font-bold text-3xl lg:text-4xl mb-4">
              Fonctionnalités Puissantes
            </h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Une suite complète d'outils pour analyser et comprendre les consensus de marché
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <div 
                key={index}
                className="bg-card border border-border p-6 rounded-md hover:shadow-md transition-shadow duration-300 group"
              >
                <div className="w-12 h-12 bg-primary/10 rounded-md flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors duration-300">
                  <feature.icon className="w-6 h-6 text-primary" />
                </div>
                <h3 className="font-heading font-bold text-lg mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24">
        <div className="max-w-7xl mx-auto px-6">
          <div className="bg-card border border-border rounded-md p-12 text-center">
            <Shield className="w-16 h-16 text-primary mx-auto mb-6" />
            <h2 className="font-heading font-bold text-3xl mb-4">
              Prêt à Commencer ?
            </h2>
            <p className="text-muted-foreground max-w-xl mx-auto mb-8">
              Rejoignez des milliers d'investisseurs qui utilisent l'IA pour prendre des décisions éclairées.
            </p>
            <Button 
              size="lg"
              onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
              className="btn-scale h-12 px-8"
              data-testid="cta-btn"
            >
              {isAuthenticated ? 'Aller au Dashboard' : 'Créer un Compte Gratuit'}
              <ChevronRight className="w-5 h-5 ml-2" />
            </Button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-primary" />
            <span className="font-heading font-bold">Consensus AI</span>
          </div>
          <p className="text-sm text-muted-foreground">
            © 2024 Consensus AI. Tous droits réservés.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;

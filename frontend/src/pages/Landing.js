import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { 
  TrendingUp, 
  Brain, 
  Activity,
  Shield,
  ChevronRight,
  Sun,
  Moon,
  Zap,
  BarChart3,
  Globe,
  Target
} from 'lucide-react';

const Landing = () => {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  const features = [
    { icon: Brain, title: "Multi-IA", desc: "GPT-5.2, Gemini 3, Claude" },
    { icon: Globe, title: "Live Search", desc: "Consensus temps réel" },
    { icon: Activity, title: "Multi-Assets", desc: "Actions, ETF, Crypto" },
    { icon: Target, title: "Horizons", desc: "1 mois à 10 ans" }
  ];

  const stats = [
    { value: "3", label: "MODÈLES IA" },
    { value: "10+", label: "SUGGESTIONS" },
    { value: "24/7", label: "DISPONIBLE" },
    { value: "0", label: "FRAIS" }
  ];

  return (
    <div className="min-h-screen bg-background" data-testid="landing-page">
      <div className="fixed inset-0 grid-pattern opacity-40 pointer-events-none" />
      
      {/* Header */}
      <header className="glass border-b border-border sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-primary/15 border border-primary/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-primary" />
            </div>
            <span className="text-h3">Consensus<span className="text-primary">AI</span></span>
          </div>
          
          <div className="flex items-center gap-3">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="text-muted-foreground">
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>
            
            {isAuthenticated ? (
              <Button onClick={() => navigate('/dashboard')} className="h-10 px-5 bg-primary hover:bg-primary/90 glow">
                Dashboard <ChevronRight className="w-4 h-4 ml-1" />
              </Button>
            ) : (
              <div className="flex items-center gap-2">
                <Button variant="ghost" onClick={() => navigate('/login')} className="h-10 text-muted-foreground">
                  Connexion
                </Button>
                <Button onClick={() => navigate('/register')} className="h-10 px-5 bg-primary hover:bg-primary/90 glow">
                  <Zap className="w-4 h-4 mr-2" /> Commencer
                </Button>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="py-24 relative">
        <div className="max-w-6xl mx-auto px-6">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div className="space-y-8">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 border border-primary/20 rounded-full">
                <span className="w-2 h-2 bg-primary rounded-full animate-pulse" />
                <span className="text-label text-primary">ANALYSE EN TEMPS RÉEL</span>
              </div>
              
              <h1 className="text-display">
                Consensus Financiers<br />
                <span className="text-primary">Alimentés par l'IA</span>
              </h1>
              
              <p className="text-body text-muted-foreground max-w-md">
                Générez des analyses de consensus instantanées sur n'importe quel titre financier 
                grâce à l'intelligence artificielle.
              </p>
              
              <div className="flex gap-4 pt-4">
                <Button 
                  onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
                  className="h-12 px-8 bg-primary hover:bg-primary/90 glow text-body"
                >
                  <Zap className="w-5 h-5 mr-2" />
                  {isAuthenticated ? 'Dashboard' : 'Démarrer'}
                </Button>
                <Button 
                  variant="outline"
                  onClick={() => navigate('/login')}
                  className="h-12 px-8 text-body"
                >
                  En savoir plus
                </Button>
              </div>
            </div>
            
            {/* Stats */}
            <div className="grid grid-cols-2 gap-4">
              {stats.map((stat, i) => (
                <div key={i} className="card-base p-6">
                  <div className="text-display text-primary mb-1">{stat.value}</div>
                  <div className="text-label text-muted-foreground">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-20">
        <div className="max-w-6xl mx-auto px-6">
          <div className="text-center mb-12">
            <h2 className="text-h1 mb-3">Technologies <span className="text-primary">Avancées</span></h2>
            <p className="text-body text-muted-foreground">Outils d'analyse de consensus</p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
            {features.map((f, i) => (
              <div key={i} className="card-interactive p-6">
                <div className="section-icon mb-4">
                  <f.icon className="w-5 h-5 text-primary" />
                </div>
                <h3 className="text-h3 mb-2">{f.title}</h3>
                <p className="text-body-sm text-muted-foreground">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20">
        <div className="max-w-6xl mx-auto px-6">
          <div className="card-base p-12 text-center relative overflow-hidden">
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-primary/10 rounded-full blur-3xl pointer-events-none" />
            <div className="relative">
              <div className="section-icon mx-auto mb-6 glow">
                <Shield className="w-6 h-6 text-primary" />
              </div>
              <h2 className="text-h1 mb-4">Prêt à <span className="text-primary">Commencer</span> ?</h2>
              <p className="text-body text-muted-foreground max-w-md mx-auto mb-8">
                Rejoignez les investisseurs qui utilisent l'IA pour leurs décisions.
              </p>
              <Button 
                onClick={() => navigate(isAuthenticated ? '/dashboard' : '/register')}
                className="h-12 px-8 bg-primary hover:bg-primary/90 glow text-body"
              >
                <Zap className="w-5 h-5 mr-2" />
                {isAuthenticated ? 'Dashboard' : 'Créer un Compte'}
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="max-w-6xl mx-auto px-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-primary" />
            <span className="text-body font-medium">ConsensusAI</span>
          </div>
          <span className="text-caption text-muted-foreground">© 2024 ConsensusAI</span>
        </div>
      </footer>
    </div>
  );
};

export default Landing;

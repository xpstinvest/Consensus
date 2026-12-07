import { Link, useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import {
  Brain, Activity, Sun, Moon, Globe, Target, ArrowRight, TrendingUp, Layers, Gem,
  GitCompare, Search, Sparkles, CheckCircle2,
} from 'lucide-react';
import Logo from '../components/Logo';

const FEATURES = [
  { icon: Brain, title: 'Multi-IA', desc: 'GPT, Gemini et Claude analysent le même titre — comparez leurs conclusions côte à côte.' },
  { icon: Globe, title: 'Données en direct', desc: 'Cours, volumes et actualités récupérés en temps réel pour chaque analyse.' },
  { icon: Activity, title: 'Analyse technique', desc: 'RSI, MACD, Bollinger, moyennes mobiles, supports et résistances calculés automatiquement.' },
  { icon: Target, title: 'Tous horizons', desc: 'Du court terme à 10 ans : un consensus adapté à votre stratégie.' },
  { icon: Layers, title: 'Tendances sectorielles', desc: 'Repérez les secteurs haussiers et baissiers du moment.' },
  { icon: Gem, title: 'Matières premières', desc: 'Or, pétrole, métaux, agriculture : cours et sentiment IA.' },
];

const STEPS = [
  { icon: Search, title: 'Choisissez un titre', desc: 'Action, ETF, crypto ou obligation — par ticker ou par nom.' },
  { icon: Sparkles, title: "L'IA analyse", desc: 'Marché, actualités et indicateurs techniques sont croisés.' },
  { icon: CheckCircle2, title: 'Décidez sereinement', desc: 'Recommandation, niveau de confiance et points clés.' },
];

/** Decorative preview of an analysis result, shown in the hero. */
const PreviewCard = () => (
  <div className="relative">
    <div className="absolute -inset-6 bg-gradient-to-tr from-primary/25 via-accent/10 to-transparent blur-3xl rounded-full" />
    <div className="relative card-base p-6 space-y-5">
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="w-14 h-14 rounded-2xl border-2 border-emerald-500/30 bg-emerald-500/10 text-emerald-500 flex flex-col items-center justify-center">
            <span className="text-xl font-bold leading-none">8</span>
            <span className="text-[8px] tracking-wider opacity-70">MARCHÉ</span>
          </div>
          <div>
            <div className="flex gap-1.5 mb-1">
              <span className="badge-neutral text-[10px]">Action</span>
              <span className="badge-neutral text-[10px]">Long terme</span>
            </div>
            <div className="text-h2">NVDA</div>
          </div>
        </div>
        <span className="badge-success"><TrendingUp className="w-3.5 h-3.5" /> ACHETER</span>
      </div>

      <svg viewBox="0 0 300 80" className="w-full h-20" aria-hidden="true">
        <defs>
          <linearGradient id="hero-area" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="hsl(var(--primary))" stopOpacity="0.35" />
            <stop offset="100%" stopColor="hsl(var(--primary))" stopOpacity="0" />
          </linearGradient>
        </defs>
        <path d="M0 62 L25 58 L50 64 L75 50 L100 54 L125 40 L150 44 L175 30 L200 34 L225 22 L250 26 L275 12 L300 8 L300 80 L0 80 Z" fill="url(#hero-area)" />
        <path d="M0 62 L25 58 L50 64 L75 50 L100 54 L125 40 L150 44 L175 30 L200 34 L225 22 L250 26 L275 12 L300 8" fill="none" stroke="hsl(var(--primary))" strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" />
      </svg>

      <div className="grid grid-cols-3 gap-2">
        {[['RSI', '58.2'], ['MACD', '+1.84'], ['Confiance', 'ÉLEVÉE']].map(([k, v]) => (
          <div key={k} className="rounded-xl bg-secondary/60 px-3 py-2">
            <div className="text-[10px] uppercase tracking-wider text-muted-foreground">{k}</div>
            <div className="text-mono font-semibold">{v}</div>
          </div>
        ))}
      </div>

      <div className="flex items-center gap-2 text-caption text-muted-foreground font-normal">
        <GitCompare className="w-3.5 h-3.5 text-primary" /> 3 modèles d'IA en accord
      </div>
    </div>
  </div>
);

const Landing = () => {
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  const primaryCta = () => navigate(isAuthenticated ? '/dashboard' : '/register');

  return (
    <div className="min-h-screen bg-background overflow-x-hidden" data-testid="landing-page">
      <div className="app-backdrop" />

      {/* Header */}
      <header className="app-header">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <Logo />
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="icon" onClick={toggleTheme} className="icon-btn" aria-label="Changer de thème">
              {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </Button>
            {isAuthenticated ? (
              <Button onClick={() => navigate('/dashboard')} className="h-10 px-5 rounded-full gap-1.5">
                Tableau de bord <ArrowRight className="w-4 h-4" />
              </Button>
            ) : (
              <>
                <Button variant="ghost" onClick={() => navigate('/login')} className="h-10 rounded-full hidden xs:inline-flex">
                  Connexion
                </Button>
                <Button onClick={() => navigate('/register')} className="h-10 px-5 rounded-full">
                  Commencer
                </Button>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="relative pt-16 pb-20 lg:pt-24 lg:pb-28">
        <div className="absolute inset-x-0 top-0 h-[520px] grid-pattern opacity-70 pointer-events-none" />
        <div className="max-w-6xl mx-auto px-6 relative">
          <div className="grid lg:grid-cols-[1.1fr_1fr] gap-14 items-center">
            <div className="space-y-7 animate-fadeIn">
              <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-primary/25 bg-primary/10 text-primary text-caption">
                <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" />
                Analyse en temps réel
              </span>

              <h1 className="text-[40px] sm:text-[56px] leading-[1.05] font-bold tracking-tight">
                Le consensus financier,{' '}
                <span className="text-gradient">alimenté par l'IA.</span>
              </h1>

              <p className="text-[17px] leading-relaxed text-muted-foreground max-w-lg">
                Obtenez en quelques secondes une synthèse claire sur n'importe quel titre :
                recommandation, niveau de confiance, indicateurs techniques et avis croisé de trois IA.
              </p>

              <div className="flex flex-wrap gap-3 pt-1">
                <Button onClick={primaryCta} className="h-12 px-7 rounded-full glow text-body gap-2">
                  {isAuthenticated ? 'Ouvrir le tableau de bord' : 'Démarrer gratuitement'}
                  <ArrowRight className="w-4 h-4" />
                </Button>
                <Button variant="outline" asChild className="h-12 px-7 rounded-full text-body">
                  <a href="#fonctionnalites">Découvrir</a>
                </Button>
              </div>

              <div className="flex flex-wrap gap-x-6 gap-y-2 pt-2 text-body-sm text-muted-foreground">
                {['3 modèles d\'IA', 'Actions, ETF, crypto', 'Gratuit'].map((t) => (
                  <span key={t} className="inline-flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-primary" /> {t}
                  </span>
                ))}
              </div>
            </div>

            <div className="animate-fadeIn" style={{ animationDelay: '0.15s' }}>
              <PreviewCard />
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="fonctionnalites" className="py-20 scroll-mt-16">
        <div className="max-w-6xl mx-auto px-6">
          <div className="max-w-2xl mb-12">
            <span className="text-label text-primary">Fonctionnalités</span>
            <h2 className="text-h1 mt-3 mb-3">Tout ce qu'il faut pour analyser un marché</h2>
            <p className="text-body text-muted-foreground">Des outils pensés pour aller à l'essentiel, sans jargon inutile.</p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 stagger">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="card-interactive p-6">
                <div className="section-icon mb-5"><Icon className="w-5 h-5" /></div>
                <h3 className="text-h3 mb-2">{title}</h3>
                <p className="text-body-sm text-muted-foreground leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Steps */}
      <section className="py-20">
        <div className="max-w-6xl mx-auto px-6">
          <div className="text-center max-w-xl mx-auto mb-12">
            <span className="text-label text-primary">Comment ça marche</span>
            <h2 className="text-h1 mt-3">Trois étapes, quelques secondes</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-4">
            {STEPS.map(({ icon: Icon, title, desc }, i) => (
              <div key={title} className="card-base p-6 relative">
                <span className="absolute top-5 right-6 text-[44px] font-bold leading-none text-muted-foreground/15">0{i + 1}</span>
                <div className="logo-mark w-11 h-11 rounded-xl mb-5"><Icon className="w-5 h-5" /></div>
                <h3 className="text-h3 mb-1.5">{title}</h3>
                <p className="text-body-sm text-muted-foreground">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20">
        <div className="max-w-6xl mx-auto px-6">
          <div className="relative overflow-hidden rounded-3xl border border-border bg-card px-8 py-14 sm:px-14 text-center">
            <div className="absolute inset-0 grid-pattern opacity-60" />
            <div className="absolute -top-32 left-1/2 -translate-x-1/2 w-[36rem] h-72 bg-primary/20 rounded-full blur-3xl" />
            <div className="relative">
              <h2 className="text-h1 sm:text-[40px] sm:leading-tight font-bold mb-4">
                Prêt à <span className="text-gradient">investir plus sereinement</span> ?
              </h2>
              <p className="text-body text-muted-foreground max-w-md mx-auto mb-8">
                Rejoignez les investisseurs qui s'appuient sur l'IA pour éclairer leurs décisions.
              </p>
              <Button onClick={primaryCta} className="h-12 px-8 rounded-full glow text-body gap-2">
                {isAuthenticated ? 'Tableau de bord' : 'Créer un compte gratuit'} <ArrowRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="max-w-6xl mx-auto px-6 flex flex-col sm:flex-row gap-3 items-center justify-between">
          <Logo size="sm" />
          <p className="text-caption text-muted-foreground font-normal text-center">
            Les analyses générées par IA ne constituent pas un conseil en investissement.
          </p>
          <div className="flex items-center gap-4 text-caption text-muted-foreground font-normal">
            <Link to="/login" className="hover:text-foreground">Connexion</Link>
            <span>© {new Date().getFullYear()} ConsensusAI</span>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Landing;

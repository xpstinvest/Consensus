import { Link } from 'react-router-dom';
import { Button } from './ui/button';
import { useTheme } from '../context/ThemeContext';
import { ArrowLeft, Sun, Moon, Brain, Globe, LineChart, ShieldCheck } from 'lucide-react';
import Logo from './Logo';

export const GoogleIcon = () => (
  <svg className="w-5 h-5" viewBox="0 0 24 24" aria-hidden="true">
    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
    <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
  </svg>
);

export const OrDivider = () => (
  <div className="flex items-center gap-4 my-6">
    <div className="h-px flex-1 bg-border" />
    <span className="text-label text-muted-foreground">ou</span>
    <div className="h-px flex-1 bg-border" />
  </div>
);

const HIGHLIGHTS = [
  { icon: Brain, title: '3 modèles d\'IA', desc: 'GPT, Gemini et Claude confrontés' },
  { icon: Globe, title: 'Données en direct', desc: 'Cours et actualités en temps réel' },
  { icon: LineChart, title: 'Analyse technique', desc: 'RSI, MACD, moyennes mobiles' },
  { icon: ShieldCheck, title: 'Sans frais', desc: 'Aucun engagement' },
];

/**
 * Two-column layout shared by the login and register pages.
 */
const AuthLayout = ({ title, subtitle, children, footer, testId }) => {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-background flex" data-testid={testId}>
      <div className="app-backdrop" />

      {/* Form panel */}
      <div className="flex-1 flex flex-col px-6 lg:px-16 py-8 relative z-10">
        <div className="flex items-center justify-between max-w-md w-full mx-auto">
          <Link to="/" className="inline-flex items-center gap-2 text-body-sm text-muted-foreground hover:text-foreground transition-colors">
            <ArrowLeft className="w-4 h-4" /> Retour
          </Link>
          <Button variant="ghost" size="icon" onClick={toggleTheme} className="icon-btn" aria-label="Changer de thème">
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </Button>
        </div>

        <div className="flex-1 flex items-center">
          <div className="max-w-md w-full mx-auto py-10 animate-fadeIn">
            <Logo size="lg" />
            <h1 className="text-h1 mt-10 mb-2">{title}</h1>
            <p className="text-body text-muted-foreground mb-8">{subtitle}</p>
            {children}
            {footer && <div className="text-center text-body-sm text-muted-foreground mt-8">{footer}</div>}
          </div>
        </div>
      </div>

      {/* Visual panel */}
      <div className="hidden lg:flex flex-1 p-4">
        <div className="relative w-full rounded-3xl overflow-hidden border border-border bg-card flex flex-col justify-between p-12">
          <div className="absolute inset-0 grid-pattern opacity-60" />
          <div className="absolute -top-24 -right-24 w-96 h-96 rounded-full bg-primary/20 blur-3xl" />
          <div className="absolute -bottom-32 -left-16 w-96 h-96 rounded-full bg-accent/20 blur-3xl" />

          <div className="relative">
            <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-primary/25 bg-primary/10 text-primary text-caption">
              <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" /> Analyse en temps réel
            </span>
            <h2 className="text-[34px] leading-tight font-bold tracking-tight mt-6 max-w-md">
              Le consensus des marchés,{' '}
              <span className="text-gradient">décodé par l'IA.</span>
            </h2>
          </div>

          <div className="relative grid grid-cols-2 gap-3">
            {HIGHLIGHTS.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="rounded-2xl border border-border bg-background/60 backdrop-blur p-4">
                <div className="section-icon w-9 h-9 mb-3"><Icon className="w-4 h-4" /></div>
                <div className="text-body-sm font-semibold">{title}</div>
                <div className="text-caption text-muted-foreground font-normal">{desc}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AuthLayout;

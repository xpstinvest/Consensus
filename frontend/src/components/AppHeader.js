import { Link, NavLink, useNavigate } from 'react-router-dom';
import { Button } from './ui/button';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import {
  Sun, Moon, LogOut, User, Settings, FileSearch, ListOrdered, Database, Layers, Gem,
} from 'lucide-react';
import Logo from './Logo';

export const NAV_ITEMS = [
  { to: '/dashboard', label: 'Recherche', icon: FileSearch },
  { to: '/suggestions', label: 'Top 10', icon: ListOrdered },
  { to: '/assets', label: 'Actifs', icon: Database },
  { to: '/secteurs', label: 'Secteurs', icon: Layers },
  { to: '/matieres-premieres', label: 'Matières', icon: Gem },
];

const navClass = ({ isActive }) =>
  `nav-link ${isActive ? 'nav-link-active' : ''}`;

/**
 * Shared application header: logo, main navigation (with active state),
 * theme toggle and user menu. On small screens the navigation moves to a
 * horizontally scrollable second row.
 */
const AppHeader = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  const initials = (user?.name || user?.email || '?')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="app-header" data-testid="app-header">
      <div className="max-w-7xl mx-auto px-3 sm:px-6 h-16 flex items-center justify-between gap-3">
        <Link to="/dashboard" className="shrink-0">
          <Logo />
        </Link>

        <nav className="hidden md:flex nav-group" aria-label="Navigation principale">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} className={navClass}>
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-1">
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            className="icon-btn"
            aria-label="Changer de thème"
            data-testid="theme-toggle"
          >
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </Button>
          <NavLink
            to="/parametres"
            className={({ isActive }) => `icon-btn inline-flex items-center justify-center ${isActive ? 'text-primary bg-primary/10' : ''}`}
            aria-label="Paramètres"
          >
            <Settings className="w-4 h-4" />
          </NavLink>
          <div className="flex items-center gap-2 pl-2 ml-1 border-l border-border">
            <div className="avatar" title={user?.name || ''}>
              {user?.picture ? (
                <img src={user.picture} alt="" className="w-full h-full rounded-full object-cover" />
              ) : user ? (
                <span>{initials}</span>
              ) : (
                <User className="w-4 h-4" />
              )}
            </div>
            <span className="text-body-sm font-medium hidden xl:block max-w-[140px] truncate">{user?.name}</span>
            <Button
              variant="ghost"
              size="icon"
              onClick={handleLogout}
              className="icon-btn hover:text-red-500"
              aria-label="Se déconnecter"
              data-testid="logout-btn"
            >
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </div>

      {/* Mobile navigation */}
      <nav className="md:hidden border-t border-border/60 overflow-x-auto no-scrollbar" aria-label="Navigation mobile">
        <div className="flex gap-1 px-3 py-2 w-max">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} className={navClass}>
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </div>
      </nav>
    </header>
  );
};

export default AppHeader;

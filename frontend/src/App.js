import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider } from './context/AuthContext';
import { Toaster } from './components/ui/sonner';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Suggestions from './pages/Suggestions';
import AssetsPage from './pages/AssetsPage';
import SectorsPage from './pages/SectorsPage';
import SettingsPage from './pages/SettingsPage';
import CommoditiesPage from './pages/CommoditiesPage';
import AuthCallback from './pages/AuthCallback';
import AdminLogin from './pages/AdminLogin';
import AdminDashboard from './pages/AdminDashboard';
import './App.css';

// Router wrapper to handle OAuth callback
const AppRouter = () => {
  const location = useLocation();
  
  // Check URL fragment (not query params) for session_id - must be synchronous during render
  if (location.hash?.includes('session_id=')) {
    return <AuthCallback />;
  }
  
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/suggestions" element={<Suggestions />} />
      <Route path="/assets" element={<AssetsPage />} />
      <Route path="/secteurs" element={<SectorsPage />} />
      <Route path="/parametres" element={<SettingsPage />} />
      <Route path="/matieres-premieres" element={<CommoditiesPage />} />
      <Route path="/admin" element={<AdminLogin />} />
      <Route path="/admin/dashboard" element={<AdminDashboard />} />
    </Routes>
  );
};

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <AppRouter />
        </BrowserRouter>
        <Toaster position="top-right" richColors />
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;


import React, { useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { RouteProvider } from './context/RouteContext';
import Header from './components/common/Header';
import Footer from './components/common/Footer';
import LoadingSpinner from './components/common/LoadingSpinner';
import HomePage from './pages/Home';
import Dashboard from './pages/Dashboard';
import RouteSelection from './pages/RouteSelection';
import Profile from './pages/Profile';
import Login from './pages/Login';
import Register from './pages/Register';
import { MOCK_ROUTES } from './utils/constants';

// Main App Content Component
const AppContent = () => {
  const { user, loading, currentPage, setLoading } = useAuth();

  // Simulate loading
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 1000);
    return () => clearTimeout(timer);
  }, [setLoading]);

  const renderPage = () => {
    if (loading) return <LoadingSpinner />;
    
    if (!user) {
      switch (currentPage) {
        case 'login': return <Login />;
        case 'register': return <Register />;
        default: return <HomePage />;
      }
    }
    
    switch (currentPage) {
      case 'dashboard': return <Dashboard />;
      case 'routes': return <RouteSelection />;
      case 'profile': return <Profile />;
      case 'home':
      default: return <HomePage />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 font-sans antialiased flex flex-col">
      <Header />
      <main className="flex-grow p-4 md:p-8">
        {renderPage()}
      </main>
      <Footer />
    </div>
  );
};

// Main App Component with Providers
export default function App() {
  return (
    <AuthProvider>
      <RouteProvider>
        <AppContent />
      </RouteProvider>
    </AuthProvider>
  );
}

import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { RouteProvider } from './context/RouteContext';
import Header from './components/common/Header';
import Footer from './components/common/Footer';
import HomePage from './pages/Home';
import Dashboard from './pages/Dashboard';
import RouteSelection from './pages/RouteSelection';
import Profile from './pages/Profile';
import Login from './pages/Login';
import Register from './pages/Register';
import TravelCalculator from './pages/TravelCalculator';

const App = () => {
  return (
    <Router>
      <AuthProvider>
        <RouteProvider>
          <div className="min-h-screen bg-neutral-100 font-sans antialiased flex flex-col">
            <Header />
            <main className="flex-grow p-4 md:p-8">
              <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/routes" element={<RouteSelection />} />
                <Route path="/calculator" element={<TravelCalculator />} />
                <Route path="/profile" element={<Profile />} />
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
              </Routes>
            </main>
            <Footer />
          </div>
        </RouteProvider>
      </AuthProvider>
    </Router>
  );
};

export default App;

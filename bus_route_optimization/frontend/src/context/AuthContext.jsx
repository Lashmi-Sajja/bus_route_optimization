import React, { createContext, useContext, useState } from 'react';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState('home');

  const handleSignIn = (action) => {
    if (action === 'login') {
      setCurrentPage('login');
    } else if (action === 'register') {
      setCurrentPage('register');
    }
  };

  const handleSignOut = async () => {
    setUser(null);
    setCurrentPage('home');
  };

  const value = {
    user,
    setUser,
    loading,
    setLoading,
    currentPage,
    setCurrentPage,
    handleSignIn,
    handleSignOut
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
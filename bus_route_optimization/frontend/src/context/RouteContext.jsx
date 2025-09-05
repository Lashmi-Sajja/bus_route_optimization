import React, { createContext, useContext, useState } from 'react';

const RouteContext = createContext(null);

export const useRoutes = () => {
  const context = useContext(RouteContext);
  if (!context) {
    throw new Error('useRoutes must be used within a RouteProvider');
  }
  return context;
};

export const RouteProvider = ({ children }) => {
  const [routes, setRoutes] = useState([]);

  const addRoute = async (routeData) => {
    const newRoute = {
      id: Date.now().toString(),
      ...routeData,
      createdAt: new Date()
    };
    setRoutes(prev => [...prev, newRoute]);
  };

  const deleteRoute = async (routeId) => {
    setRoutes(prev => prev.filter(route => route.id !== routeId));
  };

  const value = {
    routes,
    setRoutes,
    addRoute,
    deleteRoute
  };

  return (
    <RouteContext.Provider value={value}>
      {children}
    </RouteContext.Provider>
  );
};
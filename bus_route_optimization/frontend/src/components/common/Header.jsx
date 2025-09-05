import React from 'react';
import { Home, Bus, Route, User, LogIn, LayoutDashboard } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const Header = () => {
  const { user, handleSignOut, currentPage, setCurrentPage } = useAuth();

  const NavButton = ({ page, icon: Icon, label }) => (
    <button
      onClick={() => setCurrentPage(page)}
      className={`flex items-center space-x-2 py-2 px-4 rounded-xl transition-all duration-300 ${
        currentPage === page 
          ? 'bg-blue-600 text-white shadow-lg' 
          : 'text-gray-700 hover:bg-gray-200'
      }`}
    >
      <Icon className="w-5 h-5" />
      <span className="font-medium hidden md:inline">{label}</span>
    </button>
  );

  return (
    <header className="bg-white shadow-sm sticky top-0 z-40">
      <nav className="container mx-auto p-4 flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <Bus className="w-8 h-8 text-blue-600" />
          <h1 className="text-xl md:text-2xl font-bold text-gray-800">Campus Transit</h1>
        </div>
        <div className="flex items-center space-x-2 md:space-x-4">
          <NavButton page="home" icon={Home} label="Home" />
          {user && (
            <>
              <NavButton page="dashboard" icon={LayoutDashboard} label="Dashboard" />
              <NavButton page="routes" icon={Route} label="Routes" />
              <NavButton page="profile" icon={User} label="Profile" />
            </>
          )}
          {user ? (
            <button 
              onClick={handleSignOut} 
              className="flex items-center space-x-2 py-2 px-4 rounded-xl bg-gray-200 text-gray-700 hover:bg-gray-300 transition-colors"
            >
              <LogIn className="w-5 h-5" />
              <span className="font-medium hidden md:inline">Sign Out</span>
            </button>
          ) : (
            <NavButton page="login" icon={LogIn} label="Login" />
          )}
        </div>
      </nav>
    </header>
  );
};

export default Header;
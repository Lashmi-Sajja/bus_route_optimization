import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { Home, Bus, Route, User, LogIn, LayoutDashboard, Menu, X } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import Button from './Button';

const Header = () => {
  const { user, handleSignOut } = useAuth();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const NavButton = ({ to, icon: Icon, label, onClick }) => (
    <NavLink
      to={to}
      onClick={onClick}
      className={({ isActive }) =>
        `flex items-center space-x-2 py-2 px-4 rounded-md transition-all duration-300 ${
          isActive
            ? 'bg-primary/10 text-primary'
            : 'text-neutral-300 hover:bg-neutral-200/50'
        }`
      }
    >
      <Icon className="w-5 h-5" />
      <span className="font-medium">{label}</span>
    </NavLink>
  );

  return (
    <header className="bg-white border-b border-neutral-200 sticky top-0 z-40">
      <nav className="container mx-auto p-4 flex justify-between items-center">
        <div className="flex items-center space-x-2">
          <Bus className="w-8 h-8 text-primary" />
          <h1 className="text-xl md:text-2xl font-bold text-neutral-300">Campus Transit</h1>
        </div>
        <div className="hidden md:flex items-center space-x-2 md:space-x-4">
          <NavButton to="/" icon={Home} label="Home" />
          <NavButton to="/calculator" icon={Clock} label="Calculator" />
          {user && (
            <>
              <NavButton to="/dashboard" icon={LayoutDashboard} label="Dashboard" />
              <NavButton to="/routes" icon={Route} label="Routes" />
              <NavButton to="/profile" icon={User} label="Profile" />
            </>
          )}
          {user ? (
            <Button
              onClick={handleSignOut}
              variant="secondary"
            >
              <LogIn className="w-5 h-5" />
              <span className="font-medium hidden md:inline">Sign Out</span>
            </Button>
          ) : (
            <NavButton to="/login" icon={LogIn} label="Login" />
          )}
        </div>
        <div className="md:hidden">
          <Button
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            variant="icon"
            aria-label="Toggle menu"
            aria-expanded={isMenuOpen}
            aria-controls="mobile-menu"
          >
            {isMenuOpen ? <X /> : <Menu />}
          </Button>
        </div>
      </nav>
      {isMenuOpen && (
        <div className="md:hidden" id="mobile-menu">
          <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3">
            <NavButton to="/" icon={Home} label="Home" onClick={() => setIsMenuOpen(false)} />
            <NavButton to="/calculator" icon={Clock} label="Calculator" onClick={() => setIsMenuOpen(false)} />
            {user && (
              <>
                <NavButton to="/dashboard" icon={LayoutDashboard} label="Dashboard" onClick={() => setIsMenuOpen(false)} />
                <NavButton to="/routes" icon={Route} label="Routes" onClick={() => setIsMenuOpen(false)} />
                <NavButton to="/profile" icon={User} label="Profile" onClick={() => setIsMenuOpen(false)} />
              </>
            )}
            {user ? (
              <Button
                onClick={() => { handleSignOut(); setIsMenuOpen(false); }}
                variant="secondary"
                fullWidth
              >
                <LogIn className="w-5 h-5" />
                <span>Sign Out</span>
              </Button>
            ) : (
              <NavButton to="/login" icon={LogIn} label="Login" onClick={() => setIsMenuOpen(false)} />
            )}
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Button from '../common/Button';

const LoginForm = () => {
  const { setUser } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    
    if (!email || !password) {
      setError('Email and password are required.');
      return;
    }

    // Mock login - in real app, this would be Firebase auth
    try {
      const mockUser = { uid: 'mock-user-id', email };
      setUser(mockUser);
      navigate('/dashboard');
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="max-w-md w-full p-8 space-y-6 bg-white rounded-md shadow-md">
      <h2 className="text-h2 font-bold text-center text-neutral-300">Sign In</h2>
      <p className="text-center text-neutral-300">Enter your credentials to access your dashboard.</p>
      
      {error && (
        <div className="bg-danger/10 text-danger p-3 rounded-md border border-danger/20">
          {error}
        </div>
      )}
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="text-sm font-medium text-neutral-300">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 block w-full px-4 py-2 bg-neutral-100 border border-neutral-200 rounded-md shadow-sm focus:ring-primary focus:border-primary"
            required
          />
        </div>
        <div>
          <label className="text-sm font-medium text-neutral-300">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 block w-full px-4 py-2 bg-neutral-100 border border-neutral-200 rounded-md shadow-sm focus:ring-primary focus:border-primary"
            required
          />
        </div>
        <Button type="submit" fullWidth>
          Sign In
        </Button>
      </form>
      
      <div className="text-center text-sm text-neutral-300">
        <p>
          Don't have an account? 
          <span 
            onClick={() => navigate('/register')} 
            className="text-primary font-medium cursor-pointer hover:underline ml-1"
          >
            Register here
          </span>
        </p>
      </div>
    </div>
  );
};

export default LoginForm;
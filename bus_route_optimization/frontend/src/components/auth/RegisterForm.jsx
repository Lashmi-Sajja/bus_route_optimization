import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';

const RegisterForm = () => {
  const { handleSignIn, setUser, setCurrentPage } = useAuth();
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

    // Mock registration - in real app, this would be Firebase auth
    try {
      const mockUser = { uid: 'new-mock-user-id', email };
      setUser(mockUser);
      setCurrentPage('dashboard');
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="max-w-md w-full p-8 space-y-6 bg-white rounded-2xl shadow-2xl">
      <h2 className="text-3xl font-bold text-center text-gray-800">Sign Up</h2>
      <p className="text-center text-gray-600">Create an account to get started.</p>
      
      {error && (
        <div className="bg-red-100 text-red-700 p-3 rounded-xl border border-red-200">
          {error}
        </div>
      )}
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="text-sm font-medium text-gray-700">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 block w-full px-4 py-2 bg-gray-50 border border-gray-300 rounded-xl shadow-sm focus:ring-blue-500 focus:border-blue-500"
            required
          />
        </div>
        <div>
          <label className="text-sm font-medium text-gray-700">Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 block w-full px-4 py-2 bg-gray-50 border border-gray-300 rounded-xl shadow-sm focus:ring-blue-500 focus:border-blue-500"
            required
          />
        </div>
        <button 
          type="submit" 
          className="w-full py-2 px-4 border border-transparent rounded-xl shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
        >
          Sign Up
        </button>
      </form>
      
      <div className="text-center text-sm text-gray-600">
        <p>
          Already have an account? 
          <span 
            onClick={() => handleSignIn('login')} 
            className="text-blue-600 font-medium cursor-pointer hover:underline ml-1"
          >
            Login here
          </span>
        </p>
      </div>
    </div>
  );
};

export default RegisterForm;
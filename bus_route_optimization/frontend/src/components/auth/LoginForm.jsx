import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Button from '../common/Button';
import styles from './LoginForm.module.css'; // New import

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
    <div className={styles.loginContainer}> {/* Apply loginContainer class */}
      <div className={styles.loginCard}> {/* Apply loginCard class */}
        <h2 className={styles.title}>Welcome Back!</h2> {/* Apply title class */}
        <p className={styles.subtitle}>Sign in to your account</p> {/* Apply subtitle class */}
        
        {error && (
          <div className="bg-danger/10 text-danger p-3 rounded-md border border-danger/20">
            {error}
          </div>
        )}
        
        <form onSubmit={handleSubmit} className={styles.form}> {/* Apply form class */}
          <div className={styles.inputGroup}> {/* Apply inputGroup class */}
            <label className={styles.label}>Email</label> {/* Apply label class */}
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={styles.input} {/* Apply input class */}
              required
            />
          </div>
          <div className={styles.inputGroup}> {/* Apply inputGroup class */}
            <label className={styles.label}>Password</label> {/* Apply label class */}
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={styles.input} {/* Apply input class */}
              required
            />
          </div>
          <Button type="submit" fullWidth className={styles.button}> {/* Apply button class */}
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
    </div>
  );
};

export default LoginForm;
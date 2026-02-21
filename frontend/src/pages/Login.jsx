import React, { useState, useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { authAPI } from '../api/api';
import '../styles/Auth.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useContext(AuthContext);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    // Validate input
    if (!email.trim() || !password.trim()) {
      setError('Please enter both email and password.');
      setLoading(false);
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setError('Please enter a valid email address.');
      setLoading(false);
      return;
    }

    if (password.length < 6) {
      setError('Password must be at least 6 characters long.');
      setLoading(false);
      return;
    }

    try {
      console.log('[LOGIN] Starting login process for:', email);

      // Login via API for all users (admin and student)
      console.log('[LOGIN] Attempting login via API');
      console.log('[LOGIN] API endpoint:', 'http://localhost:8000/api/student/login/');
      console.log('[LOGIN] Request payload:', { email, password });

      const response = await authAPI.login({ email, password });
      console.log('[LOGIN] API response received:', response.status, response.data);

      const { token, user, student, must_change_password } = response.data;

      if (!token || !user) {
        console.error('[LOGIN] Invalid response structure:', response.data);
        setError('Invalid server response. Please try again.');
        setLoading(false);
        return;
      }

      console.log('[LOGIN] Login successful:', {
        userId: user.id,
        email: user.email,
        role: user.role,
        hasStudent: !!student,
        mustChangePassword: must_change_password
      });

      login(user, token, student);

      // Verify localStorage was set
      const storedUser = localStorage.getItem('user');
      const storedToken = localStorage.getItem('authToken');

      console.log('[LOGIN] After login() call - localStorage:', {
        userStored: !!storedUser,
        tokenStored: !!storedToken,
        user: storedUser ? JSON.parse(storedUser) : null,
      });

      if (!storedUser || !storedToken) {
        console.error('[LOGIN] CRITICAL: localStorage not set after login!');
        setError('Login failed: Could not store credentials');
        setLoading(false);
        return;
      }

      // Use a small timeout to ensure state is updated
      console.log('[LOGIN] Navigating after login...');
      setTimeout(() => {
        // Redirect based on role
        if (user.role === 'student') {
          if (must_change_password) {
            console.log('[LOGIN] Redirecting to change password');
            navigate('/change-password');
          } else {
            console.log('[LOGIN] Navigating to student dashboard');
            navigate('/student/dashboard');
          }
        } else if (user.role === 'admin') {
          console.log('[LOGIN] Navigating to admin dashboard');
          navigate('/admin/dashboard');
        } else {
          console.warn('[LOGIN] Unknown user role:', user.role);
          navigate('/');
        }
      }, 100);
    } catch (err) {
      console.error('[LOGIN] Error occurred:', {
        message: err.message,
        status: err.response?.status,
        statusText: err.response?.statusText,
        data: err.response?.data,
        errorField: err.response?.data?.error,
        fullError: err
      });

      // Determine error message
      let errorMessage = 'Login failed. Please try again.';

      if (err.response?.status === 401) {
        errorMessage = 'Invalid email or password.';
      } else if (err.response?.data?.error) {
        errorMessage = err.response.data.error;
      } else if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail;
      } else if (err.message === 'Network Error' || err.code === 'ERR_NETWORK') {
        errorMessage = 'Cannot connect to server. Please check if the backend is running on http://localhost:8000';
      } else if (err.request && !err.response) {
        errorMessage = 'No response from server. Please check your internet connection.';
      }

      setError(errorMessage);
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        {/* Left Side - Graphics */}
        <div className="auth-left">
          <div className="welcome-text">
            <h1>WELCOME BACK</h1>
            <div className="divider-line"></div>
            <p className="description">
              Seamlessly manage your academic leave requests.
              Log in to access your dashboard and track your status.
            </p>
          </div>

          <div className="graphic-overlay"></div>
        </div>

        {/* Right Side - Form */}
        <div className="auth-right">
          <div className="login-form-container">
            <Link to="/" className="back-home-link">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="19" y1="12" x2="5" y2="12"></line>
                <polyline points="12 19 5 12 12 5"></polyline>
              </svg>
              <span>Back to Home</span>
            </Link>
            <h2>Login Account</h2>
            <p className="form-subtitle">Enter your credentials to access your account</p>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <input
                  type="email"
                  id="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  placeholder="Email ID"
                  className="modern-input"
                />
              </div>

              <div className="form-group">
                <input
                  type="password"
                  id="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Password"
                  className="modern-input"
                />
              </div>


              <button type="submit" disabled={loading} className="btn-modern-submit">
                {loading ? 'LOGGING IN...' : 'LOGIN'}
              </button>
            </form>

            {/* Demo credentials hint - Optional, kept for utility but styled minimally */}
            <div className="demo-hint-minimal">
              <small>Demo: john.doe@example.com / student123</small>
            </div>
          </div>
        </div>
      </div>
    </div >
  );
};

export default Login;

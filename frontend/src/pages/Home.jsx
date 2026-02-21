import React, { useContext, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import '../styles/Home.css';

const Home = () => {
  const { isAuthenticated, user, loading } = useContext(AuthContext);
  const navigate = useNavigate();

  useEffect(() => {
    if (!loading && isAuthenticated) {
      if (user?.role === 'admin') {
        navigate('/admin/dashboard');
      } else {
        navigate('/student/dashboard');
      }
    }
  }, [isAuthenticated, user, loading, navigate]);

  if (loading) {
    return (
      <div className="home-container">
        <div className="loading-spinner">Loading...</div>
      </div>
    );
  }

  return (
    <div className="home-container">
      {/* Dynamic Background Blobs */}
      <div className="bg-blob blob-1"></div>
      <div className="bg-blob blob-2"></div>
      <div className="bg-blob blob-3"></div>

      <div className="hero-card">
        <div className="home-icon-wrapper">
          <span className="home-icon">📅</span>
        </div>
        <h1 className="home-title">Student Leave Management</h1>
        <p className="home-tagline">Smart Student Leave & Attendance Management System</p>
        <p className="home-description">
          Streamline leave requests, track attendance, and manage student approvals
          efficiently with our modern, easy-to-use platform.
        </p>

        <div className="buttons-section">
          <button
            className="btn-home btn-login"
            onClick={() => navigate('/login')}
          >
            Get Started <span>&rarr;</span>
          </button>
          <button
            className="btn-home btn-explore"
            onClick={() => {
              const featuresSection = document.getElementById('features');
              featuresSection?.scrollIntoView({ behavior: 'smooth' });
            }}
          >
            Explore Features
          </button>
        </div>
      </div>

      <div id="features" className="features-grid">
        <div className="feature-card">
          <span className="feature-icon">🚀</span>
          <h3>Quick Applications</h3>
          <p>Apply for leaves in seconds with our streamlined interface and instant notifications.</p>
        </div>
        <div className="feature-card">
          <span className="feature-icon">📊</span>
          <h3>Real-time Tracking</h3>
          <p>Monitor your attendance percentage and leave status through dynamic dashboards.</p>
        </div>
        <div className="feature-card">
          <span className="feature-icon">📄</span>
          <h3>Smart Reports</h3>
          <p>Generate professional attendance summary PDFs with a single click for your records.</p>
        </div>
      </div>

      <footer className="home-footer">
        &copy; {new Date().getFullYear()} Student Leave Management System. All rights reserved.
      </footer>
    </div>
  );
};

export default Home;

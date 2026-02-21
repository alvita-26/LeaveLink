import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { authAPI } from '../api/api';
import '../styles/Auth.css';

const Register = () => {
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    register_number: '',
    phone_number: '',
    department: '',
    semester: '',
    parent_name: '',
    parent_email: '',
    parent_phone: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const departments = [
    { value: 'bba', label: 'BBA' },
    { value: 'bca', label: 'BCA' },
    { value: 'bcom', label: 'BCOM' },
    { value: 'bsw', label: 'BSW' },
    { value: 'bsc_physics', label: 'Bsc Physics' },
    { value: 'bsc_mathematics', label: 'Bsc Mathematics' },
  ];

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    const {
      first_name, last_name, email, password, register_number,
      phone_number, department, semester, parent_name, parent_email, parent_phone
    } = formData;

    if (!first_name.trim() || !last_name.trim() || !email.trim() || !password.trim() ||
      !register_number.trim() || !phone_number.trim() || !department || !semester ||
      !parent_name.trim() || !parent_email.trim() || !parent_phone.trim()) {
      setError('All fields are required.');
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setError('Please enter a valid student email address.');
      return;
    }

    if (!emailRegex.test(parent_email)) {
      setError('Please enter a valid parent email address.');
      return;
    }

    if (password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }

    const phoneRegex = /^\d{10}$/;
    if (!phoneRegex.test(phone_number)) {
      setError('Student phone number must be 10 digits.');
      return;
    }

    if (!phoneRegex.test(parent_phone)) {
      setError('Parent phone number must be 10 digits.');
      return;
    }

    setLoading(true);

    try {
      const data = {
        ...formData,
        semester: parseInt(formData.semester),
      };

      console.log('Submitting registration data:', data);
      const response = await authAPI.register(data);
      console.log('Registration successful:', response.data);
      navigate('/login');
    } catch (err) {
      console.error('Registration error full:', err);
      console.error('Response data:', err.response?.data);
      console.error('Response status:', err.response?.status);

      const errorMsg = err.response?.data;
      let displayError = 'Registration failed. Please try again.';

      if (errorMsg) {
        if (typeof errorMsg === 'string') {
          displayError = errorMsg;
        } else if (typeof errorMsg === 'object') {
          // Try to extract the first error message
          const errorKeys = Object.keys(errorMsg);
          if (errorKeys.length > 0) {
            const firstKey = errorKeys[0];
            const firstError = errorMsg[firstKey];
            if (Array.isArray(firstError)) {
              displayError = firstError[0];
            } else {
              displayError = firstError;
            }
          }
        }
      }

      setError(displayError);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card register-card-wide">
        {/* Left Side */}
        <div className="auth-left">
          <div className="welcome-text">
            <h1>CREATE ACCOUNT</h1>
            <div className="divider-line"></div>
            <p className="description">
              Register as a student to apply for leaves and track your academic progress easily.
            </p>
          </div>
          <div className="graphic-overlay"></div>
        </div>

        {/* Right Side */}
        <div className="auth-right scrollable-right">
          <div className="register-form-container">
            <Link to="/" className="back-home-link">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="19" y1="12" x2="5" y2="12"></line>
                <polyline points="12 19 5 12 12 5"></polyline>
              </svg>
              <span>Back to Home</span>
            </Link>
            <h2>LeaveLink Registration</h2>
            <p className="form-subtitle">Fill in your details to get started</p>

            {error && <div className="error-message">{error}</div>}

            <form onSubmit={handleSubmit}>
              <div className="form-row">
                <div className="form-group">
                  <input
                    type="text"
                    name="first_name"
                    value={formData.first_name}
                    onChange={handleChange}
                    required
                    placeholder="First Name"
                    className="modern-input"
                  />
                </div>
                <div className="form-group">
                  <input
                    type="text"
                    name="last_name"
                    value={formData.last_name}
                    onChange={handleChange}
                    required
                    placeholder="Last Name"
                    className="modern-input"
                  />
                </div>
              </div>

              <div className="form-group">
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  placeholder="Email Address"
                  className="modern-input"
                />
              </div>

              <div className="form-group">
                <input
                  type="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  required
                  placeholder="Password"
                  className="modern-input"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <input
                    type="text"
                    name="register_number"
                    value={formData.register_number}
                    onChange={handleChange}
                    required
                    placeholder="Register Number"
                    className="modern-input"
                  />
                </div>
                <div className="form-group">
                  <input
                    type="tel"
                    name="phone_number"
                    value={formData.phone_number}
                    onChange={handleChange}
                    required
                    placeholder="Phone Number"
                    className="modern-input"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <select
                    name="department"
                    value={formData.department}
                    onChange={handleChange}
                    className="modern-input"
                    required
                  >
                    <option value="">Select Department</option>
                    {departments.map((dept) => (
                      <option key={dept.value} value={dept.value}>
                        {dept.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="form-group">
                  <select
                    name="semester"
                    value={formData.semester}
                    onChange={handleChange}
                    className="modern-input"
                    required
                  >
                    <option value="">Select Semester</option>
                    {[...Array(8)].map((_, i) => (
                      <option key={i + 1} value={i + 1}>
                        Semester {i + 1}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <h3 className="section-header-small">Parent Details</h3>

              <div className="form-group">
                <input
                  type="text"
                  name="parent_name"
                  value={formData.parent_name}
                  onChange={handleChange}
                  required
                  placeholder="Parent Name"
                  className="modern-input"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <input
                    type="email"
                    name="parent_email"
                    value={formData.parent_email}
                    onChange={handleChange}
                    required
                    placeholder="Parent Email"
                    className="modern-input"
                  />
                </div>
                <div className="form-group">
                  <input
                    type="tel"
                    name="parent_phone"
                    value={formData.parent_phone}
                    onChange={handleChange}
                    required
                    placeholder="Parent Phone"
                    className="modern-input"
                  />
                </div>
              </div>

              <button type="submit" disabled={loading} className="btn-modern-submit">
                {loading ? 'REGISTERING...' : 'REGISTER'}
              </button>

              <div className="form-options center-text">
                <a href="/login" className="forgot-link">Already have an account? Login</a>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Register;

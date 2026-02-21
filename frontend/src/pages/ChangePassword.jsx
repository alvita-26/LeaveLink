import React, { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { studentAPI } from '../api/api';
import '../styles/Auth.css';

const ChangePassword = () => {
    const [oldPassword, setOldPassword] = useState('');
    const [newPassword, setNewPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState(false);
    const navigate = useNavigate();
    const { user, logout } = useContext(AuthContext);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        if (newPassword !== confirmPassword) {
            setError('New passwords do not match.');
            return;
        }

        if (newPassword.length < 6) {
            setError('Password must be at least 6 characters long.');
            return;
        }

        setLoading(true);
        try {
            await studentAPI.changePassword({
                old_password: oldPassword,
                new_password: newPassword,
                confirm_password: confirmPassword
            });

            setSuccess(true);
            setTimeout(() => {
                // After changing password, we force them to re-login to ensure everything is fresh
                // and because the backend logic updated their must_change_password flag
                logout();
                navigate('/login', { state: { message: 'Password changed successfully. Please login with your new password.' } });
            }, 2000);
        } catch (err) {
            console.error("Change password error:", err);
            const backendError = err.response?.data;
            let message = 'Failed to change password.';

            if (backendError) {
                if (typeof backendError === 'object') {
                    message = Object.entries(backendError)
                        .map(([key, val]) => `${key}: ${Array.isArray(val) ? val.join(', ') : val}`)
                        .join(' | ');
                } else {
                    message = backendError;
                }
            }
            setError(message);
            setLoading(false);
        }
    };

    return (
        <div className="auth-container">
            <div className="auth-card" style={{ maxWidth: '500px' }}>
                <div className="auth-right" style={{ width: '100%' }}>
                    <div className="login-form-container">
                        <h2>Change Password</h2>
                        <p className="form-subtitle">For security, you must change your password before continuing.</p>

                        {error && <div className="error-message">{error}</div>}
                        {success && <div className="success-message" style={{ color: 'green', marginBottom: '15px' }}>Password changed! Redirecting...</div>}

                        <form onSubmit={handleSubmit}>
                            <div className="form-group">
                                <label>Current Password</label>
                                <input
                                    type="password"
                                    value={oldPassword}
                                    onChange={(e) => setOldPassword(e.target.value)}
                                    required
                                    className="modern-input"
                                    placeholder="Enter current password"
                                />
                            </div>

                            <div className="form-group">
                                <label>New Password</label>
                                <input
                                    type="password"
                                    value={newPassword}
                                    onChange={(e) => setNewPassword(e.target.value)}
                                    required
                                    className="modern-input"
                                    placeholder="Enter new password"
                                />
                            </div>

                            <div className="form-group">
                                <label>Confirm New Password</label>
                                <input
                                    type="password"
                                    value={confirmPassword}
                                    onChange={(e) => setConfirmPassword(e.target.value)}
                                    required
                                    className="modern-input"
                                    placeholder="Confirm new password"
                                />
                            </div>

                            <button type="submit" disabled={loading || success} className="btn-modern-submit">
                                {loading ? 'CHANGING...' : 'CHANGE PASSWORD'}
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ChangePassword;

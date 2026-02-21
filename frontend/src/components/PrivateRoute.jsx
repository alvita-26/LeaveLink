import React, { useContext } from 'react';
import { Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const PrivateRoute = ({ element, role }) => {
    const { loading, isAuthenticated, user } = useContext(AuthContext);

    if (loading) {
        return (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', fontSize: '1.2rem' }}>
                Loading authentication...
            </div>
        );
    }

    if (!isAuthenticated || !user) {
        return <Navigate to="/login" replace />;
    }

    // Strict role check (case-insensitive)
    if (role && user.role) {
        if (user.role.toLowerCase() !== role.toLowerCase()) {
            // Redirect to correct dashboard if role mismatch
            if (user.role.toLowerCase() === 'admin') {
                return <Navigate to="/admin/dashboard" replace />;
            } else if (user.role.toLowerCase() === 'student') {
                return <Navigate to="/student/dashboard" replace />;
            }
            return <Navigate to="/login" replace />;
        }
    }

    return element;
};

export default PrivateRoute;

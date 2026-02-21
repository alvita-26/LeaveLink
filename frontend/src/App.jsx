import React, { useContext } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthContext, AuthProvider } from './context/AuthContext';
import PrivateRoute from './components/PrivateRoute';

// Pages
import Login from './pages/Login';
import Home from './pages/Home';
import ChangePassword from './pages/ChangePassword';
import StudentDashboard from './pages/StudentDashboard';
import ApplyLeave from './pages/ApplyLeave';
import AdminDashboard from './pages/AdminDashboard';
import ParentApproval from './pages/ParentApproval';

import './App.css';

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route
        path="/change-password"
        element={<PrivateRoute element={<ChangePassword />} />}
      />

      <Route
        path="/student/dashboard"
        element={<PrivateRoute element={<StudentDashboard />} role="student" />}
      />
      <Route
        path="/student/apply-leave"
        element={<PrivateRoute element={<ApplyLeave />} role="student" />}
      />

      <Route
        path="/admin/dashboard"
        element={<PrivateRoute element={<AdminDashboard />} role="admin" />}
      />

      <Route path="/parent-approval/:token" element={<ParentApproval />} />

      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </Router>
  );
}

export default App;

import React, { createContext, useState, useEffect } from 'react';

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    // Initialize auth state from localStorage
    const initializeAuth = () => {
      try {
        const storedUser = localStorage.getItem('user');
        const storedToken = localStorage.getItem('authToken');
        const storedStudent = localStorage.getItem('student');

        if (storedUser && storedToken) {
          const parsedUser = JSON.parse(storedUser);
          setUser(parsedUser);
          setIsAuthenticated(true);

          if (storedStudent) {
            setStudent(JSON.parse(storedStudent));
          }
          console.log('✅ Auth restored for user:', parsedUser.email);
        } else {
          console.log('ℹ️ No active session found');
        }
      } catch (error) {
        console.error('❌ Error initializing auth:', error);
        localStorage.clear();
      } finally {
        setLoading(false);
      }
    };

    initializeAuth();
  }, []);

  const login = (userData, token, studentData = null) => {
    console.log('🔐 Logging in user:', userData.email);
    localStorage.setItem('user', JSON.stringify(userData));
    localStorage.setItem('authToken', token);

    setUser(userData);
    setIsAuthenticated(true);

    if (studentData) {
      localStorage.setItem('student', JSON.stringify(studentData));
      setStudent(studentData);
    }
  };

  const logout = () => {
    console.log('🔓 Logging out');
    localStorage.clear();
    setUser(null);
    setStudent(null);
    setIsAuthenticated(false);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        student,
        isAuthenticated,
        loading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

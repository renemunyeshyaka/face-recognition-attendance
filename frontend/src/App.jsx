import React, { useState, useEffect } from 'react';
import {
  createBrowserRouter,
  RouterProvider,
  Navigate
} from 'react-router-dom';
import Login from './components/Login';
import Activate from './components/Activate';
import StaffRegistration from './components/StaffRegistration';
import Attendance from './components/Attendance';
import Dashboard from './components/Dashboard';
import Reports from './components/Reports';
import Admin from './components/Admin';
import './App.css';
import { isTokenValid, clearSession } from './utils/auth';
import NotificationsBell from './components/NotificationsBell';

// Protected Route Component
const ProtectedRoute = ({ isAuthenticated, element }) => {
  return isAuthenticated ? element : <Navigate to="/" replace />;
};

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  // Check if user is already logged in on mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    const savedUser = localStorage.getItem('user');

    if (token && savedUser && isTokenValid()) {
      try {
        JSON.parse(savedUser); // Validate JSON
        setIsAuthenticated(true);
      } catch (error) {
        console.error('Error parsing user data:', error);
        clearSession();
      }
    } else {
      clearSession();
    }
    setLoading(false);
  }, []);

  const handleLoginSuccess = () => {
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    clearSession();
    setIsAuthenticated(false);
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  const router = createBrowserRouter([
    {
      path: '/',
      element: isAuthenticated
        ? <Navigate to="/dashboard" replace />
        : <Login onLoginSuccess={handleLoginSuccess} />
    },
    {
      path: '/activate',
      element: <Activate />
    },
    {
      path: '/dashboard',
      element: <ProtectedRoute isAuthenticated={isAuthenticated} element={<Dashboard />} />
    },
    {
      path: '/register',
      element: <ProtectedRoute isAuthenticated={isAuthenticated} element={<StaffRegistration />} />
    },
    {
      path: '/attendance',
      element: <ProtectedRoute isAuthenticated={isAuthenticated} element={<Attendance />} />
    },
    {
      path: '/reports',
      element: <ProtectedRoute isAuthenticated={isAuthenticated} element={<Reports />} />
    },
    {
      path: '/admin',
      element: <ProtectedRoute isAuthenticated={isAuthenticated} element={<Admin />} />
    },
    {
      path: '*',
      element: <Navigate to="/" replace />
    }
  ], {
    future: {
      v7_startTransition: true,
      v7_relativeSplatPath: true
    }
  });

  return (
    <div className="App">
      {isAuthenticated && (
      <nav className="navbar">
        <h1>Face Recognition Attendance System</h1>
        <div className="nav-links">
          <a href="/dashboard">Dashboard</a>
          <a href="/register">Register Staff</a>
          <a href="/attendance">Attendance</a>
          <a href="/reports">Reports</a>
          <a href="/admin">Admin</a>
          <NotificationsBell />
          <button onClick={handleLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </nav>
      )}

      <div className={isAuthenticated ? "container" : ""}>
        <RouterProvider router={router} />
      </div>
    </div>
  );
}

export default App;
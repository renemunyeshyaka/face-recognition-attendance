import React, { useState } from 'react';
import { login as apiLogin, register as apiRegister, verifyOTP, activateAccount } from '../api/auth';
import '../styles/Login.css';

function Login({ onLoginSuccess }) {
  const [isSignUp, setIsSignUp] = useState(false);
  const [step, setStep] = useState('login'); // 'login', 'otp', 'activate'
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    name: '',
    confirmPassword: '',
    otp: '',
    activationToken: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [pendingUserId, setPendingUserId] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    setError('');
  };

  const validateEmail = (email) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!formData.email || !formData.password) {
      setError('Please fill in all fields');
      setLoading(false);
      return;
    }

    if (!validateEmail(formData.email)) {
      setError('Please enter a valid email');
      setLoading(false);
      return;
    }

    try {
      const data = await apiLogin(formData.email, formData.password);
      // Step 1 successful: OTP sent, move to OTP verification
      setPendingUserId(data.user_id);
      setStep('otp');
      setError('');
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Login failed';
      if (err.response?.status === 403) {
        setError('Account not activated. Check your email for activation link or click "Activate Account"');
      } else {
        setError(errorMsg);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!formData.otp || formData.otp.length < 6) {
      setError('Please enter a valid OTP code');
      setLoading(false);
      return;
    }

    try {
      const data = await verifyOTP(pendingUserId, formData.otp);
      if (data.access_token) {
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        onLoginSuccess(data.user);
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'OTP verification failed');
    } finally {
      setLoading(false);
    }
  };

  const handleActivateAccount = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!formData.activationToken) {
      setError('Please enter your activation token');
      setLoading(false);
      return;
    }

    try {
      await activateAccount(formData.activationToken);
      setError('');
      alert('Account activated successfully! You can now sign in.');
      setStep('login');
      setFormData({ ...formData, activationToken: '' });
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Activation failed');
    } finally {
      setLoading(false);
    }
  };

  const handleSignUp = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!formData.name || !formData.email || !formData.password || !formData.confirmPassword) {
      setError('Please fill in all fields');
      setLoading(false);
      return;
    }

    if (!validateEmail(formData.email)) {
      setError('Please enter a valid email');
      setLoading(false);
      return;
    }

    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters');
      setLoading(false);
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      setLoading(false);
      return;
    }

    try {
      const data = await apiRegister({ name: formData.name, email: formData.email, password: formData.password });
      if (data.message) {
        setError('');
        alert('Registration successful! Please check your email for activation link.');
        setIsSignUp(false);
        setStep('login');
        setFormData({ email: '', password: '', name: '', confirmPassword: '', otp: '', activationToken: '' });
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1>Face Recognition Attendance System</h1>
          <p className="subtitle">
            {step === 'login' && !isSignUp && 'Welcome Back'}
            {step === 'login' && isSignUp && 'Create an Account'}
            {step === 'otp' && 'Enter OTP Code'}
            {step === 'activate' && 'Activate Your Account'}
          </p>
        </div>

        {/* LOGIN/SIGNUP FORM */}
        {step === 'login' && (
          <form onSubmit={isSignUp ? handleSignUp : handleLogin} className="login-form">
            {isSignUp && (
              <div className="form-group">
                <label htmlFor="name">Full Name</label>
                <input
                  type="text"
                  id="name"
                  name="name"
                  placeholder="Enter your full name"
                  value={formData.name}
                  onChange={handleInputChange}
                  disabled={loading}
                />
              </div>
            )}

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                type="email"
                id="email"
                name="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleInputChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                name="password"
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleInputChange}
                disabled={loading}
              />
            </div>

            {isSignUp && (
              <div className="form-group">
                <label htmlFor="confirmPassword">Confirm Password</label>
                <input
                  type="password"
                  id="confirmPassword"
                  name="confirmPassword"
                  placeholder="Confirm your password"
                  value={formData.confirmPassword}
                  onChange={handleInputChange}
                  disabled={loading}
                />
              </div>
            )}

            {error && <div className="error-message">{error}</div>}

            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? 'Loading...' : isSignUp ? 'Create Account' : 'Sign In'}
            </button>

            {!isSignUp && (
              <button
                type="button"
                className="toggle-btn"
                onClick={() => setStep('activate')}
                style={{ display: 'block', marginTop: '10px', textAlign: 'center' }}
              >
                Don't have activation link? Activate here
              </button>
            )}
          </form>
        )}

        {/* OTP VERIFICATION FORM */}
        {step === 'otp' && (
          <form onSubmit={handleVerifyOTP} className="login-form">
            <p style={{ color: '#666', textAlign: 'center', marginBottom: '20px' }}>
              Enter the 6-digit OTP code sent to your email
            </p>
            <div className="form-group">
              <label htmlFor="otp">OTP Code</label>
              <input
                type="text"
                id="otp"
                name="otp"
                placeholder="Enter OTP (6 digits)"
                value={formData.otp}
                onChange={handleInputChange}
                disabled={loading}
                maxLength="6"
              />
            </div>

            {error && <div className="error-message">{error}</div>}

            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? 'Verifying...' : 'Verify OTP'}
            </button>

            <button
              type="button"
              className="toggle-btn"
              onClick={() => {
                setStep('login');
                setError('');
                setFormData({ ...formData, otp: '' });
              }}
              style={{ display: 'block', marginTop: '10px', textAlign: 'center' }}
            >
              Back to Login
            </button>
          </form>
        )}

        {/* ACCOUNT ACTIVATION FORM */}
        {step === 'activate' && (
          <form onSubmit={handleActivateAccount} className="login-form">
            <p style={{ color: '#666', textAlign: 'center', marginBottom: '20px' }}>
              Paste the activation token from your email
            </p>
            <div className="form-group">
              <label htmlFor="activationToken">Activation Token</label>
              <input
                type="text"
                id="activationToken"
                name="activationToken"
                placeholder="Paste token from email"
                value={formData.activationToken}
                onChange={handleInputChange}
                disabled={loading}
              />
            </div>

            {error && <div className="error-message">{error}</div>}

            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? 'Activating...' : 'Activate Account'}
            </button>

            <button
              type="button"
              className="toggle-btn"
              onClick={() => {
                setStep('login');
                setError('');
              }}
              style={{ display: 'block', marginTop: '10px', textAlign: 'center' }}
            >
              Back to Login
            </button>
          </form>
        )}

        {/* TOGGLE AUTH TYPE */}
        {step === 'login' && (
          <div className="toggle-auth">
            <p>
              {isSignUp ? 'Already have an account?' : "Don't have an account?"}
              <button
                type="button"
                onClick={() => {
                  setIsSignUp(!isSignUp);
                  setError('');
                  setFormData({ email: '', password: '', name: '', confirmPassword: '', otp: '', activationToken: '' });
                }}
                className="toggle-btn"
                disabled={loading}
              >
                {isSignUp ? 'Sign In' : 'Sign Up'}
              </button>
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Login;

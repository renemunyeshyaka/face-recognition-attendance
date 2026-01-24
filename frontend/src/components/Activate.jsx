import React, { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { activateAccount } from '../api/auth';
import '../styles/Activate.css';

function Activate() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState('loading'); // 'loading', 'success', 'error'
  const [message, setMessage] = useState('');

  useEffect(() => {
    const activateUser = async () => {
      const token = searchParams.get('token');

      if (!token) {
        setStatus('error');
        setMessage('No activation token found in URL');
        return;
      }

      try {
        const data = await activateAccount(token);
        setStatus('success');
        setMessage(data.message || 'Account activated successfully! Redirecting to login...');
        
        // Redirect to login after 3 seconds
        setTimeout(() => {
          navigate('/');
        }, 3000);
      } catch (err) {
        setStatus('error');
        setMessage(err.response?.data?.error || err.message || 'Activation failed');
      }
    };

    activateUser();
  }, [searchParams, navigate]);

  return (
    <div className="activate-container">
      <div className="activate-card">
        {status === 'loading' && (
          <>
            <div className="spinner"></div>
            <h2>Activating your account...</h2>
            <p>Please wait while we verify your activation token.</p>
          </>
        )}

        {status === 'success' && (
          <>
            <div className="success-icon">✓</div>
            <h2>Account Activated!</h2>
            <p>{message}</p>
            <p style={{ fontSize: '12px', color: '#999', marginTop: '20px' }}>
              Redirecting to login page...
            </p>
          </>
        )}

        {status === 'error' && (
          <>
            <div className="error-icon">✕</div>
            <h2>Activation Failed</h2>
            <p>{message}</p>
            <button
              onClick={() => navigate('/')}
              className="action-btn"
            >
              Go to Login
            </button>
          </>
        )}
      </div>
    </div>
  );
}

export default Activate;

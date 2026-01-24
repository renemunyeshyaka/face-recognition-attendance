import axios from 'axios';

// Prefer CRA proxy in dev; fallback to REACT_APP_API_URL if provided
const baseURL = process.env.REACT_APP_API_URL || '/api';

const client = axios.create({
  baseURL,
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      try {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
      } catch {}
      // Optional: redirect to login if router exists
    }
    return Promise.reject(error);
  }
);

export default client;

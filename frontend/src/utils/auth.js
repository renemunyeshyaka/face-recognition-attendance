import { jwtDecode } from 'jwt-decode';

export function isTokenValid() {
  const token = localStorage.getItem('token');
  if (!token) return false;
  try {
    const decoded = jwtDecode(token);
    // exp is in seconds
    const now = Math.floor(Date.now() / 1000);
    return decoded.exp ? decoded.exp > now : true;
  } catch (e) {
    return false;
  }
}

export function clearSession() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

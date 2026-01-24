import client from './client';

export async function login(email, password) {
  // Step 1: Send email and password, get OTP requirement
  const res = await client.post('/auth/signin', { email, password });
  return res.data;
}

export async function verifyOTP(userId, otpCode) {
  // Step 2: Verify OTP and get access token
  const res = await client.post('/auth/verify-otp', { user_id: userId, otp_code: otpCode });
  return res.data;
}

export async function register({ name, email, password }) {
  const res = await client.post('/auth/signup', { name, email, password });
  return res.data;
}

export async function activateAccount(token) {
  // Activate account using token from email
  const res = await client.post('/auth/activate', { token });
  return res.data;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

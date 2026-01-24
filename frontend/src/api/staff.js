import client from './client';

export async function registerStaff(formData) {
  const res = await client.post('/staff/register', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return res.data;
}

export async function listStaff() {
  const res = await client.get('/staff');
  return res.data;
}

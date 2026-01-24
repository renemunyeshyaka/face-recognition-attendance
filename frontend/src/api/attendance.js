import client from './client';

export async function checkIn(staff_id) {
  const res = await client.post('/attendance/check-in', { staff_id });
  return res.data;
}

export async function checkOut(staff_id) {
  const res = await client.post('/attendance/check-out', { staff_id });
  return res.data;
}

export async function randomCheck({ staff_id, location = 'Main Office', verified_by = 'admin' }) {
  const res = await client.post('/attendance/random-check', { staff_id, location, verified_by });
  return res.data;
}

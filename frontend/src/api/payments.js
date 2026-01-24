import client from './client';

export async function calculatePayment(staff_id) {
  const res = await client.get(`/payments/calculate/${staff_id}`);
  return res.data;
}

import client from './client';

export async function dailyReport(date) {
  const res = await client.get('/reports/daily', { params: { date } });
  return res.data;
}

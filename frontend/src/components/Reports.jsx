import React, { useState, useEffect } from 'react';
import { listStaff } from '../api/staff';
import { calculatePayment } from '../api/payments';

const Reports = () => {
  const [staff, setStaff] = useState([]);
  const [selectedStaff, setSelectedStaff] = useState('');
  const [paymentData, setPaymentData] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchStaff();
  }, []);

  const fetchStaff = async () => {
    try {
      const data = await listStaff();
      setStaff(data.staff || data || []);
    } catch (error) {
      console.error('Error fetching staff:', error);
    }
  };

  const doCalculatePayment = async () => {
    if (!selectedStaff) return;
    setLoading(true);
    try {
      const data = await calculatePayment(selectedStaff);
      setPaymentData(data);
    } catch (error) {
      console.error('Error calculating payment:', error);
    }
    setLoading(false);
  };

  return (
    <div className="card">
      <h2>Payment Reports</h2>

      <div className="form-group">
        <label>Select Staff Member</label>
        <select 
          value={selectedStaff} 
          onChange={(e) => setSelectedStaff(e.target.value)}
        >
          <option value="">-- Select Staff --</option>
          {staff.map(member => (
            <option key={member.id} value={member.id}>
              {member.first_name} {member.last_name}
            </option>
          ))}
        </select>
      </div>

      <button onClick={doCalculatePayment} disabled={!selectedStaff || loading}>
        {loading ? 'Calculating...' : 'Calculate Payment'}
      </button>

      {paymentData && (
        <div style={{ marginTop: '2rem' }}>
          <h3>Payment Summary</h3>
          <div className="stats-grid">
            <div className="stat-card">
              <h3>{paymentData.days_worked || 0}</h3>
              <p>Days Worked</p>
            </div>
            <div className="stat-card">
              <h3>${paymentData.total_salary?.toFixed(2) || '0.00'}</h3>
              <p>Total Salary</p>
            </div>
            <div className="stat-card">
              <h3>${paymentData.meal_deductions?.toFixed(2) || '0.00'}</h3>
              <p>Meal Deductions</p>
            </div>
            <div className="stat-card">
              <h3>${paymentData.net_payment?.toFixed(2) || '0.00'}</h3>
              <p>Net Payment</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Reports;

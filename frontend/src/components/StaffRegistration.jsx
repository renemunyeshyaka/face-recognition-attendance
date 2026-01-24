import React, { useState } from 'react';
import client from '../api/client';

const StaffRegistration = () => {
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    identity_card: '',
    daily_salary: '',
    payment_preference: 'daily'
  });
  const [photo, setPhoto] = useState(null);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handlePhotoChange = (e) => {
    setPhoto(e.target.files[0]);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');

    const data = new FormData();
    Object.keys(formData).forEach(key => {
      data.append(key, formData[key]);
    });
    if (photo) {
      data.append('photo', photo);
    }

    try {
      const response = await client.post('/staff/register', data, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      const result = response.data;
      
      if (response.status === 200 || response.status === 201) {
        setMessage(`✓ Success: ${result.message}`);
        setFormData({
          first_name: '',
          last_name: '',
          email: '',
          phone: '',
          identity_card: '',
          daily_salary: '',
          payment_preference: 'daily'
        });
        setPhoto(null);
        e.target.reset();
      } else {
        setMessage(`✗ Error: ${result.error || 'Failed to register'}`);
      }
    } catch (error) {
      setMessage(`✗ Error: ${error.response?.data?.error || error.message}`);
    }
    setLoading(false);
  };

  return (
    <div className="card">
      <h2>Register New Staff</h2>
      
      {message && (
        <div className={`alert ${message.includes('✓') ? 'alert-success' : 'alert-error'}`}>
          {message}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>First Name *</label>
          <input
            type="text"
            name="first_name"
            value={formData.first_name}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Last Name *</label>
          <input
            type="text"
            name="last_name"
            value={formData.last_name}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Email</label>
          <input
            type="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Phone</label>
          <input
            type="tel"
            name="phone"
            value={formData.phone}
            onChange={handleChange}
          />
        </div>

        <div className="form-group">
          <label>Identity Card Number *</label>
          <input
            type="text"
            name="identity_card"
            value={formData.identity_card}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Daily Salary *</label>
          <input
            type="number"
            name="daily_salary"
            value={formData.daily_salary}
            onChange={handleChange}
            step="0.01"
            required
          />
        </div>

        <div className="form-group">
          <label>Payment Preference</label>
          <select
            name="payment_preference"
            value={formData.payment_preference}
            onChange={handleChange}
          >
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="15days">15 Days</option>
            <option value="monthly">Monthly</option>
          </select>
        </div>

        <div className="form-group">
          <label>Photo (for face recognition) *</label>
          <input
            type="file"
            accept="image/*"
            onChange={handlePhotoChange}
            required
          />
        </div>

        <button type="submit" disabled={loading}>
          {loading ? 'Registering...' : 'Register Staff'}
        </button>
      </form>
    </div>
  );
};

export default StaffRegistration;

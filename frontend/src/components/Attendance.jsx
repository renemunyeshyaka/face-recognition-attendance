import React, { useState, useEffect } from 'react';
import Webcam from 'react-webcam';
import { listStaff } from '../api/staff';
import { checkIn, checkOut, randomCheck } from '../api/attendance';

const Attendance = () => {
  const [staffId, setStaffId] = useState('');
  const [staff, setStaff] = useState([]);
  const [searchType, setSearchType] = useState('id'); // 'id' or 'name'
  const [message, setMessage] = useState('');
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

  const handleCheckIn = async () => {
    setLoading(true);
    try {
      const data = await checkIn(parseInt(staffId));
      setMessage(data.message || data.error);
    } catch (error) {
      setMessage('Error: ' + (error.response?.data?.error || error.message));
    }
    setLoading(false);
  };

  const handleCheckOut = async () => {
    setLoading(true);
    try {
      const data = await checkOut(parseInt(staffId));
      setMessage(data.message || data.error);
    } catch (error) {
      setMessage('Error: ' + (error.response?.data?.error || error.message));
    }
    setLoading(false);
  };

  const handleRandomCheck = async () => {
    setLoading(true);
    try {
      const data = await randomCheck({ staff_id: parseInt(staffId), location: 'Main Office', verified_by: 'admin' });
      setMessage(data.message || data.error);
    } catch (error) {
      setMessage('Error: ' + (error.response?.data?.error || error.message));
    }
    setLoading(false);
  };

  return (
    <div>
      <div className="card">
        <h2>📸 Live Camera Feed</h2>
        <div className="webcam-container">
          <Webcam 
            audio={false}
            screenshotFormat="image/jpeg"
            className="webcam"
          />
        </div>
      </div>

      <div className="card">
        <h2>✓ Mark Attendance</h2>
        
        <div className="form-group">
          <label>Search By</label>
          <div className="radio-group">
            <label className="radio-label">
              <input
                type="radio"
                name="searchType"
                value="id"
                checked={searchType === 'id'}
                onChange={(e) => {
                  setSearchType(e.target.value);
                  setStaffId('');
                }}
              />
              <span>Staff ID</span>
            </label>
            <label className="radio-label">
              <input
                type="radio"
                name="searchType"
                value="name"
                checked={searchType === 'name'}
                onChange={(e) => {
                  setSearchType(e.target.value);
                  setStaffId('');
                }}
              />
              <span>Staff Name</span>
            </label>
          </div>
        </div>

        {searchType === 'id' ? (
          <div className="form-group">
            <label>Enter Staff ID</label>
            <input
              type="number"
              placeholder="Enter Staff ID"
              value={staffId}
              onChange={(e) => setStaffId(e.target.value)}
            />
          </div>
        ) : (
          <div className="form-group">
            <label>Select Staff Name</label>
            <select
              value={staffId}
              onChange={(e) => setStaffId(e.target.value)}
            >
              <option value="">-- Select Staff --</option>
              {staff.map(member => (
                <option key={member.id} value={member.id}>
                  {member.first_name} {member.last_name}
                </option>
              ))}
            </select>
          </div>
        )}
        
        <div className="button-group">
          <button 
            onClick={handleCheckIn} 
            disabled={loading || !staffId}
            className="success"
          >
            {loading ? '⏳ Processing...' : '✓ Check In'}
          </button>
          
          <button 
            onClick={handleCheckOut} 
            disabled={loading || !staffId}
            className="secondary"
          >
            {loading ? '⏳ Processing...' : '✗ Check Out'}
          </button>
          
          <button 
            onClick={handleRandomCheck} 
            disabled={loading || !staffId}
          >
            {loading ? '⏳ Processing...' : '🔍 Random Check'}
          </button>
        </div>

        {message && (
          <div className={`alert ${message.includes('Error') || message.includes('error') || message.includes('failed') ? 'alert-error' : 'alert-success'}`}>
            {message}
          </div>
        )}
      </div>
    </div>
  );
};

export default Attendance;
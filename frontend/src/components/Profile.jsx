import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

function Profile() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const token = localStorage.getItem('token');
        
        if (!token) {
          navigate('/login');
          return;
        }

        const response = await fetch('/api/auth/me', {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });

        if (!response.ok) {
          throw new Error('Ошибка загрузки профиля');
        }

        const data = await response.json();
        setUser(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, [navigate]);

  if (loading) {
    return <div className="loading">Загрузка профиля...</div>;
  }

  if (error) {
    return (
      <div className="profile-page">
        <div className="error-message">{error}</div>
        <button onClick={() => navigate('/login')} className="auth-button">
          Вернуться к входу
        </button>
      </div>
    );
  }

  return (
    <div className="profile-page">
      <div className="profile-container">
        <h1>Профиль пользователя</h1>
        
        <div className="profile-card">
          <div className="profile-avatar-section">
            {user.avatar ? (
              <img src={user.avatar} alt="Аватар" className="profile-avatar" />
            ) : (
              <div className="profile-avatar-placeholder">
                {user.email.charAt(0).toUpperCase()}
              </div>
            )}
          </div>
          
          <div className="profile-info">
            <div className="profile-field">
              <label>Email:</label>
              <span>{user.email}</span>
            </div>
            
            <div className="profile-field">
              <label>ID:</label>
              <span>{user.id}</span>
            </div>
            
            <div className="profile-field">
              <label>Дата регистрации:</label>
              <span>{new Date(user.created_at).toLocaleDateString('ru-RU')}</span>
            </div>
          </div>
        </div>
        
        <button onClick={() => navigate('/')} className="back-button">
          На главную
        </button>
      </div>
    </div>
  );
}

export default Profile;

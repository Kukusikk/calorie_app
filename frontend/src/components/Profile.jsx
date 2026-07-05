import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

function Profile() {
  const [user, setUser] = useState(null);
  const [recipes, setRecipes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('profile');
  const [isEditing, setIsEditing] = useState(false);
  const [editEmail, setEditEmail] = useState('');
  const [avatarFile, setAvatarFile] = useState(null);
  const [avatarPreview, setAvatarPreview] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');
  const navigate = useNavigate();

  // Открытие режима редактирования
  const handleEdit = () => {
    setEditEmail(user.email);
    setAvatarFile(null);
    setAvatarPreview(null);
    setIsEditing(true);
  };

  // Обработка выбора файла аватара
  const handleAvatarChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setAvatarFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setAvatarPreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  // Сохранение изменений
  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSaveMessage('');
    
    try {
      const token = localStorage.getItem('token');
      
      // Сначала обновляем email
      const userResponse = await fetch('/api/auth/me', {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email: editEmail }),
      });
      
      if (!userResponse.ok) {
        const data = await userResponse.json();
        throw new Error(data.detail || 'Ошибка сохранения email');
      }
      
      let updatedUser = await userResponse.json();
      
      // Если есть аватар, загружаем его
      if (avatarFile) {
        const formData = new FormData();
        formData.append('file', avatarFile);
        
        const avatarResponse = await fetch(`/api/auth/users/${updatedUser.id}/avatar`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
          },
          body: formData,
        });
        
        if (!avatarResponse.ok) {
          throw new Error('Ошибка загрузки аватара');
        }
        
        updatedUser = await avatarResponse.json();
      }
      
      setUser(updatedUser);
      setIsEditing(false);
      setSaveMessage('Сохранено!');
      
      // Очищаем состояние
      setAvatarFile(null);
      setAvatarPreview(null);
      
      setTimeout(() => setSaveMessage(''), 3000);
    } catch (err) {
      setSaveMessage(err.message);
    } finally {
      setSaving(false);
    }
  };

  // Отмена редактирования
  const handleCancel = () => {
    setIsEditing(false);
    setSaveMessage('');
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        
        if (!token) {
          navigate('/login');
          return;
        }

        const headers = {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        };

        // Загружаем данные пользователя
        const userResponse = await fetch('/api/auth/me', { headers });
        if (!userResponse.ok) {
          throw new Error('Ошибка загрузки профиля');
        }
        const userData = await userResponse.json();
        setUser(userData);

        // Загружаем рецепты пользователя
        const recipesResponse = await fetch('/api/recipes', { headers });
        if (recipesResponse.ok) {
          const recipesData = await recipesResponse.json();
          setRecipes(recipesData);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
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
              <img 
                src={user.avatar} 
                alt="Аватар" 
                className="profile-avatar"
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.nextSibling.style.display = 'flex';
                }}
              />
            ) : null}
            <div 
              className="profile-avatar-placeholder"
              style={{ display: user.avatar ? 'none' : 'flex' }}
            >
              {user.email.charAt(0).toUpperCase()}
            </div>
          </div>
          
          <div className="profile-info">
            {isEditing ? (
              <form onSubmit={handleSave} className="edit-form">
                <div className="form-group">
                  <label>Email:</label>
                  <input
                    type="email"
                    value={editEmail}
                    onChange={(e) => setEditEmail(e.target.value)}
                    className="form-input"
                    required
                  />
                </div>
                
                <div className="form-group">
                  <label>Аватар:</label>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleAvatarChange}
                    className="file-input"
                  />
                  {avatarPreview && (
                    <div className="avatar-preview-edit">
                      <img src={avatarPreview} alt="Новый аватар" />
                    </div>
                  )}
                </div>
                
                <div className="form-actions">
                  <button type="submit" className="save-button" disabled={saving}>
                    {saving ? 'Сохранение...' : 'Сохранить'}
                  </button>
                  <button type="button" onClick={handleCancel} className="cancel-button">
                    Отмена
                  </button>
                </div>
              </form>
            ) : (
              <>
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
              </>
            )}
          </div>
        </div>
        
        {!isEditing && (
          <button onClick={handleEdit} className="edit-profile-button">
            Редактировать профиль
          </button>
        )}
        
        {saveMessage && (
          <div className={`save-message ${saveMessage.includes('Сохранено') ? 'success' : 'error'}`}>
            {saveMessage}
          </div>
        )}
        
        {/* Вкладки */}
        <div className="profile-tabs">
          <button
            className={`tab-button ${activeTab === 'profile' ? 'active' : ''}`}
            onClick={() => setActiveTab('profile')}
          >
            Профиль
          </button>
          <button
            className={`tab-button ${activeTab === 'recipes' ? 'active' : ''}`}
            onClick={() => setActiveTab('recipes')}
          >
            Рецепты ({recipes.length})
          </button>
        </div>
        
        {/* Контент вкладок */}
        <div className="tab-content">
          {activeTab === 'profile' && (
            <div className="profile-details">
              <h2>Информация о пользователе</h2>
              <div className="profile-info-card">
                <p><strong>Email:</strong> {user.email}</p>
                <p><strong>ID:</strong> {user.id}</p>
                <p><strong>Дата регистрации:</strong> {new Date(user.created_at).toLocaleDateString('ru-RU')}</p>
              </div>
            </div>
          )}
          
          {activeTab === 'recipes' && (
            <div className="recipes-list">
              <h2>Мои рецепты</h2>
              {recipes.length === 0 ? (
                <p className="no-recipes">У вас пока нет рецептов. Создайте первый!</p>
              ) : (
                <div className="recipes-grid">
                  {recipes.map((recipe) => (
                    <div 
                      key={recipe.id} 
                      className="recipe-card"
                      onClick={() => navigate(`/recipe/${recipe.id}`)}
                      style={{ cursor: 'pointer' }}
                    >
                      <div className="recipe-header">
                        <h3>{recipe.name}</h3>
                        <span className={`recipe-status ${recipe.open ? 'open' : 'private'}`}>
                          {recipe.open ? 'Открытый' : 'Закрытый'}
                        </span>
                      </div>
                      <div className="recipe-footer">
                        <span className="recipe-date">
                          Создан: {recipe.created_at ? new Date(recipe.created_at).toLocaleDateString('ru-RU') : 'Неизвестно'}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
        
        <button onClick={() => navigate('/')} className="back-button">
          На главную
        </button>
      </div>
    </div>
  );
}

export default Profile;

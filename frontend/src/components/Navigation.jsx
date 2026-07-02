import React from 'react';
import { Link } from 'react-router-dom';

function Navigation({ user, onLogout }) {
  return (
    <nav className="navigation">
      <div className="nav-container">
        <div className="nav-brand">
          <Link to="/">🥗 Calorie Calculator</Link>
        </div>
        
        <div className="nav-menu">
          {user ? (
            <div className="nav-user">
              <span className="user-email">{user.email}</span>
              <button onClick={onLogout} className="nav-button logout">
                Выйти
              </button>
            </div>
          ) : (
            <div className="nav-auth">
              <Link to="/login" className="nav-link">Войти</Link>
              <Link to="/register" className="nav-link register">Зарегистрироваться</Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navigation;
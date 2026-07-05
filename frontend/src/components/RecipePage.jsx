import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

function RecipePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  
  const [recipe, setRecipe] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchRecipe = async () => {
      try {
        const token = localStorage.getItem('token');
        
        if (!token) {
          navigate('/login');
          return;
        }

        const response = await fetch(`/api/recipes/${id}`, {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });

        if (!response.ok) {
          if (response.status === 404) {
            throw new Error('Рецепт не найден');
          }
          throw new Error('Ошибка загрузки рецепта');
        }

        const data = await response.json();
        setRecipe(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchRecipe();
  }, [id, navigate]);

  if (loading) {
    return <div className="loading">Загрузка рецепта...</div>;
  }

  if (error) {
    return (
      <div className="recipe-page">
        <div className="recipe-container">
          <div className="error-message">{error}</div>
          <button onClick={() => navigate('/profile')} className="back-button">
            Вернуться в профиль
          </button>
        </div>
      </div>
    );
  }

  if (!recipe) {
    return null;
  }

  // Рассчитываем итоговые БЖУ
  const totals = recipe.products.reduce((acc, product) => {
    const factor = product.weight / 100;
    acc.protein += (product.protein_per_100 || 0) * factor;
    acc.fat += (product.fat_per_100 || 0) * factor;
    acc.carbs += (product.carbs_per_100 || 0) * factor;
    acc.calories += (product.calories_per_100 || 0) * factor;
    acc.totalWeight += product.weight || 0;
    return acc;
  }, { protein: 0, fat: 0, carbs: 0, calories: 0, totalWeight: 0 });

  // Рассчитываем БЖУ на 100г готового блюда
  const per100g = totals.totalWeight > 0 ? {
    protein: (totals.protein / totals.totalWeight * 100).toFixed(1),
    fat: (totals.fat / totals.totalWeight * 100).toFixed(1),
    carbs: (totals.carbs / totals.totalWeight * 100).toFixed(1),
    calories: (totals.calories / totals.totalWeight * 100).toFixed(1)
  } : { protein: '0', fat: '0', carbs: '0', calories: '0' };

  return (
    <div className="recipe-page">
      <div className="recipe-container">
        <button onClick={() => navigate('/profile')} className="back-button">
          ← Назад в профиль
        </button>
        
        <div className="recipe-header-section">
          <h1>{recipe.name}</h1>
          <span className={`recipe-status ${recipe.open ? 'open' : 'private'}`}>
            {recipe.open ? 'Открытый' : 'Закрытый'}
          </span>
        </div>
        
        <div className="recipe-meta">
          <p>Создан: {recipe.created_at ? new Date(recipe.created_at).toLocaleDateString('ru-RU') : 'Неизвестно'}</p>
        </div>
        
        {/* Таблица продуктов */}
        <div className="recipe-products-section">
          <h2>Состав рецепта</h2>
          <table className="recipe-products-table">
            <thead>
              <tr>
                <th>Продукт</th>
                <th>Вес (г)</th>
                <th>Белки (г)</th>
                <th>Жиры (г)</th>
                <th>Углеводы (г)</th>
                <th>Калории (ккал)</th>
              </tr>
            </thead>
            <tbody>
              {recipe.products.map((item, index) => (
                <tr key={index}>
                  <td className="product-name">{item.name}</td>
                  <td className="product-weight">{item.weight}</td>
                  <td>{item.protein_per_100 ? ((item.protein_per_100 * item.weight / 100).toFixed(1)) : '-'}</td>
                  <td>{item.fat_per_100 ? ((item.fat_per_100 * item.weight / 100).toFixed(1)) : '-'}</td>
                  <td>{item.carbs_per_100 ? ((item.carbs_per_100 * item.weight / 100).toFixed(1)) : '-'}</td>
                  <td>{item.calories_per_100 ? ((item.calories_per_100 * item.weight / 100).toFixed(1)) : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {/* Итоговая строка - на весь рецепт */}
        <div className="recipe-totals">
          <h3>Итого на весь рецепт:</h3>
          <div className="totals-grid">
            <div className="total-item">
              <span className="total-label">Белки:</span>
              <span className="total-value">{totals.protein.toFixed(1)}г</span>
            </div>
            <div className="total-item">
              <span className="total-label">Жиры:</span>
              <span className="total-value">{totals.fat.toFixed(1)}г</span>
            </div>
            <div className="total-item">
              <span className="total-label">Углеводы:</span>
              <span className="total-value">{totals.carbs.toFixed(1)}г</span>
            </div>
            <div className="total-item total-calories">
              <span className="total-label">Калории:</span>
              <span className="total-value">{totals.calories.toFixed(1)}ккал</span>
            </div>
          </div>
        </div>
        
        {/* Итоговая строка - на 100г */}
        <div className="recipe-totals-per100g">
          <h3>Итого на весь рецепт на 100г:</h3>
          <div className="totals-grid">
            <div className="total-item">
              <span className="total-label">Белки:</span>
              <span className="total-value">{per100g.protein}г</span>
            </div>
            <div className="total-item">
              <span className="total-label">Жиры:</span>
              <span className="total-value">{per100g.fat}г</span>
            </div>
            <div className="total-item">
              <span className="total-label">Углеводы:</span>
              <span className="total-value">{per100g.carbs}г</span>
            </div>
            <div className="total-item total-calories">
              <span className="total-label">Калории:</span>
              <span className="total-value">{per100g.calories}ккал</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default RecipePage;

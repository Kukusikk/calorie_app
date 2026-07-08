import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';

function Home({ user }) {
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showRecipeForm, setShowRecipeForm] = useState(false);
  const [recipeName, setRecipeName] = useState('');
  const [recipeOpen, setRecipeOpen] = useState(false);
  const [creatingRecipe, setCreatingRecipe] = useState(false);
  const [recipes, setRecipes] = useState([]);
  const [loadingRecipes, setLoadingRecipes] = useState(true);

  // Состояние для активных продуктов: { productId: { grams: number, expanded: boolean } }
  const [activeProducts, setActiveProducts] = useState({});

  const fetchProducts = async (name = '') => {
    setLoading(true);
    setError(null);
    try {
      const token = localStorage.getItem('token');
      const params = name ? `?name=${encodeURIComponent(name)}` : '';
      
      const headers = {
        'Content-Type': 'application/json',
      };
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const response = await fetch(`/api/products${params}`, { headers });
      if (!response.ok) {
        throw new Error('Ошибка при загрузке продуктов');
      }
      const data = await response.json();
      setProducts(data);
    } catch (err) {
      setError(err.message);
      setProducts([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchProducts(searchTerm);
  };

  // Переключение активности продукта
  const toggleProduct = (productId) => {
    setActiveProducts(prev => {
      const product = prev[productId];
      if (product) {
        // Если уже активен — удаляем полностью (кнопка станет +)
        const newState = { ...prev };
        delete newState[productId];
        return newState;
      } else {
        // Делаем активным
        return {
          ...prev,
          [productId]: { grams: 0, expanded: true }
        };
      }
    });
  };

  // Обновление граммов
  const updateGrams = (productId, grams) => {
    setActiveProducts(prev => ({
      ...prev,
      [productId]: {
        ...prev[productId],
        grams: parseFloat(grams) || 0,
        expanded: true
      }
    }));
  };

  // Расчёт БЖУ на 100г для активного продукта
  const calculateNutrients = (product, grams) => {
    if (!grams || grams <= 0) return { protein: 0, fat: 0, carbs: 0, calories: 0 };
    const factor = grams / 100;
    return {
      protein: (product.protein * factor).toFixed(1),
      fat: (product.fat * factor).toFixed(1),
      carbs: (product.carbs * factor).toFixed(1),
      calories: (product.calories * factor).toFixed(1)
    };
  };

  // Сортировка: активные вверху, остальные внизу
  const sortedProducts = useMemo(() => {
    const sorted = [...products];
    return sorted.sort((a, b) => {
      const aActive = activeProducts[a.id] ? 1 : 0;
      const bActive = activeProducts[b.id] ? 1 : 0;
      return bActive - aActive; // Активные первыми
    });
  }, [products, activeProducts]);

  // Итоговые значения
  const totals = useMemo(() => {
    let total = { protein: 0, fat: 0, carbs: 0, calories: 0 };
    
    Object.keys(activeProducts).forEach(productId => {
      const product = products.find(p => p.id === parseInt(productId));
      if (product && activeProducts[productId].grams > 0) {
        const nutrients = calculateNutrients(product, activeProducts[productId].grams);
        total.protein += parseFloat(nutrients.protein);
        total.fat += parseFloat(nutrients.fat);
        total.carbs += parseFloat(nutrients.carbs);
        total.calories += parseFloat(nutrients.calories);
      }
    });
    
    return {
      protein: total.protein.toFixed(1),
      fat: total.fat.toFixed(1),
      carbs: total.carbs.toFixed(1),
      calories: total.calories.toFixed(1)
    };
  }, [activeProducts, products]);

  // Проверка: есть ли хотя бы один активный продукт с весом > 0
  const hasActiveProducts = useMemo(() => {
    return Object.keys(activeProducts).some(
      productId => activeProducts[productId].grams > 0
    );
  }, [activeProducts]);

  // Открытие формы создания рецепта
  const handleOpenRecipeForm = () => {
    setShowRecipeForm(true);
  };

  // Закрытие формы
  const handleCloseRecipeForm = () => {
    setShowRecipeForm(false);
    setRecipeName('');
    setRecipeOpen(false);
  };

  // Создание рецепта
  const handleCreateRecipe = async (e) => {
    e.preventDefault();
    
    if (!user || !hasActiveProducts) return;
    
    setCreatingRecipe(true);
    setError(null);
    
    try {
      // Формируем список продуктов для отправки
      const productsList = Object.keys(activeProducts)
        .filter(productId => activeProducts[productId].grams > 0)
        .map(productId => ({
          id: parseInt(productId),
          weight: activeProducts[productId].grams
        }));
      
      const token = localStorage.getItem('token');
      const headers = {
        'Content-Type': 'application/json',
      };
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const response = await fetch('/api/recipes', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          name: recipeName,
          open: recipeOpen,
          products: productsList
        })
      });
      
      if (!response.ok) {
        throw new Error('Ошибка при создании рецепта');
      }
      
      // Очищаем активные продукты
      setActiveProducts({});
      handleCloseRecipeForm();
      
    } catch (err) {
      setError(err.message);
    } finally {
      setCreatingRecipe(false);
    }
  };

  // Загружаем все продукты при монтировании
  useEffect(() => {
    fetchProducts();
  }, []);

  // Загружаем публичные рецепты
  useEffect(() => {
    const fetchRecipes = async () => {
      try {
        const token = localStorage.getItem('token');
        const headers = {
          'Content-Type': 'application/json',
        };
        if (token) {
          headers['Authorization'] = `Bearer ${token}`;
        }

        const response = await fetch('/api/recipes?open=True', { headers });
        if (response.ok) {
          const data = await response.json();
          setRecipes(data);
        }
      } catch (err) {
        console.error('Ошибка загрузки рецептов:', err);
      } finally {
        setLoadingRecipes(false);
      }
    };

    fetchRecipes();
  }, []);

  return (
    <div className="home-page">
      <h1>Добро пожаловать в Calorie Calculator! 🥗</h1>
      
      <section className="search-section">
        <h2>Поиск продуктов</h2>
        <form onSubmit={handleSearch} className="search-form">
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Введите название продукта..."
            className="search-input"
          />
          <button type="submit" className="search-button" disabled={loading}>
            {loading ? 'Поиск...' : 'Найти'}
          </button>
        </form>
      </section>

      {error && <div className="error-message">{error}</div>}

      <section className="products-section">
        <h2>
          Результаты поиска
          {searchTerm && `: "${searchTerm}"`}
        </h2>
        
        {products.length === 0 && !loading ? (
          <p className="no-results">Продукты не найдены</p>
        ) : (
          <table className="products-table">
            <thead>
              <tr>
                <th>Добавить</th>
                <th>Название</th>
                <th>Белки (г/100г)</th>
                <th>Жиры (г/100г)</th>
                <th>Углеводы (г/100г)</th>
                <th>Калории (ккал/100г)</th>
              </tr>
            </thead>
            <tbody>
              {sortedProducts.map((product) => {
                const isActive = activeProducts[product.id];
                const isActiveExpanded = isActive && isActive.expanded;
                const calculated = isActive && isActive.grams > 0 
                  ? calculateNutrients(product, isActive.grams) 
                  : null;

                return (
                  <React.Fragment key={product.id}>
                    {/* Основная строка продукта */}
                    <tr className={isActive ? 'active-product-row' : ''}>
                      <td className="toggle-cell">
                        <button
                          className={`toggle-button ${isActive ? 'active' : ''}`}
                          onClick={() => toggleProduct(product.id)}
                        >
                          {isActive ? '−' : '+'}
                        </button>
                      </td>
                      <td className="product-name">{product.name}</td>
                      <td>{product.protein}</td>
                      <td>{product.fat}</td>
                      <td>{product.carbs}</td>
                      <td>{product.calories}</td>
                    </tr>
                    
                    {/* Строка с вводом граммов и пересчётом (если активен) */}
                    {isActiveExpanded && (
                      <tr className="nutrient-calculation-row">
                        <td className="grams-input-cell">
                          <input
                            type="number"
                            placeholder="граммы"
                            value={isActive.grams || ''}
                            onChange={(e) => updateGrams(product.id, e.target.value)}
                            className="grams-input"
                            min="0"
                          />
                        </td>
                        <td colSpan="4" className="calculated-nutrients">
                          {calculated ? (
                            <>
                              <span className="nutrient-item">
                                Белки: <strong>{calculated.protein}г</strong>
                              </span>
                              <span className="nutrient-item">
                                Жиры: <strong>{calculated.fat}г</strong>
                              </span>
                              <span className="nutrient-item">
                                Углеводы: <strong>{calculated.carbs}г</strong>
                              </span>
                              <span className="nutrient-item">
                                Калории: <strong>{calculated.calories}ккал</strong>
                              </span>
                            </>
                          ) : (
                            <span className="no-grams">Введите количество граммов</span>
                          )}
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
              
              {/* Итоговая строка */}
              {Object.keys(activeProducts).length > 0 && (
                <>
                  <tr className="totals-row">
                    <td className="totals-label" colSpan="2">
                      ИТОГО:
                    </td>
                    <td className="totals-value">{totals.protein}</td>
                    <td className="totals-value">{totals.fat}</td>
                    <td className="totals-value">{totals.carbs}</td>
                    <td className="totals-value totals-calories">{totals.calories}</td>
                  </tr>
                  
                  {/* Кнопка создания рецепта */}
                  {user && (
                    <tr className="create-recipe-row">
                      <td colSpan="6" className="create-recipe-cell">
                        <button
                          className={`create-recipe-button ${hasActiveProducts ? 'active' : ''}`}
                          onClick={handleOpenRecipeForm}
                          disabled={!hasActiveProducts || creatingRecipe}
                        >
                          {creatingRecipe ? 'Создание...' : 'Создать рецепт'}
                        </button>
                      </td>
                    </tr>
                  )}
                </>
              )}
            </tbody>
          </table>
        )}
      </section>

      {/* Секция рецептов */}
      <section className="recipes-section">
        <h2>🍽️ Рецепты</h2>
        
        {loadingRecipes ? (
          <p className="loading-recipes">Загрузка рецептов...</p>
        ) : recipes.length === 0 ? (
          <p className="no-recipes">Рецептов пока нет. Создайте первый!</p>
        ) : (
          <div className="recipes-grid">
            {recipes.map((recipe) => (
              <div key={recipe.id} className="recipe-card-home">
                <div className="recipe-card-header">
                  <h3>{recipe.name}</h3>
                  {recipe.open && (
                    <span className="recipe-badge open">Открытый</span>
                  )}
                  {!recipe.open && user && (
                    <span className="recipe-badge private">Мой рецепт</span>
                  )}
                </div>
                
                {recipe.per_100g && (
                  <div className="recipe-nutrients">
                    <div className="nutrient-item">
                      <span className="nutrient-label">Белки:</span>
                      <span className="nutrient-value">{recipe.per_100g.protein}г</span>
                    </div>
                    <div className="nutrient-item">
                      <span className="nutrient-label">Жиры:</span>
                      <span className="nutrient-value">{recipe.per_100g.fat}г</span>
                    </div>
                    <div className="nutrient-item">
                      <span className="nutrient-label">Углеводы:</span>
                      <span className="nutrient-value">{recipe.per_100g.carbs}г</span>
                    </div>
                    <div className="nutrient-item calories">
                      <span className="nutrient-label">Калории:</span>
                      <span className="nutrient-value">{recipe.per_100g.calories}ккал</span>
                    </div>
                  </div>
                )}
                
                <div className="recipe-card-footer">
                  <span className="recipe-date">
                    {recipe.created_at ? new Date(recipe.created_at).toLocaleDateString('ru-RU') : ''}
                  </span>
                  <button
                    onClick={() => navigate(`/recipe/${recipe.id}`)}
                    className="view-recipe-button"
                  >
                    Открыть
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Форма создания рецепта */}
      {showRecipeForm && (
        <div className="recipe-form-overlay">
          <div className="recipe-form">
            <h3>Создание нового рецепта</h3>
            <form onSubmit={handleCreateRecipe}>
              <div className="form-group">
                <label htmlFor="recipeName">Название рецепта:</label>
                <input
                  type="text"
                  id="recipeName"
                  value={recipeName}
                  onChange={(e) => setRecipeName(e.target.value)}
                  placeholder="Введите название..."
                  required
                  className="form-input"
                />
              </div>
              
              <div className="form-group checkbox-group">
                <label>
                  <input
                    type="checkbox"
                    checked={recipeOpen}
                    onChange={(e) => setRecipeOpen(e.target.checked)}
                  />
                  <span>Открытый рецепт (виден всем)</span>
                </label>
              </div>
              
              <div className="form-actions">
                <button
                  type="button"
                  onClick={handleCloseRecipeForm}
                  className="cancel-button"
                  disabled={creatingRecipe}
                >
                  Отмена
                </button>
                <button
                  type="submit"
                  className="submit-button"
                  disabled={!recipeName.trim() || !hasActiveProducts || creatingRecipe}
                >
                  {creatingRecipe ? 'Создание...' : 'Создать'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Home;
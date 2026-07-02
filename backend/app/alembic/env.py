from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context


import sys
from pathlib import Path

# Добавляем корневую папку /app в sys.path
# Структура: /app/app/alembic/env.py
# Добавляем /app, чтобы импорты с 'app.' работали
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Импортируем нашу базу
from app.database import Base  # ← НУЖНО: чтобы alembic знал о наших моделях

# Импортируем модели (даже если не используются явно)
# Это нужно чтобы alembic "увидел" все модели и создал для них таблицы
from app.models import user
from app.models import product
from app.models import recipe
from app.models import recipe_product

# Это объект конфигурации Alembic
config = context.config

# Настройка логирования
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# target_metadata - ЭТО ГЛАВНОЕ!
# Здесь мы говорим alembic, какие таблицы нужно отслеживать
target_metadata = Base.metadata  # ← НУЖНО: это основа миграций


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

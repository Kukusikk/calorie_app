Сравнение с Rails
Rails	                                Наш проект (SQLAlchemy + Alembic)
rails generate migration CreateUsers	alembic revision --autogenerate -m "create users table"
rails db:migrate                    	alembic upgrade head
rails db:rollback                   	alembic downgrade -1
db/migrate/20230101_create_users.rb	    alembic/versions/1234_create_users_table.py
ActiveRecord::Migration	                alembic команды
db/schema.rb	                        alembic/versions/ (все миграции)
rails db:reset	                        alembic downgrade base && alembic upgrade head
rails db:seed                           PYTHONPATH=/app python3 app/seed.py

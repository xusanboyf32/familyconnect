# backend/alembic/env.py

from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

from app.core.config import settings
from app.core.database import Base

# Barcha modellarni import qilamiz
# Bu bo'lmasa alembic modellarni ko'rmaydi
from app.users.models import User
from app.specialists.models import Specialist
from app.articles.models import Article
from app.books.models import Book
from app.bookings.models import Booking

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Shu qator eng muhim — modellarni ko'rsatadi
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    # asyncpg → sync driver ga o'tkazamiz
    # Alembic async ishlamaydi
    sync_url = settings.DATABASE_URL.replace(
        "postgresql+asyncpg", "postgresql+psycopg2"
    )

    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = sync_url

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

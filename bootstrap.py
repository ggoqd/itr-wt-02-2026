import logging
import os
import sqlite3
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv

from blog.container.di_container import DIContainer
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository

BASE_DIR = Path(__file__).parent

LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 5


def env_flag(name: str) -> bool:
    return os.environ.get(name, "0").strip().lower() in ("1", "true", "yes")


def log_level_from_env() -> int:
    raw = os.environ.get("LOG_LEVEL", "").strip().upper() or "DEBUG"
    levels = logging.getLevelNamesMapping()
    if raw not in levels:
        raise ValueError(f"Invalid LOG_LEVEL: {raw!r}. Expected one of: {', '.join(levels)}")
    return levels[raw]


def build_logger() -> logging.Logger:
    logger = logging.getLogger("blog")
    logger.setLevel(log_level_from_env())
    for handler in logger.handlers:
        handler.close()
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter("[%(asctime)s] %(name)s.%(levelname)s: %(message)s")

    if env_flag("LOG_TO_FILES"):
        logs_dir = BASE_DIR / "logs"
        logs_dir.mkdir(exist_ok=True)

        main_handler = RotatingFileHandler(
            logs_dir / "blog.log",
            maxBytes=LOG_MAX_BYTES,
            backupCount=LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        main_handler.addFilter(lambda record: record.levelno < logging.ERROR)
        main_handler.setFormatter(formatter)
        logger.addHandler(main_handler)

        error_handler = RotatingFileHandler(
            logs_dir / "blog.error.log",
            maxBytes=LOG_MAX_BYTES,
            backupCount=LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        logger.addHandler(error_handler)

    if env_flag("LOG_TO_CONSOLE"):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if not logger.handlers:
        logger.addHandler(logging.NullHandler())

    return logger


def build_container() -> DIContainer:
    load_dotenv(BASE_DIR / ".env")

    container = DIContainer()

    db_path = BASE_DIR / os.environ.get("SQLITE_DB_PATH", "blog.sqlite")
    container.bind(sqlite3.Connection, sqlite3.connect(db_path))
    container.bind(UsersRepository, SqliteUsersRepository)
    container.bind(logging.Logger, build_logger())

    return container

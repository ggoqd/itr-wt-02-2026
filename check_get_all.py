import sqlite3

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def check(repository: UserRepository) -> None:
    assert repository.get_all() == []

    repository.save(User(UUID.random(), "anna", Name("Анна", "Смирнова")))
    repository.save(User(UUID.random(), "boris", Name("Борис", "Петров")))

    users = repository.get_all()
    assert sorted(u.username for u in users) == ["anna", "boris"]

    users.clear()
    assert len(repository.get_all()) == 2

    print(f"OK get_all: {type(repository).__name__}")


if __name__ == "__main__":
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    check(InMemoryUsersRepository())
    check(SqliteUsersRepository(connection))

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.user import User
from blog.uuid import UUID


def make_sqlite_repository() -> UserRepository:
    import sqlite3

    from blog.repositories.users.sqlite import SqliteUsersRepository
    from init_db import create_schema

    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    return SqliteUsersRepository(connection)


# UserRepository гарантирует, что save и get_by_username работают одинаково для любой реализации.
users_repository: UserRepository = InMemoryUsersRepository()

users_repository.save(User(UUID.random(), "anna", Name("Анна", "Смирнова")))
users_repository.save(User(UUID.random(), "boris", Name("Борис", "Петров")))

print(users_repository.get_by_username("anna"))
print(users_repository.get_by_username("boris"))

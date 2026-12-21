import sqlite3

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def check(repository: UserRepository) -> None:
    user = User(UUID.random(), "anna", Name("Анна", "Смирнова"))
    repository.save(user)
    repository.delete(user.uuid)

    try:
        repository.get(user.uuid)
    except UserNotFoundException:
        pass
    else:
        raise AssertionError("get() must fail after delete()")

    try:
        repository.delete(user.uuid)
    except UserNotFoundException:
        pass
    else:
        raise AssertionError("delete() of a missing user must fail")

    print(f"OK delete: {type(repository).__name__}")


if __name__ == "__main__":
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    check(InMemoryUsersRepository())
    check(SqliteUsersRepository(connection))

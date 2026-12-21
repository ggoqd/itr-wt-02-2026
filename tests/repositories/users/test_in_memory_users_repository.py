import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User(UUID.random(), username, Name("ivan", "ivanov"))


def test_it_saves_and_finds_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("petr")

    repository.save(user)

    assert repository.get_by_username("petr") == user


# UUID содержит только цифры, буквы a–f и дефисы, а дефис вне скобок в регулярном выражении
# не имеет специального смысла, поэтому match можно передать без re.escape.
def test_it_throws_an_exception_when_user_uuid_not_found() -> None:
    repository = InMemoryUsersRepository()
    missing_uuid = UUID.random()

    with pytest.raises(UserNotFoundException, match=f"User not found: {missing_uuid}"):
        repository.get(missing_uuid)


def test_it_throws_an_exception_when_username_not_found() -> None:
    repository = InMemoryUsersRepository()

    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")

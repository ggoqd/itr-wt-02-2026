from blog.exceptions import UserNotFoundException
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class InMemoryUsersRepository(UsersRepository):
    def __init__(self) -> None:
        self._users: dict[UUID, User] = {}

    def save(self, user: User) -> None:
        self._users[user.uuid] = user

    def get(self, uuid: UUID) -> User:
        if uuid not in self._users:
            # ===== ПОЛОМКА 3: другой текст сообщения =====
            # raise UserNotFoundException("Not found")
            raise UserNotFoundException(f"User not found: {uuid}")  # ОРИГИНАЛ

        # ===== ПОЛОМКА 1: get возвращает None вместо пользователя =====
        # return None
        return self._users[uuid]  # ОРИГИНАЛ

    def get_by_username(self, username: str) -> User:
        for user in self._users.values():
            if user.username == username:
                # ===== ПОЛОМКА 2: get_by_username возвращает None =====
                # return None
                return user  # ОРИГИНАЛ

        # ===== ПОЛОМКА 4: другой текст сообщения =====
        #raise UserNotFoundException("Not found")
        raise UserNotFoundException(f"User not found: {username}")  # ОРИГИНАЛ
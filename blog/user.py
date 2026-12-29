import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.person.name import Name
from blog.uuid import UUID


@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    @staticmethod
    def _hash(password: str, salt: bytes, n: int = 2**14, r: int = 8, p: int = 1) -> str:
        digest = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p)
        return f"scrypt${n}${r}${p}${salt.hex()}${digest.hex()}"

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password, os.urandom(16)), name)

    def check_password(self, password: str) -> bool:
        try:
            algorithm, n, r, p, salt_hex, _ = self.hashed_password.split("$")
            if algorithm != "scrypt":
                return False
            expected = self._hash(password, bytes.fromhex(salt_hex), int(n), int(r), int(p))
        except ValueError:
            return False
        return hmac.compare_digest(self.hashed_password, expected)

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"

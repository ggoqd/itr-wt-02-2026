import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException
from blog.repositories.auth_tokens.sqlite import SqliteAuthTokensRepository
from blog.uuid import UUID
from init_db import create_schema


def test_it_deletes_token() -> None:
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    repository = SqliteAuthTokensRepository(connection)
    repository.save(AuthToken("abc", UUID.random(), datetime.now(UTC) + timedelta(days=1)))

    repository.delete("abc")

    with pytest.raises(AuthTokenRepositoryException, match="Cannot find token: abc"):
        repository.get("abc")

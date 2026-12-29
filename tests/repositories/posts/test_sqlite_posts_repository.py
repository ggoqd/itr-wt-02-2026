import sqlite3
from collections.abc import Iterable

import pytest

from blog.exceptions import NotFoundException
from blog.post import Post
from blog.repositories.posts.sqlite import SqlitePostsRepository
from blog.uuid import UUID
from init_db import create_schema


@pytest.fixture
def connection() -> Iterable[sqlite3.Connection]:
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    yield connection
    connection.close()


def test_it_gets_saved_post(connection: sqlite3.Connection) -> None:
    repository = SqlitePostsRepository(connection)
    post = Post(UUID.random(), UUID.random(), "T", "X")
    repository.save(post)

    assert repository.get(post.uuid) == post


def test_it_deletes_post(connection: sqlite3.Connection) -> None:
    repository = SqlitePostsRepository(connection)
    post = Post(UUID.random(), UUID.random(), "T", "X")
    repository.save(post)

    repository.delete(post.uuid)

    with pytest.raises(NotFoundException, match="Post not found"):
        repository.get(post.uuid)

import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.http.request import Request
from blog.person.name import Name
from blog.post import Post
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}
OTHER_AUTH = {"Authorization": "Bearer other"}


def make_action() -> tuple[DeletePost, InMemoryPostsRepository, User, Post]:
    users = InMemoryUsersRepository()
    author = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    other = User.create_from("petr", "secret", Name("Petr", "Petrov"))
    users.save(author)
    users.save(other)

    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", author.uuid, datetime.now(UTC) + timedelta(days=1)))
    tokens.save(AuthToken("other", other.uuid, datetime.now(UTC) + timedelta(days=1)))

    posts = InMemoryPostsRepository()
    post = Post(UUID.random(), author.uuid, "T", "X")
    posts.save(post)

    action = DeletePost(posts, BearerTokenAuthentication(tokens, users))
    return action, posts, author, post


def delete_request(post_uuid: str, headers: dict[str, str] | None = None) -> Request:
    return make_request("DELETE", "/posts/delete", query=f"uuid={post_uuid}", headers=headers)


def test_it_deletes_post_for_author() -> None:
    action, posts, _, post = make_action()

    response = action.handle(delete_request(str(post.uuid), AUTH))

    assert json.loads(response.body())["success"] is True
    assert post.uuid not in posts.posts


def test_it_returns_403_for_other_user() -> None:
    action, posts, _, post = make_action()

    response = action.handle(delete_request(str(post.uuid), OTHER_AUTH))

    assert response.status == 403
    assert post.uuid in posts.posts


def test_it_returns_401_without_token() -> None:
    action, posts, _, post = make_action()

    response = action.handle(delete_request(str(post.uuid)))

    assert response.status == 401
    assert post.uuid in posts.posts


def test_it_returns_404_when_post_not_found() -> None:
    action, _, _, _ = make_action()

    response = action.handle(delete_request(str(UUID.random()), AUTH))

    assert response.status == 404


def test_it_returns_400_when_uuid_is_absent_or_malformed() -> None:
    action, _, _, _ = make_action()

    absent = action.handle(make_request("DELETE", "/posts/delete", headers=AUTH))
    malformed = action.handle(delete_request("not-a-uuid", AUTH))

    assert absent.status == 400
    assert malformed.status == 400
    assert json.loads(malformed.body())["reason"] == "Malformed UUID: not-a-uuid"

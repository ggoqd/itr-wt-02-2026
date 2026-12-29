import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.auth.logout import Logout
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}


def make_logout() -> tuple[Logout, InMemoryAuthTokensRepository]:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)
    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))
    return Logout(BearerTokenAuthentication(tokens, users), tokens), tokens


def test_it_deletes_token_and_returns_success() -> None:
    action, tokens = make_logout()

    response = action.handle(make_request("POST", "/logout", headers=AUTH))

    assert json.loads(response.body())["success"] is True
    assert "good" not in tokens.tokens


def test_it_returns_401_without_token() -> None:
    action, tokens = make_logout()

    response = action.handle(make_request("POST", "/logout"))

    assert response.status == 401
    assert "good" in tokens.tokens


def test_it_returns_401_when_token_is_already_deleted() -> None:
    action, _ = make_logout()
    action.handle(make_request("POST", "/logout", headers=AUTH))

    response = action.handle(make_request("POST", "/logout", headers=AUTH))

    assert response.status == 401
    assert json.loads(response.body())["reason"] == "Bad token: [good]"

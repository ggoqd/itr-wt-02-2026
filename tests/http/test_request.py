import pytest

from blog.exceptions import HttpException
from blog.http.request import Request
from tests.http.helpers import make_request


def test_it_returns_method_and_path() -> None:
    request = make_request("POST", "/users/create")

    assert request.method() == "POST"
    assert request.path() == "/users/create"


def test_it_throw_when_environ_has_no_method() -> None:
    with pytest.raises(HttpException, match="Cannot get method from the request"):
        Request({}).method()


def test_it_return_query_param() -> None:
    request = make_request(query="username=ivan&page=2")

    assert request.query("username") == "ivan"


def test_it_throw_when_query_param_is_empty() -> None:
    with pytest.raises(HttpException, match="Empty query param in the request: username"):
        make_request(query="username=").query("username")


def test_it_throw_when_query_param_is_absent() -> None:
    with pytest.raises(HttpException, match="No such query param in the request: username"):
        make_request().query("username")


def test_it_returns_string_field() -> None:
    request = make_request("POST", "/", body={"password": "123"})

    assert request.json_body_string("password") == "123"


@pytest.mark.parametrize("value", [123, True, ["a"]])
def test_it_throws_when_field_is_not_string(value: object) -> None:
    request = make_request("POST", "/", body={"password": value})

    with pytest.raises(HttpException, match="Field must be a string: password"):
        request.json_body_string("password")


def test_it_throws_when_string_field_is_empty() -> None:
    request = make_request("POST", "/", body={"password": "  "})

    with pytest.raises(HttpException, match="Empty field: password"):
        request.json_body_string("password")

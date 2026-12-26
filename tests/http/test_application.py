# Импорт http_server имеет побочный эффект: на уровне модуля открывается соединение с blog.sqlite
# и собираются routes с SqliteUsersRepository на реальной базе. Поэтому тесты application,
# которые доходят до действий с базой, не изолированы: их результат зависит от содержимого файла.
# Изоляция: вынести сборку routes в функцию build_routes(users_repository) или create_application(repository)
# и в тестах передавать InMemoryUsersRepository.
from wsgiref.util import setup_testing_defaults

from http_server import application


def call_application(method: str, path: str) -> tuple[str, list[tuple[str, str]], bytes]:
    environ: dict[str, object] = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": ""}
    setup_testing_defaults(environ)
    calls: list[tuple[str, list[tuple[str, str]]]] = []

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        calls.append((status, headers))

    body = b"".join(application(environ, start_response))
    status, headers = calls[0]
    return status, headers, body


def test_it_returns_404_for_unknown_route() -> None:
    status, headers, body = call_application("GET", "/nothing")

    assert status == "404 Not Found"
    assert ("Content-Type", "application/json; charset=utf-8") in headers
    assert body == b'{"success": false, "reason": "Route not found: GET /nothing"}'


def test_it_returns_405_with_allow_header_for_known_path_with_wrong_method() -> None:
    status, headers, body = call_application("POST", "/users/show")

    assert status == "405 Method Not Allowed"
    assert ("Allow", "GET") in headers
    assert body == b'{"success": false, "reason": "Method not allowed: POST /users/show"}'

import logging
from collections.abc import Iterable
from typing import Any
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIApplication, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container

container = build_container()
logger = container.get(logging.Logger)

routes: dict[str, dict[str, type[Action]]] = {
    "GET": {"/users/show": FindByUsername},
    "POST": {"/users/create": CreateUser},
}


def with_request_logging(app: WSGIApplication, logger: logging.Logger) -> WSGIApplication:
    def wrapped(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        statuses: list[str] = []

        def capture(status: str, headers: list[tuple[str, str]], exc_info: Any = None) -> Any:
            statuses.append(status)
            return start_response(status, headers, exc_info)

        body = app(environ, capture)
        status_code = statuses[0].split()[0] if statuses else "-"
        logger.info(
            "%s %s %s",
            environ.get("REQUEST_METHOD", "-"),
            environ.get("PATH_INFO", ""),
            status_code,
        )
        return body

    return wrapped


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        logger.warning(str(error))
        return ErrorResponse(str(error)).send(start_response)

    if method not in routes or path not in routes[method]:
        message = f"Route not found: {method} {path}"
        logger.info(message)
        return ErrorResponse(message, status=404).send(start_response)

    try:
        action = container.get(routes[method][path])
        response = action.handle(request)
    except Exception as error:
        logger.exception("Unhandled error")
        return ErrorResponse(str(error), status=500).send(start_response)

    return response.send(start_response)


if __name__ == "__main__":
    app = with_request_logging(application, logger)
    with make_server("0.0.0.0", 8000, app) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()

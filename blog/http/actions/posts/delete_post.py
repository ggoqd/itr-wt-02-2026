from blog.exceptions import (
    AuthException,
    HttpException,
    InvalidArgumentException,
    NotFoundException,
)
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class DeletePost(Action):
    def __init__(
        self,
        posts_repository: PostsRepository,
        authentication: TokenAuthentication,
    ) -> None:
        self._posts_repository = posts_repository
        self._authentication = authentication

    def handle(self, request: Request) -> Response:
        try:
            user = self._authentication.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        try:
            post_uuid = UUID(request.query("uuid"))
        except (HttpException, InvalidArgumentException) as error:
            return ErrorResponse(str(error), status=400)

        try:
            post = self._posts_repository.get(post_uuid)
        except NotFoundException as error:
            return ErrorResponse(str(error), status=404)

        if post.user_uuid != user.uuid:
            return ErrorResponse("Only the author can delete the post", status=403)

        self._posts_repository.delete(post_uuid)

        return SuccessfulResponse()

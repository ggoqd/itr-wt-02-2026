import inspect
from typing import Any, get_type_hints

from blog.exceptions import CircularDependencyException, NotFoundException


class DIContainer:
    def __init__(self) -> None:
        self._resolves: dict[type, Any] = {}
        self._singleton_types: set[type] = set()
        self._instances: dict[type, Any] = {}
        self._stack: list[type] = []

    def bind(self, type_: type, resolver: type | object) -> None:
        self._resolves[type_] = resolver
        self._singleton_types.discard(type_)
        self._instances.pop(type_, None)

    def singleton(self, type_: type, cls: type) -> None:
        """Привязывает тип к одному объекту, который создаётся из cls при первом получении."""
        self.bind(type_, cls)
        self._singleton_types.add(type_)

    def get[T](self, type_: type[T]) -> T:
        if type_ in self._stack:
            cycle = self._stack[self._stack.index(type_) :] + [type_]
            raise CircularDependencyException(
                "Circular dependency: " + " -> ".join(t.__name__ for t in cycle)
            )

        self._stack.append(type_)
        try:
            return self._resolve(type_)
        finally:
            self._stack.pop()

    def _resolve(self, type_: type) -> Any:
        if type_ in self._instances:
            return self._instances[type_]

        if type_ in self._resolves:
            resolver = self._resolves[type_]
            if isinstance(resolver, type):
                instance = self.get(resolver)
                if type_ in self._singleton_types:
                    self._instances[type_] = instance
                return instance
            return resolver

        if not self._can_create(type_):
            raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

        constructor = type_.__init__
        if constructor is object.__init__:
            return type_()
        if not inspect.isfunction(constructor):
            raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

        hints = get_type_hints(constructor)
        arguments: dict[str, Any] = {}

        for name, parameter in inspect.signature(constructor).parameters.items():
            if name == "self" or parameter.kind in (
                parameter.VAR_POSITIONAL,
                parameter.VAR_KEYWORD,
            ):
                continue

            if name not in hints:
                raise NotFoundException(
                    f"Cannot resolve parameter without type hint: {type_.__qualname__}.{name}"
                )

            try:
                arguments[name] = self.get(hints[name])
            except CircularDependencyException:
                raise
            except NotFoundException:
                if parameter.default is parameter.empty:
                    raise

        return type_(**arguments)

    def has(self, type_: type) -> bool:
        try:
            self.get(type_)
        except NotFoundException:
            return False
        return True

    @staticmethod
    def _can_create(type_: object) -> bool:
        return (
            isinstance(type_, type)
            and type_.__module__ != "builtins"
            and not inspect.isabstract(type_)
        )

    @staticmethod
    def _type_name(type_: object) -> str:
        if isinstance(type_, type):
            return f"{type_.__module__}.{type_.__qualname__}"
        return repr(type_)

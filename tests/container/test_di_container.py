import pytest

from blog.container.di_container import DIContainer
from blog.container.fixtures import (
    CircularA,
    DefaultCycleA,
    SomeClassDependingOnAnother,
    SomeClassWithDefault,
    SomeClassWithoutDependencies,
    SomeClassWithParameter,
    SomeClassWithStringAnnotation,
    SomeClassWithUntypedParameter,
)
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_throws_readable_exception_on_circular_dependency() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException, match="Circular dependency: CircularA -> CircularB -> CircularA"
    ):
        container.get(CircularA)


def test_it_clears_resolution_stack_after_failed_get() -> None:
    container = DIContainer()
    with pytest.raises(NotFoundException):
        container.get(CircularA)

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_reports_false_for_circular_dependency() -> None:
    container = DIContainer()

    assert container.has(CircularA) is False


def test_it_propagates_cycle_even_if_parameter_has_default() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Circular dependency: DefaultCycleA -> DefaultCycleB -> DefaultCycleA",
    ):
        container.get(DefaultCycleA)


def test_it_returns_same_object_for_singleton() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is container.get(UsersRepository)


def test_it_returns_new_object_for_bound_class() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is not container.get(UsersRepository)


def test_it_reports_true_for_bound_interface() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    # has строит объект, а не только проверяет привязку, поэтому тест заодно проверяет сборку.
    assert container.has(UsersRepository) is True


def test_it_reports_false_when_bound_class_cannot_be_built() -> None:
    container = DIContainer()
    container.bind(UsersRepository, SomeClassWithUntypedParameter)

    # has строит объект, поэтому ошибка сборки здесь превращается в False.
    assert container.has(UsersRepository) is False


def test_it_throws_readable_exception_when_sqlite_connection_not_bound() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="sqlite3.Connection"):
        container.get(SqliteUsersRepository)

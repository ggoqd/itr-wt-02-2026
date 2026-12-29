from blog.person.name import Name
from blog.user import User


def make_user() -> User:
    return User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))


def test_it_does_not_store_plain_password() -> None:
    user = make_user()

    assert user.hashed_password != "secret"
    assert "secret" not in user.hashed_password


def test_it_stores_hash_with_scrypt_parameters() -> None:
    parts = make_user().hashed_password.split("$")

    assert parts[:4] == ["scrypt", "16384", "8", "1"]
    assert len(bytes.fromhex(parts[4])) == 16
    assert len(bytes.fromhex(parts[5])) == 64


def test_it_checks_password() -> None:
    user = make_user()

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_reads_parameters_from_hash() -> None:
    hashed = User._hash("secret", b"0" * 16, n=2**10, r=8, p=1)
    user = User(make_user().uuid, "ivan", hashed, Name("Ivan", "Ivanov"))

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_rejects_legacy_sha256_hash() -> None:
    legacy = User(make_user().uuid, "ivan", "a" * 64, Name("Ivan", "Ivanov"))

    assert legacy.check_password("secret") is False


def test_it_gives_different_hashes_for_same_password_of_different_users() -> None:
    assert make_user().hashed_password != make_user().hashed_password


def test_it_hides_password_hash_in_repr() -> None:
    user = make_user()

    assert user.hashed_password not in repr(user)

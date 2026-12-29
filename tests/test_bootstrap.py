import logging

import pytest

import bootstrap
from bootstrap import build_logger, env_flag


@pytest.fixture(autouse=True)
def isolated_logger(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.delenv("LOG_TO_FILES", raising=False)
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    yield

    logger = logging.getLogger("blog")
    for handler in logger.handlers:
        handler.close()
    logger.handlers.clear()


@pytest.mark.parametrize("value", ["1", "true", "YES"])
def test_it_reads_truthy_env_flag(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("TEST_FLAG", value)

    assert env_flag("TEST_FLAG") is True


@pytest.mark.parametrize("value", ["0", "", "off"])
def test_it_reads_falsy_env_flag(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("TEST_FLAG", value)

    assert env_flag("TEST_FLAG") is False


def test_it_returns_false_when_env_flag_is_absent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEST_FLAG", raising=False)

    assert env_flag("TEST_FLAG") is False


def test_it_writes_info_to_main_file_and_errors_to_error_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")

    logger = build_logger()
    logger.info("info message")
    logger.error("error message")
    for handler in logger.handlers:
        handler.flush()

    main_text = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    error_text = (tmp_path / "logs" / "blog.error.log").read_text(encoding="utf-8")
    assert "info message" in main_text
    assert "info message" not in error_text
    assert "error message" in error_text
    assert "error message" not in main_text


def test_it_uses_null_handler_without_flags() -> None:
    logger = build_logger()

    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)


def test_it_skips_info_when_log_level_is_warning(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.setenv("LOG_LEVEL", "warning")

    logger = build_logger()
    logger.info("hidden info")
    logger.warning("visible warning")
    for handler in logger.handlers:
        handler.flush()

    main_text = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    assert "hidden info" not in main_text
    assert "visible warning" in main_text


def test_it_throws_readable_error_for_unknown_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="Invalid LOG_LEVEL: 'LOUD'"):
        build_logger()


def test_it_closes_handlers_of_previous_build(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_TO_FILES", "1")
    first_handlers = build_logger().handlers[:]

    build_logger()

    assert all(handler.stream is None for handler in first_handlers)

import os

import pytest


@pytest.fixture
def prepared_environment(monkeypatch):
    monkeypatch.setenv("PRACTICE_READY", "yes")


@pytest.mark.skip(reason="Учебная демонстрация безусловного пропуска")
def test_skip():
    pytest.fail("Этот код не исполняется")


@pytest.mark.skipif(
    os.getenv("RUN_OPTIONAL_PRACTICE") != "1", reason="Включается переменной окружения"
)
def test_skipif():
    assert os.getenv("RUN_OPTIONAL_PRACTICE") == "1"


@pytest.mark.xfail(strict=True, reason="Известная учебная ошибка")
def test_expected_failure():
    assert 2 + 2 == 5


@pytest.mark.usefixtures("prepared_environment")
@pytest.mark.ui
def test_usefixtures():
    assert os.getenv("PRACTICE_READY") == "yes"


@pytest.mark.smoke
def test_explicit_fixture(prepared_environment):
    assert os.getenv("PRACTICE_READY") == "yes"

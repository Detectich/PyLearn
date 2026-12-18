def test_first_failure():
    assert False, "Учебное падение: с -x следующий тест не запускается"


def test_must_not_run_after_first_failure():
    raise RuntimeError("Без -x этот тест тоже запустится")

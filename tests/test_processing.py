from dev_similarity import process


def test_process_basic():
    name, first, last, i_first, i_last, email, prefix = process(
        ["John Doe", "john.doe@example.com"])
    assert first == "john"
    assert last == "doe"
    assert i_first == "j"
    assert prefix == "john.doe"


def test_process_single_name():
    name, first, last, *_ = process(["Plato", "plato@academy.com"])
    assert first == "plato"
    assert last == ""

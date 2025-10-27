from dev_similarity import tokenize_email


def test_tokenize_simple_email():
    tokens = tokenize_email("john.doe@example.com")
    assert "john" in tokens
    assert "doe" in tokens


def test_tokenize_filters_generic_prefix():
    tokens = tokenize_email("info@example.com")
    assert "info" not in tokens

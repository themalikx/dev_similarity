from dev_similarity import lsa_similarity_email


def test_lsa_similarity_close_names():
    score = lsa_similarity_email(
        "John Doe", "john@example.com", "Jon Doe", "jon@example.com")
    assert 0.0 <= score <= 1.0

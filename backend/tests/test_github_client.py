import pytest

from app.github_client import parse_github_url


def test_parse_standard_github_url():
    assert parse_github_url("https://github.com/facebook/react") == ("facebook", "react")


def test_parse_url_with_trailing_slash_and_git_suffix():
    assert parse_github_url("https://github.com/python/cpython.git/") == ("python", "cpython")


def test_parse_rejects_non_github_host():
    with pytest.raises(ValueError):
        parse_github_url("https://example.com/facebook/react")


def test_parse_rejects_missing_repo():
    with pytest.raises(ValueError):
        parse_github_url("https://github.com/facebook")

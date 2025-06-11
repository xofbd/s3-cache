from unittest.mock import Mock

from s3cache import cacher


def test_cache_decorator(s3_uri, created_cache_in_s3, s3):
    """
    GIVEN a function to decorate with the cacher, a set of current keys, cached
    keys in S3, and the S3 URI
    WHEN the function is called
    THEN only the unique/updated keys are passed to the function and refreshed
    cache lives in S3
    """
    func = Mock()
    keys_current = {("a", -1), ("b", -2), ("c", 3)}
    expected = {("a", -1), ("b", -2)}
    func_decorated = cacher(s3_uri=s3_uri)(func)

    func_decorated(keys_current)

    func.assert_called_once_with(expected)

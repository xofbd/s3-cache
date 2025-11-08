import logging
import pickle

from moto import mock_aws

from s3cache import Cache


@mock_aws
def test_init_cache(s3_uri, keys, created_cache_in_s3):
    """
    GIVEN S3 URI and a created cache residing in S3
    WHEN a cache object is created with the S3 URI
    THEN the cache has the S3 URI attribute, keys from the cache in S3, and an
    empty set representing the current cache
    """
    cache = Cache(s3_uri=s3_uri)

    assert cache.s3_uri == s3_uri
    assert cache == keys
    assert not cache.current


def test_init_cache_no_s3_uri(caplog):
    """
    GIVEN no S3 URI
    WHEN a cache object is created
    THEN a warning is logged about no persistence, the S3 is None, and the
    in-memory cache is empty
    """
    cache = Cache()

    assert len(caplog.records) == 1
    assert caplog.records[0].levelname == "WARNING"
    assert "cache will not persist in s3" in caplog.text.lower()
    assert cache.s3_uri is None
    assert not cache


def test_s3_validation(caplog, s3_uri_invalid):
    """
    GIVEN S3 URI that is not valid
    WHEN a cache object is created with the S3 URI
    THEN a warning is logged and the in-memory cache is empty
    """
    cache = Cache(s3_uri=s3_uri_invalid)

    assert len(caplog.records) == 1
    assert caplog.records[0].levelname == "WARNING"
    assert "invalid s3 uri, cache will not persist in s3" in caplog.text.lower()
    assert not cache


def test_init_cache_no_cache(caplog):
    """
    GIVEN S3 URI but no previously created cache in S3
    WHEN a cache object is created
    THEN an INFO is logged about no previous cache and an empty in memory
    cache is created
    """
    caplog.set_level(logging.INFO, logger="s3cache.cache")
    cache = Cache(s3_uri="s3://my_bucket/my_new_cache.pkl")

    assert caplog.records[0].levelname == "INFO"
    assert "no previous cache found with s3 uri" in caplog.text.lower()
    assert not cache


def test_cache_not_in(cache_populated):
    """
    GIVEN a cache object and some keys
    WHEN cache.not_in is called
    THEN the new/updated keys are returned
    """
    keys = [("a", 1), ("c", -1), ("d", 4)]
    expected = {("c", -1), ("d", 4)}

    assert expected == cache_populated.not_in(keys)


def test_cache_refresh(cache_populated):
    """
    GIVEN a populated cache
    WHEN cache.refresh is called with new keys
    THEN the cache contains only the new keys and the current cache has been
    cleared
    """
    keys = {("a", -1), ("b", -2), ("c", -3), ("d", 4)}
    cache_populated.refresh(keys)

    assert keys == cache_populated
    assert not cache_populated.current


def test_cache_refresh_with_current(cache_populated):
    """
    GIVEN a populated cache
    WHEN cache.refresh is called without args
    THEN the cache contains only the keys from the current cache and current
    cache is reset
    """
    keys = {("a", -1), ("b", -2), ("c", -3), ("d", 4)}
    cache_populated.current = keys.copy()
    cache_populated.refresh()

    assert keys == cache_populated
    assert not cache_populated.current


@mock_aws
def test_cache_upload(cache_refreshed, s3):
    """
    GIVEN a cache object that has been refreshed with the current keys
    WHEN cache.upload is called
    THEN the keys in memory are uploaded and exist in the S3 bucket
    """
    cache_refreshed.upload()
    stream = (
        s3.get_object(Bucket=cache_refreshed.bucket, Key=cache_refreshed.s3_key)["Body"]
        .read()
    )

    assert cache_refreshed == pickle.loads(stream)


def test_cache_upload_no_s3(cache_populated, caplog):
    """
    GIVEN a cache object with no S3 cache
    WHEN cache.upload is called
    THEN a warning is logged about no persistence
    """
    cache_populated.upload()

    assert len(caplog.records) == 1
    assert caplog.records[0].levelname == "WARNING"
    assert "cache is not persisted to s3" in caplog.text.lower()


def test_cache_add_to_current(cache_populated):
    """
    GIVEN a cache object
    WHEN cache.add_to_current is called with a new key
    THEN that new key is in the current set
    """
    key_new = ("a", 1)
    cache_populated.add_to_current(key_new)

    assert key_new in cache_populated.current

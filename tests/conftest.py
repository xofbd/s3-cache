import os
import pickle

import boto3
from moto import mock_aws
import pytest

from s3cache import Cache


@pytest.fixture
def s3_uri():
    return "s3://my_bucket/my_cache.pkl"


@pytest.fixture
def s3_uri_invalid():
    return "my_bucket/my_cache.pkl"


@pytest.fixture
def keys():
    return {("a", 1), ("b", 2), ("c", 3)}


@pytest.fixture
def keys_new():
    return {("a", -1), ("b", -2), ("c", 3)}


@pytest.fixture
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["AWS_DEFAULT_REGION"] = "us-east-1"


@pytest.fixture
def s3(aws_credentials):
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-1")


@pytest.fixture
def created_cache_in_s3(keys, s3):
    bytes_ = pickle.dumps(keys)
    s3.create_bucket(Bucket="my_bucket")
    s3.put_object(
        Bucket="my_bucket",
        Key="my_cache.pkl",
        Body=bytes_,
    )


@pytest.fixture
def cache(s3_uri, created_cache_in_s3):
    with mock_aws():
        yield Cache(s3_uri=s3_uri)


@pytest.fixture
def cache_populated(keys):
    cache = Cache(s3_uri=None)
    for key in keys:
        cache.add(key)
    return cache


@pytest.fixture
def cache_refreshed(cache):
    keys = {("a", -1), ("b", -2), ("c", 3)}
    cache.refresh(keys)

    return cache

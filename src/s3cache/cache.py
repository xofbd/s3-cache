import logging
import pickle
import re

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class Cache(set):
    def __init__(self, *args, s3_uri=None, **kwargs):
        """
        Cache that resides in S3.

        args:
            s3_uri (string): URI of cache blob in S3. Defaults to None, a cache
            that does not persist.
        """
        super().__init__(*args, **kwargs)
        self.s3_uri = s3_uri
        self.current = set()

        if self.s3_uri is None:
            logger.warning("No S3 URI specified, cache will not persist in S3.")
            return
        if not self._validate_s3(self.s3_uri):
            logger.warning("Invalid S3 URI, cache will not persist in S3.")
            return
        self._set_bucket_and_key()
        self._download_cache()

    @staticmethod
    def _validate_s3(s3_uri):
        return re.search(r"s3://(.+)/(.+)", s3_uri)

    def _set_bucket_and_key(self):
        match = re.search("^s3://(.+)/(.+)", self.s3_uri)
        bucket = match.group(1)
        key = match.group(2)
        self.s3_key = key
        self.bucket = bucket

    def _download_cache(self):
        """Download cache from S3"""
        s3 = boto3.client("s3")

        try:
            stream = s3.get_object(Bucket=self.bucket, Key=self.s3_key)["Body"].read()
        except ClientError:
            logger.info("No previous cache found with S3 URI")
            return

        self.update(pickle.loads(stream))

    def add_to_current(self, key):
        """Add key to current in memory cache"""
        self.current.add(key)

    def not_in(self, keys):
        """Return keys not in the cache"""
        keys = set(keys) if not isinstance(keys, set) else keys
        return keys - self

    def refresh(self, keys=None):
        """Refresh cache with only the provided keys"""
        if keys is None:
            return self.refresh(keys=self.current)
        self.clear()
        self.update(keys)
        self.current.clear()

    def upload(self):
        """Upload the current cache to S3"""
        if self.s3_uri is None:
            logger.warning("Cache is not persisted to S3.")
            return

        bytes_ = pickle.dumps(set(self))
        s3 = boto3.client("s3")
        s3.put_object(Body=bytes_, Bucket=self.bucket, Key=self.s3_key)


def cacher(s3_uri=None):
    """Decorator to easily apply function caching

    The following steps are followed:
    1. Cache is downloaded from S3 or freshly created
    2. Function argument iterabke is checked against the cache, filtering out
    those that are new (not in the cache)
    3. Function is called with just the remaining keys
    4. Cache is renewed with the keys the function was originally called
    5. Cache is serialzed and uploaded to S3
    """
    def wrapped(func):
        def wrapper(keys, *args, **kwargs):
            cache = Cache(s3_uri=s3_uri)
            keys_new = cache.not_in(keys)
            ret_val = func(keys_new, *args, **kwargs)
            cache.refresh(keys)
            cache.upload()
            return ret_val
        return wrapper
    return wrapped

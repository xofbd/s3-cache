import importlib.metadata

from s3cache.cache import Cache, cacher

__version__ = importlib.metadata.version("s3cache")
__all__ = ["Cache", "cacher"]

from .client import SentinelX, SentinelXError
from .config import SentinelConfig

__version__ = SentinelConfig.get_version()
__all__ = ["SentinelX", "SentinelXError", "SentinelConfig"]

"""LocaMask exception types (CLI turns these into clean error messages)."""
class LocaMaskError(Exception):
    """Base error shown to the user without a traceback."""
class ValidationError(LocaMaskError):
    """Invalid user input (e.g. coordinates out of range)."""
class NotFoundError(LocaMaskError):
    """Requested profile/preset does not exist."""
class StorageError(LocaMaskError):
    """Config/state file could not be read or written."""

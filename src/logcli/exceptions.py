"""Custom exceptions for LogCLI"""

class LogCliError(Exception):
    """Base exception for LogCLI errors"""

class UnsupportedFormatError(LogCliError):
    """Raised when a log entry has an invalid format"""

class LogReadError(LogCliError):
    """Raised when a log file cannot be read"""

class LogWriteError(LogCliError):
    """Raised when a result file cannot be written"""
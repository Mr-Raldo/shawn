"""
Custom exceptions for the application
"""


class NASAClaimsException(Exception):
    """Base exception for NASA claims application"""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ValidationException(NASAClaimsException):
    """Raised when validation fails"""
    pass


class ContributorNotFoundException(NASAClaimsException):
    """Raised when contributor is not found in database"""
    pass


class DuplicateClaimException(NASAClaimsException):
    """Raised when duplicate claim is detected"""
    pass


class RegistryServiceException(NASAClaimsException):
    """Raised when civil registry service fails"""
    pass


class AuthenticationException(NASAClaimsException):
    """Raised when authentication fails"""
    pass


class AuthorizationException(NASAClaimsException):
    """Raised when user lacks required permissions"""
    pass


class DatabaseException(NASAClaimsException):
    """Raised when database operation fails"""
    pass


class MLModelException(NASAClaimsException):
    """Raised when ML model operation fails"""
    pass

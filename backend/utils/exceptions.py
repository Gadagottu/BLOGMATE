"""
Custom exceptions for the BlogBoard API
"""


class BlogBoardException(Exception):
    """Base exception for BlogBoard API"""
    pass


class BlogNotFoundException(BlogBoardException):
    """Raised when a blog or domain is not found"""
    pass


class ArticleNotFoundException(BlogBoardException):
    """Raised when a specific article is not found"""
    pass


class GenerationFailedException(BlogBoardException):
    """Raised when blog generation fails"""
    pass


class InvalidDomainException(BlogBoardException):
    """Raised when an invalid domain is provided"""
    pass

"""Pydantic models for Zlibrary API data structures."""

from typing import Optional, List, Any
from pydantic import BaseModel


class User(BaseModel):
    """User model."""
    id: int
    email: str
    name: str
    kindle_email: Optional[str] = None
    remix_userkey: Optional[str] = None


class Book(BaseModel):
    """Book model."""
    id: int
    title: str
    hash: str
    author: Optional[str] = None
    cover: Optional[str] = None
    year: Optional[int] = None
    language: Optional[str] = None
    extension: Optional[str] = None
    description: Optional[str] = None
    size: Optional[str] = None
    pages: Optional[int] = None


class BookFile(BaseModel):
    """Book file model for downloads."""
    description: str
    extension: str
    author: Optional[str] = None
    downloadLink: str


class APIResponse(BaseModel):
    """Generic API response model."""
    success: bool
    error: Optional[str] = None


class LoginResponse(APIResponse):
    """Login API response model."""
    user: Optional[User] = None


class BookInfoResponse(APIResponse):
    """Book info API response model."""
    book: Optional[Book] = None


class BookSearchResponse(APIResponse):
    """Book search API response model."""
    books: Optional[List[Book]] = None


class BookFileResponse(APIResponse):
    """Book file API response model."""
    file: Optional[BookFile] = None

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an unofficial Zlibrary API for Python. The library is distributed as a single file (`Zlibrary.py`) that can be copied directly into projects, with supporting modules in the `zlibrary/` package.

## Common Commands

### Running Tests
```bash
# Run all tests
python -m pytest

# Run a specific test file
python -m pytest tests/test_zlibrary.py

# Run with unittest
python -m unittest tests.test_zlibrary
```

### Dependencies
Only `requests` is required:
```bash
pip install requests
```

For development: `pydantic` is used in `zlibrary/models.py` for data validation.

## Architecture

### Main API Class
`Zlibrary.py` contains the `Zlibrary` class which handles:
- Authentication (email/password or remix_userid/remix_userkey tokens)
- All API endpoints (search, download, user profile, book info, etc.)
- Download domain failover (tries multiple domains for images/files)

### Supporting Package (`zlibrary/`)
- `exceptions.py` - Custom exceptions: `ZlibraryError`, `AuthenticationError`, `APIError`
- `models.py` - Pydantic models: `User`, `Book`, `BookFile`, `APIResponse`, `LoginResponse`, `BookInfoResponse`, `BookSearchResponse`, `BookFileResponse`
- `__init__.py` - Re-exports exceptions and models for public API

### Key Design Patterns
- Double-underscore name mangling for private members (`__cookies`, `__logged`, etc.)
- `__makeRequest` is the core HTTP method that enforces authentication and handles error responses
- `__makePostRequest` and `__makeGetRequest` are thin wrappers
- Download methods (`getImage`, `downloadBook`) iterate through `__downloadDomains` for failover
- All API responses return dicts; the caller must handle the structure based on the endpoint

### Tests
`tests/test_zlibrary.py` uses `unittest` with `unittest.mock` to mock `requests.request` and `requests.get`. Tests mock private attributes directly via name mangling (e.g., `_Zlibrary__logged`).

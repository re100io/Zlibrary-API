import unittest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from Zlibrary import Zlibrary
from zlibrary.exceptions import AuthenticationError, APIError


class TestZlibrary(unittest.TestCase):
    """Test cases for Zlibrary class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_response = {
            "success": True,
            "user": {
                "id": 12345,
                "email": "test@example.com",
                "name": "Test User",
                "kindle_email": "test@kindle.com",
                "remix_userkey": "test_userkey"
            }
        }

    @patch('Zlibrary.requests.request')
    def test_login_success(self, mock_request):
        """Test successful login."""
        mock_request.return_value.json.return_value = self.mock_response

        zlibrary = Zlibrary("test@example.com", "password123")
        self.assertTrue(zlibrary._Zlibrary__logged)

    @patch('Zlibrary.requests.request')
    def test_login_sets_cookies(self, mock_request):
        """Test that login sets authentication cookies."""
        mock_request.return_value.json.return_value = self.mock_response

        zlibrary = Zlibrary("test@example.com", "password123")
        self.assertEqual(zlibrary._Zlibrary__remix_userid, "12345")

    @patch('Zlibrary.requests.request')
    def test_loginWithToken_success(self, mock_request):
        """Test successful login with token."""
        mock_request.return_value.json.return_value = self.mock_response

        zlibrary = Zlibrary(remix_userid=12345, remix_userkey="test_userkey")
        self.assertTrue(zlibrary._Zlibrary__logged)

    @patch('Zlibrary.requests.request')
    def test_getProfile(self, mock_request):
        """Test getting user profile."""
        mock_request.return_value.json.return_value = {"success": True, "user": self.mock_response["user"]}

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"

        result = zlibrary.getProfile()
        self.assertTrue(result["success"])

    @patch('Zlibrary.requests.request')
    def test_search(self, mock_request):
        """Test search functionality."""
        search_response = {
            "success": True,
            "books": [
                {"id": 1, "title": "Test Book", "hash": "abc123"}
            ]
        }
        mock_request.return_value.json.return_value = search_response

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"

        result = zlibrary.search(message="python")
        self.assertTrue(result["success"])

    @patch('Zlibrary.requests.request')
    def test_getBookInfo(self, mock_request):
        """Test getting book info."""
        book_response = {
            "success": True,
            "book": {"id": 1, "title": "Test Book", "hash": "abc123"}
        }
        mock_request.return_value.json.return_value = book_response

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"

        result = zlibrary.getBookInfo(1, "abc123")
        self.assertTrue(result["success"])

    @patch('Zlibrary.requests.request')
    def test_search_not_logged_in(self, mock_request):
        """Test search when not logged in raises AuthenticationError."""
        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = False
        zlibrary._Zlibrary__cookies = {}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"

        with self.assertRaises(AuthenticationError):
            zlibrary.search(message="python")

    @patch('Zlibrary.requests.request')
    def test_api_error_raises_exception(self, mock_request):
        """Test that API error raises APIError exception."""
        error_response = {
            "success": False,
            "error": "Invalid credentials"
        }
        mock_request.return_value.json.return_value = error_response

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"

        with self.assertRaises(APIError) as context:
            zlibrary.getProfile()
        self.assertEqual(context.exception.message, "Invalid credentials")

    @patch('Zlibrary.requests.get')
    def test_getImage(self, mock_get):
        """Test getting book cover image."""
        mock_get.return_value.status_code = 200
        mock_get.return_value.content = b'fake_image_data'

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__downloadDomains = ["zlibrary-in.se", "zlibrary-africa.se"]

        book = {"cover": "https://singlelogin.se/covers/books/12345.jpg"}
        result = zlibrary.getImage(book)
        self.assertEqual(result, b'fake_image_data')

    @patch('Zlibrary.requests.get')
    def test_getImage_fallback_domain(self, mock_get):
        """Test getting image with fallback to second domain."""
        # First domain returns non-200, second succeeds
        mock_get.side_effect = [
            MagicMock(status_code=404),
            MagicMock(status_code=200, content=b'image_data')
        ]

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__downloadDomains = ["zlibrary-in.se", "zlibrary-africa.se"]

        book = {"cover": "https://singlelogin.se/covers/books/12345.jpg"}
        result = zlibrary.getImage(book)
        self.assertEqual(result, b'image_data')

    @patch('Zlibrary.requests.request')
    def test_downloadBook(self, mock_request):
        """Test downloading a book."""
        file_response = {
            "success": True,
            "file": {
                "description": "Test Book",
                "extension": "pdf",
                "author": "Test Author",
                "downloadLink": "https://example.com/dtoken/abc123"
            }
        }
        mock_request.return_value.json.return_value = file_response

        zlibrary = Zlibrary.__new__(Zlibrary)
        zlibrary._Zlibrary__logged = True
        zlibrary._Zlibrary__cookies = {"remix_userid": "12345", "remix_userkey": "test_userkey"}
        zlibrary._Zlibrary__headers = {}
        zlibrary._Zlibrary__domain = "https://singlelogin.se"
        zlibrary._Zlibrary__downloadDomains = ["zlibrary-in.se", "zlibrary-africa.se"]

        book = {"id": 1, "hash": "abc123"}

        with patch('Zlibrary.requests.get') as mock_get:
            mock_get.return_value.status_code = 200
            mock_get.return_value.content = b'fake_pdf_content'
            result = zlibrary.downloadBook(book)
            self.assertEqual(result[0], "Test Book (Test Author).pdf")
            self.assertEqual(result[1], b'fake_pdf_content')

    @patch('Zlibrary.requests.request')
    def test_login_stores_user_data(self, mock_request):
        """Test that login correctly stores user data."""
        mock_request.return_value.json.return_value = self.mock_response

        zlibrary = Zlibrary("test@example.com", "password123")
        self.assertEqual(zlibrary._Zlibrary__email, "test@example.com")
        self.assertEqual(zlibrary._Zlibrary__name, "Test User")
        self.assertEqual(zlibrary._Zlibrary__kindle_email, "test@kindle.com")


if __name__ == '__main__':
    unittest.main()

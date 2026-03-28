from typing import Union, Dict
import requests

class Zlibrary:

    def __init__(self, email: str = None, password: str = None):
        self._base_url = "https://singlelogin.se"
        self._download_domains = ["zlibrary-in.se", "zlibrary-africa.se"]
        
        self._session = requests.Session()
        self._session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'  
        })
        self._session.cookies.update({
            "siteLanguageV2": "zh",
        })
        
        if email and password:
            self.login(email, password)
            
    def login(self, email: str, password: str) -> Dict[str, str]:
        response = self._make_request('POST', '/eapi/user/login', data={
            "email": email,
            "password": password    
        })
        
        if response.get('success'):
            self._set_auth_cookies(response['user'])

        return response
    
    def _set_auth_cookies(self, user: Dict[str,str]):
        self._session.cookies.update({
            "remix_userid": str(user['id']),
            "remix_userkey": user['remix_userkey']  
        })
        
    def _make_request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = self._base_url + path
        return self._session.request(method, url, **kwargs)
        
    def get_book(self, book_id: Union[int, str], book_hash: str) -> Dict[str, str]:
        path = f"/eapi/book/{book_id}/{book_hash}"
        return self._make_request('GET', path).json()

    def download_book(self, book: Dict[str, str]):
        book_id = book['id']
        book_hash = book['hash']
        
        file_data = self._make_request('GET', f"/eapi/book/{book_id}/{book_hash}/file").json()
        
        filename = f"{file_data['file']['description']}.{file_data['file']['extension']}"
        token = file_data["file"]["downloadLink"].split("/dtoken/")[-1]

        for domain in self._download_domains:
            url = f"https://{domain}/dtoken/{token}"
            
            response = self._session.get(url)
            if response.ok:
                return filename, response.content

        raise Exception("Could not download book")
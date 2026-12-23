from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import unittest


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src', 'action') and value:
                url = urlsplit(value)
                if not url.scheme and not url.netloc and url.path:
                    self.paths.append(unquote(url.path))


class SiteTests(unittest.TestCase):
    def test_local_files(self):
        root = Path('dbms')
        pages = list(root.rglob('*.html'))
        self.assertTrue(pages)
        for page in pages:
            links = Links()
            links.feed(page.read_text(encoding='utf-8-sig'))
            for path in links.paths:
                if path.lower().endswith(('.html', '.css', '.js', '.php')):
                    base = root if path.startswith('/') else page.parent
                    with self.subTest(page=str(page), link=path):
                        self.assertTrue((base / path.lstrip('/')).is_file())

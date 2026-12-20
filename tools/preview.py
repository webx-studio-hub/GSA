"""Local clean URL preview. Keep private backups and analytics out of previews."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]


class Preview(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        name = unquote(urlsplit(self.path).path).lstrip('/') or 'index'
        if '/' not in name and '.' not in name:
            name += '.html'
        path = (ROOT / name).resolve()
        if (ROOT not in path.parents or not path.is_file()
                or not (path.parent == ROOT and path.suffix in ('.html', '.xml', '.txt')
                        or path.relative_to(ROOT).parts[0] in ('assets', 'css', 'js')
                        and path.suffix in ('.js', '.css', '.webp', '.png', '.svg', '.mp4', '.jpg'))):
            self.send_error(404)
            return None
        self.path = '/' + path.relative_to(ROOT).as_posix()
        return super().send_head()

    def end_headers(self):
        self.send_header('Content-Security-Policy', "script-src 'self' 'unsafe-inline'; frame-src https://maps.google.com https://www.google.com; connect-src 'self'")
        super().end_headers()


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 5173), Preview).serve_forever()

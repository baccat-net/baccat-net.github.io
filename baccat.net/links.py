"""Apply the site's link policy to static HTML before publishing."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import re

HOME = 'https://baccat-notes.jenny-hsu-2076.chatgpt.site/'
ATTR = re.compile(r"""\s+([^\s=/>]+)(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?""")

class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag not in ('a', 'area'):
            return
        attrs = dict(attrs)
        url = urlsplit(urljoin(HOME, (attrs.get('href') or '').strip()))
        if url.scheme not in ('http', 'https') or url.hostname == urlsplit(HOME).hostname:
            return
        raw = self.get_starttag_text()
        clean = ATTR.sub(lambda m: '' if m[1].lower() in ('rel','target') else m[0], raw)
        new = re.sub(r'(/?>)$', r' target="_blank" rel="nofollow noopener noreferrer"\1', clean)
        line, col = self.getpos()
        start = self.offsets[line-1] + col
        self.changes.append((start, start+len(raw), new))

    def apply(self, html):
        self.offsets = [0] + [m.end() for m in re.finditer('\n', html)]
        self.changes = []
        self.feed(html)
        self.close()
        for start, end, new in reversed(self.changes):
            html = html[:start] + new + html[end:]
        return html

if __name__ == '__main__':
    for path in Path('dist').rglob('*'):
        if path.suffix.lower() in ('.html', '.htm'):
            old = path.read_text()
            result = Links().apply(old)
            if old != result:
                path.write_text(result)

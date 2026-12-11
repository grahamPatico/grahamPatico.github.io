"""Check the deployable pages and confirm local navigation works from a file."""
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / "dist"


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.issues = []
        self.headings = 0
        self.titles = 0
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            if values["id"] in self.ids:
                self.issues.append("duplicate ID " + values["id"])
            self.ids.add(values["id"])
        self.headings += tag == "h1"
        self.titles += tag == "title"
        if tag == "img" and "alt" not in values:
            self.issues.append("missing image alternative")
        for key in ("href", "src"):
            if key in values:
                self.links.append(values[key])


def check():
    pages = sorted(ROOT.rglob("index.html"))
    failures, checked = [], 0
    routes = defaultdict(set)
    for path in pages:
        document = Document()
        document.feed(path.read_text())
        if document.headings != 1 or document.titles != 1:
            failures.append(f"{path}: expected one h1 and one page title")
        failures.extend(f"{path}: {issue}" for issue in document.issues)
        for url in document.links:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                if parts.scheme not in ("https", "http", "tel", "mailto"):
                    failures.append(f"{path}: unsupported link {url}")
                continue
            if not parts.path:
                if parts.fragment and parts.fragment not in document.ids:
                    failures.append(f"{path}: missing fragment {url}")
                continue
            local = (path.parent / unquote(parts.path)).resolve()
            if ROOT not in local.parents or not local.is_file():
                failures.append(f"{path}: missing file {url}")
            if local.suffix == ".html":
                routes[path].add(local)
            checked += 1
    reached, pending = set(), [ROOT / "index.html"]
    while pending:
        path = pending.pop()
        if path not in reached:
            reached.add(path)
            pending.extend(routes[path] - reached)
    failures += [f"Unreachable: {path}" for path in set(pages) - reached]
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"{len(pages)} reachable pages; {checked} internal links and assets verified.")


if __name__ == "__main__":
    check()

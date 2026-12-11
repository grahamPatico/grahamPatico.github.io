"""Export the built site as one portable HTML file with hash-based navigation."""
import base64
import json
import mimetypes
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ATTR = re.compile(r'\b(src|href)="([^"]*)"')
BODY = re.compile(r'<body>(.*?)</body>', re.S)
ASSETS = {}
PAGES = {}


def transform(html, source):
    def rewrite(match):
        attribute, url = match.groups()
        if urlparse(url).scheme or url.startswith("#"):
            return match.group(0)
        target = (source.parent / url).resolve()
        key = target.relative_to(DIST).as_posix()
        if target.suffix == ".html":
            slug = key.removesuffix("index.html").rstrip("/")
            return f'href="#/{slug}"'
        if attribute == "src":
            if key not in ASSETS:
                encoded = base64.b64encode(target.read_bytes()).decode("ascii")
                ASSETS[key] = f'data:{mimetypes.guess_type(key)[0]};base64,{encoded}'
            return f'data-review-asset="{key}"'
        return match.group(0)
    return ATTR.sub(rewrite, html)


def script_data(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def export(destination):
    for path in sorted(DIST.rglob("index.html")):
        html = path.read_text()
        slug = path.parent.relative_to(DIST).as_posix()
        title = re.search(r'<title>(.*?)</title>', html).group(1)
        PAGES["" if slug == "." else slug] = [title, transform(BODY.search(html).group(1), path)]
    style = (DIST / "assets/site.css").read_text()
    interactions = (DIST / "assets/site.js").read_text().removesuffix("activatePage();\n")
    shell = (ROOT / "templates/review.html").read_text()
    result = shell.replace("/* STYLES */",style).replace("/* INTERACTIONS */",interactions)
    result = result.replace("/* PAGES */",script_data(PAGES)).replace("/* ASSETS */",script_data(ASSETS))
    destination.write_text(result)
    print(f"Exported {len(PAGES)} pages, {len(ASSETS)} embedded images, {destination.stat().st_size:,} bytes.")


if __name__ == "__main__":
    export(Path(sys.argv[1]))

"""Prepare clean URLs and social previews for a static review hosted in a subfolder."""
import argparse
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import quote, urlparse

DIST = Path(__file__).resolve().parents[1] / "dist"
ATTR = re.compile(r'\b(href|src)="([^"]+)"')


def prepare(destination, public_url):
    parsed = urlparse(public_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("Provide the full HTTPS review URL without a query or fragment.")
    destination = destination.resolve()
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Choose an empty output folder.")
    site_path = parsed.path.rstrip("/")
    shutil.copytree(DIST, destination, dirs_exist_ok=True)
    for file in DIST.rglob("index.html"):
        def rewrite(match):
            attr, url = match.groups()
            if url.startswith("#") or urlparse(url).scheme:
                return match.group(0)
            local = (file.parent / url).resolve().relative_to(DIST)
            target = local.parent.as_posix() if local.name == "index.html" else local.as_posix()
            absolute = site_path if target == "." else site_path + "/" + quote(target)
            return f'{attr}="{absolute}"'

        html = ATTR.sub(rewrite, file.read_text())
        title = re.search(r"<title>(.*?)</title>", html).group(1)
        description = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        share = [
            ("og:type", "website"), ("og:site_name","Harney Partners · Independent design review"),
            ("og:title", title), ("og:description", description),
            ("og:image", escape(public_url.rstrip("/") + "/assets/images/share.jpg"))
        ]
        meta = "\n".join(f'<meta property="{key}" content="{value}">' for key,value in share)
        html = html.replace("</head>", meta + '\n<meta name="twitter:card" content="summary_large_image">\n</head>')
        (destination / file.relative_to(DIST)).write_text(html)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    cli.add_argument("public_url")
    args = cli.parse_args()
    prepare(args.destination,args.public_url)

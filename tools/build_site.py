"""Build the standalone marketing site from approved public files."""
from html.parser import HTMLParser
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory
from time import sleep

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "website"
OUTPUT = ROOT / "dist" / "site"
PUBLIC = (
    "index.html", "404.html", "robots.txt", "style.css", "story.js", "estimate.js", "energy.js", "gas.js", "services.js", "demo.js",
    "vendor/scrollcraft.css", "vendor/scrollcraft.js", "vendor/LICENSE.txt",
    "brand/tokens.css", "brand/logo.svg", "brand/icon.svg",
    "assets/Bold.woff", "assets/Italic.woff", "assets/Mono.woff", "assets/Sans.woff",
    "assets/dm-mono-license.txt", "assets/dm-sans-license.txt",
    "assets/playfair-display-license.txt",
    "assets/diesel.webp", "assets/gas.webp", "assets/fleet.webp", "assets/aviation.webp",
    "assets/diesel.mp4", "assets/diesel-mobile.mp4",
)


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"src", "href", "data-desktop", "data-mobile"} and value:
                if not value.startswith("#") and value != "/":
                    self.paths.add(value)


def validate(folder):
    for name in PUBLIC:
        file = folder / name
        if not file.is_file() or not file.stat().st_size or file.resolve() != file:
            raise ValueError(f"Missing, empty or linked public file: {name}")
        if name.endswith(".html"):
            parser = References()
            parser.feed(file.read_text(encoding="utf-8"))
            paths = parser.paths
        elif name.endswith(".css"):
            css = file.read_text(encoding="utf-8")
            urls = re.findall(r"""url\(\s*("[^"]*"|'[^']*'|[^)\s]+)\s*\)""", css)
            paths = [url.strip("'\"") for url in urls]
        else:
            continue
        for path in paths:
            if path.startswith("data:"):
                continue
            relative = (Path(name).parent / path).as_posix()
            if relative not in PUBLIC:
                raise ValueError(f"{name} references an unpublished asset: {path}")


def rename_directory(source, target):
    # OneDrive can briefly hold a handle on the old directory after a rename.
    for delay in (0.1, 0.25, 0.5, 1):
        try:
            source.rename(target)
            return
        except PermissionError:
            sleep(delay)
    source.rename(target)


def build(source=SOURCE, output=OUTPUT):
    validate(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.resolve() != output or (output.exists() and not output.is_dir()):
        raise ValueError(f"Invalid site output directory: {output}")
    with TemporaryDirectory(dir=output.parent, prefix="site-") as temp:
        stage = Path(temp) / "new"
        previous = Path(temp) / "previous"
        for name in PUBLIC:
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source / name, target)
        validate(stage)
        if output.exists():
            rename_directory(output, previous)
        try:
            rename_directory(stage, output)
        except OSError:
            if previous.exists():
                rename_directory(previous, output)
            raise


if __name__ == "__main__":
    build()
    print(f"Built {len(PUBLIC)} public files in {OUTPUT}")

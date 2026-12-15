"""Copy approved Double L assets to the standalone preview. No network required."""
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
root = Path(__file__).resolve().parents[1]
site = root / "website"
dest = site / "brand"
dest.mkdir(exist_ok=True)
files = {"logo": "horizontal-lime", "logo-ink": "horizontal-navy",
         "logo-white": "horizontal-white", "mark": "symbol-lime",
         "mark-ink": "symbol-navy", "icon": "app-icon"}
for alias, source in files.items():
    for ext in ("svg", "png"):
        copyfile(root / "brand" / "logos" / f"{source}.{ext}", dest / f"{alias}.{ext}")
copyfile(root / "brand" / "tokens.css", dest / "tokens.css")
for font in (root / "brand" / "fonts").iterdir():
    if font.is_file():
        copyfile(font, site / "assets" / font.name)
run([sys.executable, str(site / "tools" / "portable.py")], check=True)
print("Updated website assets and rebuilt the offline preview.")

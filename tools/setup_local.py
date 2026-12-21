"""Generate missing local configuration without replacing values already set."""
from pathlib import Path
import os
import re
import secrets
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SECRET_KEYS = {"POSTGRES_PASSWORD", "DB_OWNER_PASSWORD", "DB_API_PASSWORD", "SESSION_SECRET"}


def setup(root=ROOT):
    target = root / ".env"
    template = root / ".env.example"
    defaults = (template if template.exists() else root / "local.defaults").read_text(encoding="utf-8")
    original = target.read_text(encoding="utf-8") if target.exists() else ""
    content = original
    for line in defaults.splitlines():
        if not line or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        matches = list(re.finditer(rf"(?m)^[ \t]*{key}[ \t]*=(.*)$", content))
        if len(matches) > 1:
            raise ValueError(f"Duplicate {key} in .env")
        if matches and matches[0].group(1).strip() not in ("", "''", '""'):
            continue
        if key in SECRET_KEYS:
            value = secrets.token_hex(32)
        entry = f"{key}={value}"
        if matches:
            start, end = matches[0].span()
            content = content[:start] + entry + content[end:]
        else:
            content = content.rstrip("\n") + ("\n" if content else "") + entry + "\n"
    if content == original:
        return
    with tempfile.NamedTemporaryFile("w", dir=root, encoding="utf-8", delete=False) as tmp:
        tmp.write(content)
    try:
        os.replace(tmp.name, target)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    setup()
    print("Local configuration prepared. Existing values were preserved.")

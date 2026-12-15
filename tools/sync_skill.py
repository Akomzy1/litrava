"""Copy the root project workflow to the repository discovery directory."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = root / "SKILL.md"
target = root / ".agents/skills/litrava-energies/SKILL.md"
text = src.read_text(encoding="utf-8")
if not text.startswith("---\nname: litrava-energies\ndescription: ") or "\n---\n" not in text:
    raise ValueError("Check the name and description in the root SKILL.md")
target.parent.mkdir(exist_ok=True, parents=True)
if not target.exists() or target.read_bytes() != src.read_bytes():
    target.write_bytes(src.read_bytes())
print("Project workflow matches the root SKILL.md")

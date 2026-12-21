"""Repeatable offline repository checks. Only uses the preinstalled local toolchain."""
from pathlib import Path
import subprocess
import re
import sys
import json

ROOT=Path(__file__).resolve().parents[1]


def preflight():
    python=(ROOT/"apps/api/requirements.lock").read_text()
    assert all(re.fullmatch(r"[\w.-]+==[\w.\-+]+",line) for line in python.splitlines() if line.strip())
    lock=json.loads((ROOT/"package-lock.json").read_text(encoding="utf8"))
    for name,entry in lock["packages"].items():
        if name.startswith("node_modules/") and not entry.get("link"):
            if entry.get("inBundle"):
                parent,separator,_=name.rpartition("/node_modules/")
                assert separator and entry.get("version") and lock["packages"][parent].get("bundleDependencies"),name
                entry=lock["packages"][parent]
            assert entry.get("integrity","").startswith("sha"),name
    candidates=subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).decode().strip("\0").split("\0")
    for rel in candidates:
        path=ROOT/rel
        if not path.is_file():continue
        if path.name==".env" or path.suffix.lower() in (".p12",".pem",".key",".pfx"):
            raise ValueError("Private configuration staged: "+rel)
        if path.suffix in (".py",".ts",".tsx",".js",".mjs",".cjs",".md",".csv",".json",".yaml",".yml"):
            if re.search(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----\r?\n[A-Za-z0-9+/]{40}|gh[pousr]_[a-zA-Z0-9]{36,}|AKIA[A-Z0-9]{16}",path.read_bytes()):
                raise ValueError("Potential credential in "+rel)
    print("PASS pinned Python and npm lock integrity metadata, tracked credential pattern scan")


if __name__=="__main__":
    preflight()
    for command in [
        [sys.executable,"tools/verify_kit.py"],[sys.executable,"tools/verify_brand.py"],
        ["node","tools/verify_service_menus.cjs"],["node","tools/verify_gas_site.cjs"],
        ["node","tools/verify_savings.cjs"],["node","tools/schema.mjs","--check"],
    ]:
        subprocess.run(command,cwd=ROOT,check=True)

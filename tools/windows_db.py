"""Optional Windows PostgreSQL 17 runner when Docker Desktop is unavailable."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
PG = LOCAL / "pgsql"
DATA = LOCAL / "m0-data"
BUNDLE_SHA256 = "719f633cb69fc847edb8caed5bf2e90e6c2c5f41dad198272ab9e1f4aadaeb76"


def prepare():
    archive = LOCAL / "postgis.zip"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != BUNDLE_SHA256:
        raise RuntimeError("Expected the official pg17 PostGIS 3.7.0 x64 bundle")
    installed = Path(os.environ["ProgramFiles"]) / "PostgreSQL" / "17"
    for name in ("bin", "lib", "share"):
        shutil.copytree(installed / name, PG / name, dirs_exist_ok=True)
    with ZipFile(archive) as bundle:
        for member in bundle.namelist():
            relative = Path(*Path(member).parts[1:])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Invalid bundle path")
            if not (relative.match("bin/*.dll") or relative.match("lib/postgis-3.dll")
                    or relative.match("share/extension/postgis.control")
                    or relative.match("share/extension/postgis--3.7.0.sql")):
                continue
            target = PG / relative
            if not target.exists():
                target.write_bytes(bundle.read(member))
    (PG / "prepared").write_text(BUNDLE_SHA256, encoding="ascii")


def run(program, *params, **options):
    return subprocess.run([PG / "bin" / (program + ".exe"), *params], check=True, **options)


def start():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            env[key] = value.strip()
    if env.get("APP_MODE") != "simulation" or env.get("DB_HOST") != "127.0.0.1":
        raise ValueError("Only loopback simulation is supported")
    port = int(os.environ.get("DB_PORT", env["DB_PORT"]))
    passwords = {key: env[key] for key in (
        "POSTGRES_PASSWORD", "DB_OWNER_PASSWORD", "DB_API_PASSWORD"
    )}
    if any(len(value) < 32 for value in passwords.values()):
        raise ValueError("Run python tools/setup_local.py first")
    if not (PG / "prepared").exists():
        prepare()
    if not (DATA / "PG_VERSION").exists():
        with tempfile.NamedTemporaryFile("w", dir=LOCAL, delete=False) as secret:
            secret.write(passwords["POSTGRES_PASSWORD"] + "\n")
        try:
            run("initdb", "-D", DATA, "-U", "litrava_admin", "--encoding=UTF8",
                "--locale=C", "--auth=scram-sha-256", "--pwfile=" + secret.name)
        finally:
            Path(secret.name).unlink(missing_ok=True)
    if not (DATA / "postmaster.pid").exists():
        run("pg_ctl", "-D", DATA, "-l", LOCAL / "postgres.log", "-w", "-t", "180",
            "-o", f"-h 127.0.0.1 -p {port}", "start")
    options = {"env": {**os.environ, **passwords, "PGPASSWORD": passwords["POSTGRES_PASSWORD"],
                       "PGCONNECT_TIMEOUT": "90"}}
    args = ["-X", "-w", "-h", "127.0.0.1", "-p", str(port), "-U", "litrava_admin"]
    def query(sql):
        return run("psql", *args, "-d", "postgres", "-Atc", sql, text=True,
                   stdout=subprocess.PIPE, **options).stdout.strip()
    if Path(query("SHOW data_directory")).resolve() != DATA.resolve():
        raise RuntimeError("The selected port belongs to a different cluster")
    if not query("SELECT 1 FROM pg_database WHERE datname='litrava_demo'"):
        run("createdb", *args[1:], "litrava_demo", **options)
    run("psql", *args, "-d", "litrava_demo", "-f", ROOT / "infra/init.sql", **options)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "stop"])
    if parser.parse_args().action == "start":
        start()
    else:
        run("pg_ctl", "-D", DATA, "-w", "-m", "fast", "stop")

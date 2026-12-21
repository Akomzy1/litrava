"""Exercise the production packaging path without changing a running preview."""
from hashlib import sha256
from http.client import HTTPConnection
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from build_site import SOURCE, PUBLIC, build
from preview_site import server


def hashes(folder):
    return {
        file.relative_to(folder).as_posix(): sha256(file.read_bytes()).hexdigest()
        for file in folder.rglob("*") if file.is_file()
    }


class SiteTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve() / "site"
        build(SOURCE, self.folder)

    def test_launch_copy(self):
        home = (self.folder / "index.html").read_text(encoding="utf8")
        demo = (self.folder / "demo.js").read_text(encoding="utf8")
        self.assertIn("Lagos State", home.split("<noscript>")[-1])
        self.assertIn("Lagos State <b>", home)
        self.assertIn("coverage varies by location", home)
        self.assertIn("Abuja and Port Harcourt", demo)
        self.assertIn("hotel in Lekki", demo)
        self.assertNotIn("Lekki Phase 1", home)

    def test_service_preview(self):
        home = (self.folder / "index.html").read_text(encoding="utf8")
        demo = (self.folder / "demo.js").read_text(encoding="utf8")
        for chapter in ("Explore Diesel", "Explore Gas", "Explore Fleet", "Explore Aviation"):
            self.assertIn(chapter, home)
        for area in ("Lekki Phase 1", "Ikeja", "Yaba", "Epe", "Badagry"):
            self.assertIn(f"<option>{area}</option>", demo)
        self.assertEqual(home.count("data-sc-segment"), 4)
        self.assertIn("assets/gas.webp",home)
        self.assertIn('src="services.js"', home)
        self.assertEqual(home.count('class="service-trigger"'), 6)
        self.assertIn("assets/diesel.webp", home)
        self.assertNotIn("assets/lagos", home)
        self.assertIn("Find independent suppliers", home)
        self.assertIn('id="diesel-motion"', home)
        for name in ("diesel.mp4", "diesel-mobile.mp4"):
            self.assertIn(f"assets/{name}", home)
        self.assertIn('id="playback"', home)
        self.assertNotIn("solar", (home + demo).lower())

    def test_reproducible_output(self):
        first = hashes(self.folder)
        self.assertEqual(set(first), set(PUBLIC))
        (self.folder / "stale.txt").write_text("old")
        build(SOURCE, self.folder)
        self.assertEqual(first, hashes(self.folder))

    def test_missing_asset_preserves_last_build(self):
        isolated = self.folder.parent / "incomplete"
        copytree(self.folder, isolated)
        (isolated / "assets/diesel.webp").unlink()
        before = hashes(self.folder)
        with self.assertRaisesRegex(ValueError, "diesel.webp"):
            build(isolated, self.folder)
        self.assertEqual(before, hashes(self.folder))

    def test_public_routes_and_private_files(self):
        with server(self.folder, port=0) as preview:
            worker = Thread(target=preview.serve_forever, daemon=True)
            worker.start()
            try:
                for name in ("", *PUBLIC):
                    with self.subTest(name=name):
                        status, data = self.request(preview, "/" + name)
                        self.assertEqual(status, 200)
                        self.assertEqual(data, (SOURCE / (name or "index.html")).read_bytes())
                for path in ("/PRD.md", "/.env", "/fixtures/hotel.json", "/fixtures/lagos.json", "/../PRD.md",
                             "/%2e%2e/.env", "/tools/portable.py", "/assets/", "/missing",
                             "/research/consent.csv", "/research/demand.csv", "/research/supply_evidence.csv",
                             "/docs/ABUJA.md", "/fixtures/abuja.json", "/fixtures/enterprise.json",
                             "/fixtures/gas.json", "/customer/LitravaEnergies_Profile_v4.pdf"):
                    with self.subTest(path=path):
                        status, data = self.request(preview, path)
                        self.assertEqual(status, 404)
                        self.assertEqual(data, (SOURCE / "404.html").read_bytes())
            finally:
                preview.shutdown()
                worker.join()

    def request(self, preview, path):
        conn = HTTPConnection(*preview.server_address, timeout=90)
        try:
            conn.request("GET", path)
            response = conn.getresponse()
            self.assertIn("noindex", response.getheader("X-Robots-Tag", ""))
            return response.status, response.read()
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)

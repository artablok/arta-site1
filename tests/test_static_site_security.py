import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class StaticSiteSecurityTests(unittest.TestCase):
    def test_netlify_headers_file_has_required_policy(self):
        headers = (ROOT / "_headers").read_text(encoding="utf-8")
        for directive in (
            "Content-Security-Policy:",
            "default-src 'self'",
            "script-src 'self'",
            "object-src 'none'",
            "base-uri 'self'",
            "frame-ancestors 'none'",
            "X-Content-Type-Options: nosniff",
            "X-Frame-Options: DENY",
            "Referrer-Policy:",
            "Permissions-Policy:",
        ):
            self.assertIn(directive, headers)

    def test_no_remote_script_sources(self):
        for page in ("index.html", "whitepaper.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            scripts = re.findall(r"<script\\b[^>]*>", html, flags=re.IGNORECASE)
            for tag in scripts:
                src = re.search(r"""src=["']([^"']+)["']""", tag, flags=re.IGNORECASE)
                if src:
                    self.assertFalse(src.group(1).startswith(("https://", "http://")), tag)

    def test_no_inline_scripts_or_event_handlers(self):
        for page in ("index.html", "whitepaper.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            self.assertNotRegex(html, r"<script(?![^>]+src=)")
            self.assertNotRegex(html, r"\\son[a-z]+\\s*=")

    def test_all_local_asset_references_exist(self):
        for page in ("index.html", "whitepaper.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            for attr in ("src", "href"):
                for value in re.findall(attr + r"""=["']([^"']+)["']""", html):
                    if value.startswith(("https://", "http://", "#", "mailto:", "tel:")):
                        continue
                    if value.startswith("data:"):
                        continue
                    if value.endswith((".css", ".js", ".svg", ".png", ".jpg", ".webp")):
                        self.assertTrue((ROOT / value.split("#")[0]).exists(), f"{page}: {value}")


if __name__ == "__main__":
    unittest.main()

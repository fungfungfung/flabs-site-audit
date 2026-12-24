import unittest
from flabs_site_audit import audit_html_and_headers, format_markdown

class TestCli(unittest.TestCase):
    def test_html_scoring_and_markdown(self):
        html = '<html lang="en"><head><meta property="og:title" content="A"><meta property="og:description" content="B"><meta property="og:image" content="C"><link rel="canonical" href="https://x.com"><script type="application/ld+json">{"@type":"WebSite"}</script></head><body><main><img src="a" alt="ok"></main></body></html>'
        hdrs = {"strict-transport-security": "1", "content-security-policy": "default-src 'self'", "x-content-type-options": "nosniff", "x-frame-options": "DENY", "referrer-policy": "no-referrer", "permissions-policy": "camera=()"}
        r = audit_html_and_headers("https://x.com", 200, hdrs, html)
        r["robots"] = {"score": 100, "grade": "A"}
        r["overallScore"] = 100
        self.assertEqual(r["schema"]["score"], 100)
        self.assertEqual(r["headers"]["score"], 100)
        self.assertEqual(r["a11y"]["score"], 100)
        self.assertIn("100/100 (Grade A)", format_markdown(r))

if __name__ == "__main__":
    unittest.main()

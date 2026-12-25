"""Builds sitemap.xml from the public pages in the repository.

Rules:
- every .html file in the repository root is a page; index.html is the home page "/";
- a page with <meta name="robots" content="noindex"> is left out;
- the admin panel, sign-in and the student cabinet live inside index.html behind "#..." links,
  so they never become separate addresses and never appear here;
- lastmod is the date of the last commit that changed the page.
"""
import pathlib, re, subprocess, sys
from xml.sax.saxutils import escape

SITE = "https://www.onlaynsinaqakademiyasi.com"

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")

def lastmod(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path.name],
                             cwd=root, capture_output=True, text=True, check=True).stdout.strip()
        return out or None
    except Exception:
        return None

pages = []
for f in sorted(root.glob("*.html")):
    name = f.name
    if name == "404.html" or name.startswith("google"):
        continue
    html = f.read_text(encoding="utf-8", errors="ignore")
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'][^"\']*noindex', html, re.I):
        continue
    url = SITE + "/" if name == "index.html" else SITE + "/" + name[:-5]
    pages.append((url, lastmod(f), "1.0" if name == "index.html" else "0.8"))

pages.sort(key=lambda p: (p[0] != SITE + "/", p[0]))
lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, mod, pr in pages:
    lines.append("  <url>")
    lines.append(f"    <loc>{escape(url)}</loc>")
    if mod:
        lines.append(f"    <lastmod>{mod}</lastmod>")
    lines.append(f"    <priority>{pr}</priority>")
    lines.append("  </url>")
lines.append("</urlset>")
(root / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(p[0] for p in pages))

"""Makes the section pages from index.html: /sinaqlar, /muellimler, /kurslar, /tarifler, /elaqe.

Each page is the same site (same code, same login), but with its own title, description,
canonical address and H1. When the page opens, the site shows only that section.
Run it after every change of index.html (the GitHub Action does this by itself).
"""
import html, pathlib, re, sys

SITE = "https://www.onlaynsinaqakademiyasi.com"
PAGES = {
    "sinaqlar": ("Sınaqlar", "Onlayn sınaqlar: pulsuz və ödənişli testlər | OSA",
                 "Fənlər üzrə onlayn sınaqlar: pulsuz və ödənişli testlər, nəticə dərhal. Buraxılış, blok və magistratura imtahanlarına Onlayn Sınaq Akademiyasında hazırlaşın."),
    "muellimler": ("Müəllimlərimiz", "Müəllimlər: onlayn dərs və hazırlıq | OSA",
                   "Onlayn Sınaq Akademiyasının müəllimləri: təhsili, təcrübəsi və tanıtım videosu. Müəllimi seçin, kursuna yazılın və canlı dərslərə qoşulun."),
    "kurslar": ("Hazırlıq kursları", "Hazırlıq kursları: buraxılış və blok | OSA",
                "Buraxılış və blok imtahanlarına onlayn hazırlıq kursları. Kursu, fənni və müəllimi seçin, sorğu göndərin və uyğun qrupa qoşulun."),
    "tarifler": ("Müəllimlər üçün tariflər: Free və Pro", "Müəllimlər üçün tariflər: Free və Pro | OSA",
                 "Müəllimlər üçün tariflər: 7 şagirdə qədər pulsuz, sonra şagird sayına görə Pro. Canlı dərs, lövhə, sınaq və quiz bir paneldə."),
    "elaqe": ("Əlaqə", "Əlaqə | Onlayn Sınaq Akademiyası",
              "Onlayn Sınaq Akademiyası ilə əlaqə: WhatsApp 055 696 42 50, Bakı şəhəri. Kurs, sınaq və ödəniş sualları üçün bizə yazın."),
}
SECTION_ID = {"sinaqlar": "tests", "muellimler": "teach", "kurslar": "kurs", "tarifler": "tarif", "elaqe": "elaqe"}

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
src = (root / "index.html").read_text(encoding="utf-8")

def sub1(pattern, repl, text, what):
    new, n = re.subn(pattern, repl, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"pages.py: could not find {what}")
    return new

for slug, (h1, title, desc) in PAGES.items():
    url = f"{SITE}/{slug}"
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    out = src
    out = sub1(r"<title>.*?</title>", f"<title>{t}</title>", out, "title")
    out = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">', out, "description")
    out = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', out, "canonical")
    out = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', out, "og:url")
    out = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">', out, "og:title")
    out = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">', out, "og:description")
    # one H1 per page: the first-screen heading of the home page steps down, the section heading becomes the H1
    out = sub1(r'<div class="hx-t"><h1>(.*?)</h1>', r'<div class="hx-t"><h2 class="hx-h">\1</h2>', out, "home H1")
    sid = SECTION_ID[slug]
    out = sub1(r'(id="' + sid + r'"><div class="wrap[^"]*">)<h2 class="rv">.*?</h2>',
               r'\1<h1 class="rv">' + html.escape(h1) + '</h1>', out, f"section {sid} heading")
    (root / f"{slug}.html").write_text(out, encoding="utf-8")
    print(f"{slug}.html  <- {title}")

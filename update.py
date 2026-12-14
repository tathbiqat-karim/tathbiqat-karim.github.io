#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update.py — يحدّث بيانات البرامج في الصفحات من ملفات الـAPK.

الاستخدام:
    python3 update.py                    # يقرا downloads/*.apk ويكتب الحجم و MD5
    python3 update.py --version rafiq-almuslim 1.38
    python3 update.py --domain https://example.com   # يعمل sitemap.xml ويحدّث robots.txt
    python3 update.py --check            # يعرض الناقص بس، من غير ما يكتب حاجة

مفيش مكتبات خارجية. بيشتغل بـ Python 3 بس.
"""

import argparse
import hashlib
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))

APPS = [
    {"slug": "rafiq-almuslim", "apk": "rafiq-almuslim-1.38.apk", "page": "apps/rafiq-almuslim.html", "shots": 4},
    {"slug": "karimsat",       "apk": "karimsat.apk",       "page": "apps/karimsat.html",       "shots": 4},
    {"slug": "azbat-tabak",    "apk": "azbat-tabak.apk",    "page": "apps/azbat-tabak.html",    "shots": 5},
]

PAGES = [
    ("index.html", "1.0", "weekly"),
    ("install.html", "0.8", "monthly"),
    ("about.html", "0.6", "monthly"),
    ("contact.html", "0.5", "yearly"),
    ("privacy.html", "0.4", "yearly"),
    ("terms.html", "0.4", "yearly"),
    ("apps/rafiq-almuslim.html", "0.9", "weekly"),
    ("apps/karimsat.html", "0.9", "weekly"),
    ("apps/azbat-tabak.html", "0.9", "weekly"),
]


def md5_of(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def human_size(n):
    mb = n / (1024.0 * 1024.0)
    return ("%.1f" % mb).rstrip("0").rstrip(".") + " ميجا"


def set_value(html, field, value):
    pat = re.compile(r'(<b[^>]*data-meta="%s"[^>]*>)(.*?)(</b>)' % re.escape(field), re.S)
    return pat.sub(lambda m: m.group(1) + value + m.group(3), html)


def unhide_row(html, field):
    pat = re.compile(r'<li data-meta-row hidden>((?:(?!</li>).)*data-meta="%s"(?:(?!</li>).)*)</li>' % re.escape(field), re.S)
    return pat.sub(lambda m: "<li data-meta-row>" + m.group(1) + "</li>", html)


def patch_page(path, fields):
    """fields: dict من اسم الحقل للقيمة. بيرجع True لو الملف اتغير."""
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
    new = html
    for field, value in fields.items():
        new = set_value(new, field, value)
        new = unhide_row(new, field)
    if new != html:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        return True
    return False


def write_sitemap(domain):
    domain = domain.rstrip("/")
    today = date.today().isoformat()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for page, prio, freq in PAGES:
        lines += ["  <url>",
                  "    <loc>%s/%s</loc>" % (domain, page),
                  "    <lastmod>%s</lastmod>" % today,
                  "    <changefreq>%s</changefreq>" % freq,
                  "    <priority>%s</priority>" % prio,
                  "  </url>"]
    lines.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    rpath = os.path.join(ROOT, "robots.txt")
    with open(rpath, "r", encoding="utf-8") as f:
        robots = f.read()
    robots = re.sub(r"^#\s*Sitemap:.*$", "Sitemap: %s/sitemap.xml" % domain, robots, flags=re.M)
    if "Sitemap:" not in robots:
        robots = robots.rstrip() + "\n\nSitemap: %s/sitemap.xml\n" % domain
    with open(rpath, "w", encoding="utf-8") as f:
        f.write(robots)
    print("sitemap.xml + robots.txt: تم (%s)" % domain)


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--version", nargs=2, action="append", metavar=("SLUG", "VER"))
    ap.add_argument("--domain")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    versions = dict(args.version or [])
    missing = []

    for app in APPS:
        apk_path = os.path.join(ROOT, "downloads", app["apk"])
        fields = {}
        if os.path.exists(apk_path):
            size = os.path.getsize(apk_path)
            fields["size"] = human_size(size)
            fields["md5"] = md5_of(apk_path)
            print("%-16s %-10s md5 %s" % (app["slug"], fields["size"], fields["md5"]))
        else:
            missing.append("downloads/%s" % app["apk"])

        if app["slug"] in versions:
            fields["version"] = versions[app["slug"]]

        if fields and not args.check:
            changed = patch_page(os.path.join(ROOT, app["page"]), fields)
            if changed:
                print("%-16s صفحة البرنامج اتحدّثت" % app["slug"])

        for i in range(1, app["shots"] + 1):
            shot = "assets/shots/%s-%d.png" % (app["slug"], i)
            if not os.path.exists(os.path.join(ROOT, shot)):
                missing.append(shot)
        png_icon = "assets/icons/%s.png" % app["slug"]
        if not os.path.exists(os.path.join(ROOT, png_icon)):
            missing.append(png_icon + "  (اختياري: الأيقونة الحقيقية بدل الرسم المؤقت)")

    if args.domain and not args.check:
        write_sitemap(args.domain)

    if missing:
        print("\nناقص قبل النشر (الموقع بيشتغل من غيرهم، بس مش مكتمل):")
        for m in missing:
            print("  - " + m)
    else:
        print("\nكل حاجة موجودة.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

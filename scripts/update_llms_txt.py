#!/usr/bin/env python3
"""Refresh the blog post list in llms.txt from blog/index.html and blog/*.html.

Usage (from anywhere):
    python3 scripts/update_llms_txt.py           # rewrite llms.txt if needed
    python3 scripts/update_llms_txt.py --check   # exit 1 if llms.txt is out of date

Rules:
- The blog index (blog/index.html) lists every published post as a post card,
  newest first. That order is used for the llms.txt blog list.
- Posts already listed in llms.txt keep their current title.
- New posts are added at the top of the blog list (newest first).
- Entries whose blog/*.html file no longer exists are removed.
- Posts marked noindex are skipped.
Running it twice changes nothing the second time (idempotent).
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://chaparralparkhomes.com"

SECTION = "## Blog: The 85250 Journal"
INDEX_LINE_RE = re.compile(r"^- \[.*?\]\(" + re.escape(SITE + "/blog/index.html") + r"\)\s*$")
ENTRY_RE = re.compile(r"^- \[(.*)\]\(" + re.escape(SITE) + r"/blog/([^)\s]+)\)\s*$")


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def post_title(fname):
    src = read(os.path.join("blog", fname))
    m = re.search(r"<h1[^>]*>(.*?)</h1>", src, re.S)
    title = m.group(1) if m else re.search(r"<title>(.*?)</title>", src, re.S).group(1)
    return html.unescape(re.sub(r"<[^>]+>", "", title)).strip()


def is_noindex(fname):
    src = read(os.path.join("blog", fname))
    m = re.search(r'<meta[^>]*name="robots"[^>]*content="([^"]*)"', src)
    return bool(m and "noindex" in m.group(1).lower())


def published_posts():
    idx = read("blog/index.html")
    order = []
    for block in re.split(r'class="card post-card">', idx)[1:]:
        m = re.search(r'<h3><a href="([^"]+\.html)"', block)
        if m and m.group(1) not in order:
            order.append(m.group(1))
    files = {f for f in os.listdir(os.path.join(ROOT, "blog")) if f.endswith(".html") and f != "index.html"}
    missing = files - set(order)
    if missing:
        sys.exit("blog/index.html is missing post cards for: " + ", ".join(sorted(missing)))
    return [f for f in order if f in files and not is_noindex(f)]


def entry(fname, title=None):
    return "- [%s](%s/blog/%s)" % (title or post_title(fname), SITE, fname)


def rebuild(text):
    lines = text.split("\n")
    try:
        start = lines.index(SECTION)
    except ValueError:
        sys.exit("llms.txt has no section " + SECTION)
    end = start + 1
    while end < len(lines) and not lines[end].startswith("## "):
        end += 1
    body = lines[start + 1:end]
    trailing_blank = []
    while body and body[-1].strip() == "":
        trailing_blank.insert(0, body.pop())

    index_lines = [l for l in body if INDEX_LINE_RE.match(l)]
    existing = {}
    others = []
    for l in body:
        m = ENTRY_RE.match(l)
        if m and not INDEX_LINE_RE.match(l):
            existing.setdefault(m.group(2), m.group(1))
        elif not INDEX_LINE_RE.match(l) and l.strip():
            others.append(l)

    posts = published_posts()
    live = set(posts)
    new = [f for f in posts if f not in existing]
    prev_order = [f for f in existing if f in live]

    new_body = index_lines + others
    new_body += [entry(f) for f in new]
    new_body += [entry(f, existing[f]) for f in prev_order]
    return "\n".join(lines[:start + 1] + new_body + trailing_blank + lines[end:])


def main():
    check = "--check" in sys.argv[1:]
    path = os.path.join(ROOT, "llms.txt")
    old = read("llms.txt")
    new = rebuild(old)
    count = len(published_posts())
    if new == old:
        print("llms.txt is up to date (%d blog posts)." % count)
        return 0
    if check:
        print("llms.txt is out of date.")
        return 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)
    print("llms.txt updated (%d blog posts)." % count)
    return 0


if __name__ == "__main__":
    sys.exit(main())

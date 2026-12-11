#!/usr/bin/env python3
"""Build the Markdown (BonBon) version of the iSEÁNREISER blog.

This script generates ONLY Markdown files: the Markdown post pages, the
Markdown home page, the Markdown static pages (About, Contact, AI
disclosure), the Markdown archive pages, the table of contents OPML, and
the Markdown RSS feed. It never generates or touches any HTML.

Layout
------
This repository (sean-reiser-markdown-blog-builder) holds the builder and
the post sources. The generated files go into the blog repository
(seanreiser.github.io), alongside their HTML twins, in the same directory
tree: each Markdown file sits next to its HTML twin, so swapping .html
for .md in the address pulls up the Markdown version.

Run it from this repository's root:

    python3 build_markdown.py --site-dir <path to the blog repo checkout>

It reads posts.json (the article list: source file, output path, pubDate,
type, title), posts/*.md (the post sources), footer.md, and the three
retained static-page texts, and writes the generated files under
--site-dir. Running it twice produces the same output.

Decisions baked in here (all made Dec 9-10, 2026; see MEMORY.md):
- Home page: 10 posts in plain newest-first date order; no pinned
  post in Markdown (decided Dec 10, 2026; the HTML site's pin on
  Reboot is separate and untouched). A post's pinned/pinned_until
  fields in posts.json, if present, are currently ignored by this
  build, so a pinned post can be restored later without re-entering
  the data.
- Single post pages carry a visible title/date header at the top of
  the body, because BonBon shows the front-matter title only in the
  browser tab, not on the page: long posts get an H1 with the title
  plus a date line, short posts get an H1 with the date and no
  separate date line. The header is added at post-page render time
  only, so the home page (which supplies its own H2 heading and date
  for each post) and the feed (which carries the post text as the
  description) never repeat it.
- BonBon front matter: author, pubDate in RSS date format, urlPrev /
  urlNext as chronological neighbours, title for long posts.
- The same footer (footer.md) is stamped on every Markdown page at each
  rebuild; editing footer.md updates the footer everywhere.
- Separate Markdown RSS feed: index-md.xml, same posts as feed.xml but
  linking to the .md pages.
- Archive pages: one archive index plus one page per month, listing posts
  as title plus date, newest first. They go live together with the
  Markdown version.
- Table of contents: .well-known/toc.opml, a calendar tree of years
  holding months holding days, each day a date label plus a link to that
  day's Markdown file.
- Internal links are rewritten to the Markdown pages at build time.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

SITE_TITLE = "iSEÁNREISER"
SITE_URL = "https://seanreiser.github.io"
AUTHOR = "Seán Reiser"
TAGLINE = "~ is where the <3 is"

# A link target counts as internal when it is a bare filename or a
# root-relative path inside the site (no scheme, no mailto:).
_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")

# Lines at the top of a post source file that are drafting metadata, not
# post content: the title line, the byline, the date/type/status lines,
# and a "# Title" heading. Everything up to the first blank line after
# those is the header block; the post body follows it.
_HEADER_LINE_RES = [
    re.compile(r"^#\s+.*$"),                    # "# Reboot"
    re.compile(r"^Short post — .*$"),            # short-post title line
    re.compile(r"^Lorem Ipsum Dolor Sit Amet$"),  # long test-post title
    re.compile(r"^By .*$"),
    re.compile(r"^Draft — .*$"),
    re.compile(r"^Date: .*$"),
    re.compile(r"^Type: (long|short)$"),
    re.compile(r"^Tags: .*$"),
    re.compile(r"^Status: .*$"),
]


def parse_rfc2822(value):
    """Parse an RFC 2822 date into an aware datetime."""
    return datetime.strptime(value, "%a, %d %b %Y %H:%M:%S %z")


def format_rfc2822(moment):
    """Format an aware datetime as an RFC 2822 date."""
    return moment.strftime("%a, %d %b %Y %H:%M:%S %z")


def strip_front_matter(text):
    """Remove a leading YAML front-matter block (--- ... ---), if any."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5:]
    return text


def parse_post_body(source_text):
    """Return the post body from a source file: header lines dropped.

    The source files carry a small header block (title line, byline,
    date/type/status lines) above the body. Those lines are drafting
    metadata, not post content, so they are dropped here; the title and
    date live in posts.json and in the front matter instead.
    """
    text = strip_front_matter(source_text)
    lines = text.split("\n")
    i = 0
    # Skip the header block: blank lines and lines matching the known
    # header patterns (title line, byline, date/type/status lines, and
    # a "# Title" heading). The first line that is neither ends the
    # header block and starts the body.
    while i < len(lines):
        line = lines[i]
        if line.strip() == "":
            i += 1
        elif any(p.match(line) for p in _HEADER_LINE_RES):
            i += 1
        else:
            break
    return "\n".join(lines[i:]).strip() + "\n"


def rewrite_internal_links(text):
    """Rewrite internal links in Markdown text to the Markdown pages.

    Internal links become site-root-relative paths so they resolve from
    any folder depth: feed.xml becomes /index-md.xml, and an .html link
    becomes the matching .md link. External links are left alone.
    """
    def replace(match):
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "/", "#")):
            return match.group(0)
        if target == "feed.xml":
            return "[%s](/index-md.xml)" % label
        if target.endswith(".html"):
            return "[%s](/%s)" % (label, target[:-5] + ".md")
        return match.group(0)

    return _LINK_RE.sub(replace, text)


def rewrite_footer_links(text):
    """Make relative links in the stamped footer site-root-relative.

    The footer is stamped on pages at every folder depth, so a relative
    link such as ai-disclosure.md would break on dated post pages.
    Root-relative links resolve from any depth.
    """
    def replace(match):
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "/")):
            return match.group(0)
        return "[%s](/%s)" % (label, target)

    return _LINK_RE.sub(replace, text)


def load_footer(repo_dir):
    """Load footer.md, dropping its leading build-note HTML comment."""
    text = (repo_dir / "footer.md").read_text(encoding="utf-8")
    text = re.sub(r"^\s*<!--.*?-->\s*", "", text, flags=re.DOTALL)
    return rewrite_footer_links(text.strip())


def front_matter(fields):
    """Render a YAML front-matter block from an ordered list of pairs."""
    lines = ["---"]
    for key, value in fields:
        lines.append("%s: %s" % (key, value))
    lines.append("---")
    return "\n".join(lines) + "\n"


def with_footer(body, footer):
    """Append the footer to a page body, separated by a horizontal rule."""
    return body.rstrip() + "\n\n---\n\n" + footer + "\n"


def load_posts(repo_dir):
    """Load posts.json and parse each post source. Returns posts sorted
    oldest first (chronological order, for urlPrev/urlNext)."""
    manifest = json.loads((repo_dir / "posts.json").read_text(encoding="utf-8"))
    posts = []
    for entry in manifest["posts"]:
        source = (repo_dir / "posts" / entry["source"]).read_text(encoding="utf-8")
        post = dict(entry)
        post["body"] = rewrite_internal_links(parse_post_body(source))
        post["pubdate_dt"] = parse_rfc2822(entry["pubDate"])
        posts.append(post)
    posts.sort(key=lambda p: p["pubdate_dt"])
    return posts


def neighbours(posts):
    """Map each post's output path to its chronological neighbours."""
    result = {}
    for i, post in enumerate(posts):
        prev_path = "/" + posts[i - 1]["output"] if i > 0 else None
        next_path = "/" + posts[i + 1]["output"] if i < len(posts) - 1 else None
        result[post["output"]] = (prev_path, next_path)
    return result


def post_page_header(post):
    """The visible title/date header at the top of a single post page.

    BonBon shows the front-matter title only in the browser tab, not
    on the page, so a reader opening a post directly would see no
    title or date. Long posts get an H1 with the title plus a date
    line; short posts have no title, so they get an H1 with the date
    and no separate date line. This header is added at post-page
    render time only: the home page supplies its own H2 heading and
    date for each post, and the feed carries the bare post text, so
    neither repeats it.
    """
    if post["type"] == "long":
        return "# %s\n\n%s\n\n" % (post["title"], post["date_label"])
    return "# %s\n\n" % post["date_label"]


def render_post_page(post, prev_path, next_path, footer):
    fields = []
    if post["type"] == "long":
        fields.append(("title", post["title"]))
    fields.append(("author", AUTHOR))
    fields.append(("pubDate", post["pubDate"]))
    if prev_path:
        fields.append(("urlPrev", prev_path))
    if next_path:
        fields.append(("urlNext", next_path))
    body = post_page_header(post) + post["body"]
    return front_matter(fields) + "\n" + with_footer(body, footer)


def render_home(posts, footer):
    """The Markdown home page: header, Recent posts, full text of every
    post in plain newest-first date order, footer at the end. No pinned
    post in Markdown: every post appears once, in date order."""
    ordered = sorted(posts, key=lambda p: p["pubdate_dt"], reverse=True)

    parts = []
    parts.append("# [%s](index.md)" % SITE_TITLE)
    parts.append("")
    parts.append("[Home](index.md) | [Contact](contact.md) | [About](about.md) | [Archives](archives.md)")
    parts.append("")
    parts.append("## Recent posts")
    for post in ordered:
        parts.append("")
        if post["type"] == "long":
            parts.append("## %s" % post["title"])
            parts.append("")
            parts.append(post["date_label"])
        else:
            parts.append("## %s" % post["date_label"])
        parts.append("")
        parts.append(post["body"].rstrip())
        parts.append("")
        parts.append("---")
    parts.append("")
    parts.append(footer)
    return "\n".join(parts) + "\n"


def extract_about(repo_dir):
    """About body: the three real paragraphs from about-page-text.md,
    with the drafting labels ("Paragraph 1:") and file notes dropped."""
    text = (repo_dir / "about-page-text.md").read_text(encoding="utf-8")
    section = text.split("## About", 1)[1]
    paragraphs = []
    for line in section.split("\n"):
        line = line.strip()
        match = re.match(r"^Paragraph \d+: (.*)$", line)
        if match:
            paragraphs.append(match.group(1))
    text = "\n\n".join(paragraphs)
    # The retained text notes in parentheses that the email address is a
    # mailto link; make it a real link instead of keeping the note.
    text = text.replace(
        "write to blog@seanreiser.com. "
        "(The email links to mailto:blog@seanreiser.com.)",
        "write to [blog@seanreiser.com](mailto:blog@seanreiser.com).")
    return text + "\n"


def extract_contact(repo_dir):
    """Contact body: intro paragraph plus the contact list, with the
    drafting notes dropped and the list lines turned into real links."""
    text = (repo_dir / "contact-page-text.md").read_text(encoding="utf-8")
    section = text.split("## Contact", 1)[1]
    lines = [line.strip() for line in section.split("\n")]
    # Drop the trailing design note ("No Bluesky link. No contact form.").
    lines = [line for line in lines if not line.startswith("No Bluesky")]
    body_lines = []
    for line in lines:
        match = re.match(r"^- (\w+) — (\S+) — (\S+)$", line)
        if match:
            label, shown, target = match.groups()
            body_lines.append("- %s: [%s](%s)" % (label, shown, target))
        elif line:
            body_lines.append(line)
    # Tight list: list items sit on adjacent lines, blocks separated by
    # blank lines.
    text = "\n\n".join(body_lines)
    text = text.replace("\n\n- ", "\n- ")
    return text + "\n"


def extract_ai_disclosure(repo_dir):
    """AI disclosure body: the full draft minus the title line, the
    draft/status lines, and the trailing notes-to-Seán section."""
    text = (repo_dir / "ai-disclosure-page-draft.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    kept = []
    for line in lines:
        if line.startswith("# AI disclosure"):
            continue
        if line.startswith(("Draft — ", "Status: ")):
            continue
        if line.startswith("Notes for Seán:"):
            break
        kept.append(line)
    body = "\n".join(kept)
    # Drop the horizontal rule that separated the draft from its notes.
    body = re.sub(r"\n---\s*$", "", body.rstrip())
    return body.strip() + "\n"


def render_static(title, body, footer):
    fields = [("title", title), ("author", AUTHOR)]
    return front_matter(fields) + "\n" + with_footer(body, footer)


def render_archives(posts, footer):
    """Markdown archive pages: an index plus one page per month.

    Filenames (not decided yet when this was written; flag for Seán):
    archives.md for the index, archives/YYYY-MM.md for each month.
    """
    months = {}
    for post in posts:
        key = (post["pubdate_dt"].year, post["pubdate_dt"].month)
        months.setdefault(key, []).append(post)
    month_keys = sorted(months, reverse=True)

    index_parts = ["---", "title: Archives", "author: %s" % AUTHOR, "---", "",
                   "# Archives", ""]
    for year, month in month_keys:
        month_posts = months[(year, month)]
        label = datetime(year, month, 1).strftime("%B %Y")
        index_parts.append("- [%s](archives/%04d-%02d.md) — %d %s" % (
            label, year, month, len(month_posts),
            "post" if len(month_posts) == 1 else "posts"))
    index_parts.append("")
    index_parts.append("---")
    index_parts.append("")
    index_parts.append(footer)
    index_text = "\n".join(index_parts) + "\n"

    month_pages = {}
    for year, month in month_keys:
        month_posts = sorted(months[(year, month)],
                             key=lambda p: p["pubdate_dt"], reverse=True)
        label = datetime(year, month, 1).strftime("%B %Y")
        parts = ["---", "title: %s" % label, "author: %s" % AUTHOR, "---", "",
                 "# %s" % label, ""]
        for post in month_posts:
            display = post.get("topic") or post["title"]
            parts.append("- [%s](/%s) — %s" % (
                display, post["output"], post["date_label"]))
        parts.append("")
        parts.append("---")
        parts.append("")
        parts.append(footer)
        month_pages["archives/%04d-%02d.md" % (year, month)] = \
            "\n".join(parts) + "\n"
    return index_text, month_pages


def render_toc(posts):
    """toc.opml: a calendar tree of years holding months holding days.
    Each day is a date label plus a link to that day's Markdown file.
    A day with more than one post links to that day's newest post."""
    by_day = {}
    for post in posts:
        by_day.setdefault(post["pubdate_dt"].date(), []).append(post)
    days = sorted(by_day, reverse=True)

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<opml version="2.0">',
             '  <head>',
             '    <title>%s</title>' % xml_escape(SITE_TITLE),
             '  </head>',
             '  <body>']
    years = {}
    for day in days:
        years.setdefault(day.year, {}).setdefault(day.month, []).append(day)
    for year in sorted(years, reverse=True):
        lines.append('    <outline text="%d">' % year)
        for month in sorted(years[year], reverse=True):
            month_label = datetime(year, month, 1).strftime("%B")
            lines.append('      <outline text="%s">' % month_label)
            for day in years[year][month]:
                newest = max(by_day[day], key=lambda p: p["pubdate_dt"])
                label = day.strftime("%B %-d, %Y")
                lines.append('        <outline text="%s" url="%s/%s" />' % (
                    label, SITE_URL, newest["output"]))
            lines.append('      </outline>')
        lines.append('    </outline>')
    lines.append('  </body>')
    lines.append('</opml>')
    return "\n".join(lines) + "\n"


def _html_paragraphs(body_markdown):
    """Render body paragraphs as HTML <p> elements, for the feed.

    Only Markdown links are converted; everything else is carried over
    as plain text. Used for the long-post feed descriptions."""
    html_parts = []
    for paragraph in body_markdown.strip().split("\n\n"):
        paragraph = paragraph.replace("\n", " ")
        paragraph = _LINK_RE.sub(
            lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)),
            paragraph)
        html_parts.append("<p>%s</p>" % paragraph)
    return "".join(html_parts)


def render_feed(posts):
    """index-md.xml: the Markdown RSS feed. Same posts as feed.xml, but
    linking to the .md pages. lastBuildDate is the newest post's pubDate
    so re-running the build produces identical output."""
    ordered = sorted(posts, key=lambda p: p["pubdate_dt"], reverse=True)
    last_build = format_rfc2822(ordered[0]["pubdate_dt"])
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
             '  <channel>',
             '    <title>%s</title>' % xml_escape(SITE_TITLE),
             '    <link>%s/index.md</link>' % SITE_URL,
             '    <description>%s</description>' % xml_escape(TAGLINE),
             '    <language>en-us</language>',
             '    <lastBuildDate>%s</lastBuildDate>' % last_build,
             '    <atom:link href="%s/index-md.xml" rel="self" '
             'type="application/rss+xml" />' % SITE_URL]
    for post in ordered:
        url = "%s/%s" % (SITE_URL, post["output"])
        lines.append('    <item>')
        lines.append('      <title>%s</title>' % xml_escape(post["title"]))
        lines.append('      <link>%s</link>' % url)
        lines.append('      <guid isPermaLink="true">%s</guid>' % url)
        lines.append('      <pubDate>%s</pubDate>' % post["pubDate"])
        if post["type"] == "long":
            description = "<![CDATA[%s]]>" % _html_paragraphs(post["body"])
        else:
            description = xml_escape(post["body"].strip())
        lines.append('      <description>%s</description>' % description)
        lines.append('    </item>')
    lines.append('  </channel>')
    lines.append('</rss>')
    return "\n".join(lines) + "\n"


def write(site_dir, rel_path, content):
    path = site_dir / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return rel_path


def build(repo_dir, site_dir):
    footer = load_footer(repo_dir)
    posts = load_posts(repo_dir)
    near = neighbours(posts)
    written = []

    for post in posts:
        prev_path, next_path = near[post["output"]]
        written.append(write(
            site_dir, post["output"],
            render_post_page(post, prev_path, next_path, footer)))

    written.append(write(site_dir, "index.md", render_home(posts, footer)))
    written.append(write(site_dir, "about.md", render_static(
        "About", extract_about(repo_dir), footer)))
    written.append(write(site_dir, "contact.md", render_static(
        "Contact", extract_contact(repo_dir), footer)))
    written.append(write(site_dir, "ai-disclosure.md", render_static(
        "AI disclosure", extract_ai_disclosure(repo_dir), footer)))

    index_text, month_pages = render_archives(posts, footer)
    written.append(write(site_dir, "archives.md", index_text))
    for rel_path, text in sorted(month_pages.items()):
        written.append(write(site_dir, rel_path, text))

    written.append(write(site_dir, ".well-known/toc.opml",
                         render_toc(posts)))
    written.append(write(site_dir, "index-md.xml", render_feed(posts)))
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build the Markdown (BonBon) version of the blog.")
    parser.add_argument("--site-dir", required=True,
                        help="Directory the generated Markdown files go "
                             "into (the blog repository checkout).")
    args = parser.parse_args(argv)
    repo_dir = Path(__file__).resolve().parent
    site_dir = Path(args.site_dir).expanduser().resolve()
    written = build(repo_dir, site_dir)
    for rel_path in written:
        print("wrote %s" % rel_path)
    print("done: %d files" % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())

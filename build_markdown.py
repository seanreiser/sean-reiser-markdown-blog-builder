#!/usr/bin/env python3
"""Build the Markdown (BonBon) version of the SeanReiser.com blog.

Input is the Jekyll source tree; output goes into the built site
directory (``_site``) alongside the HTML twins, so swapping .html for
.md in an address pulls up the Markdown version. This script generates
ONLY Markdown-side files (post pages, home, static pages, archives,
table-of-contents OPML, Markdown RSS feed); it never generates or
touches HTML, and it never writes into the Jekyll source tree itself
(only into --site-dir, which is normally <source>/_site).

Usage (run after the Jekyll build, e.g. from the site repo root):

    python3 _tools/build_markdown.py \
        --source-dir <jekyll source> \
        --site-dir <output _site> \
        --site-url https://seanreiser.com

Defaults: --source-dir is the parent of this script's _tools folder;
--site-dir is <source-dir>/_site; --site-url comes from the ``url:``
line of <source-dir>/_config.yml if present, else
https://seanreiser.com. Python 3 standard library only.

Inputs
------
- <source-dir>/_posts/YYYY-MM-DD-<slug>.md with YAML front matter:
  layout, title (long posts: just the title, e.g. "Reboot"; short
  posts: "Short post — December 10, 2026: Sans AI"), topic (short
  posts only, label without date), date (2026-12-10 21:30:00 -0500),
  type (short|long), tags (inline [a, b] list), optionally subtitle
  (long posts only; shown under the title and carried into the
  Markdown feed), and optionally pinned / pinned_until (Reboot only;
  parsed but not used here — see below). The body is plain Markdown.
  Posts tagged "AI tips" get the shared closing note after the body.
- <source-dir>/about.md, contact.md, ai-disclosure.md: Jekyll static
  pages. Their front matter is stripped and their bodies are reused
  for the BonBon versions; the Jekyll source files are never copied
  as-is. A missing static source is skipped with a warning on stderr.
- _tools/footer.md (looked for in <source-dir>/_tools/ first, then
  next to this script): stamped on every Markdown page.

Outputs (all under --site-dir)
------------------------------
- YYYY/MM/DD/<slug>.md per post, with BonBon front matter: title
  (long posts only), author, pubDate in RFC 822 format keeping the
  offset given in the post date, urlPrev/urlNext root-relative paths
  to the chronological neighbours (omitted at the ends). The body
  opens with a visible header (long: "# Title" plus a date label;
  short: "# <date label>"), because BonBon shows the front-matter
  title only in the browser tab. Internal links are rewritten to the
  Markdown pages (.html -> .md root-relative, /feed.xml ->
  /index-md.xml), then a horizontal rule and the footer.
- index.md home page: wordmark heading, menu (Home | About Seán |
  Contact Information | Archives), "## Recent posts", then the full
  text of the 10 newest posts in plain newest-first order. The
  pinned post is NOT special in Markdown (decided Dec 10, 2026), so
  Reboot appears only if it is among the newest 10; pinned /
  pinned_until are ignored by this build.
- about.md / contact.md / ai-disclosure.md BonBon versions, titled
  "About Seán" / "Contact Information" / "AI disclosure".
- archives.md index plus archives/YYYY-MM.md month pages listing
  posts newest first (topic label for short posts, title for long).
- topics/<slug>.md per tag enabled in `topic_pages` in _config.yml:
  the Markdown twin of the generated topic page, listing every post
  carrying that tag, newest first, same display style as the
  archives month pages. No hardcoded list, no intro text; enabling
  another topic is a config change.
- .well-known/toc.opml: calendar tree year > month > day; each day
  links (absolute URL) to that day's newest post .md.
- index-md.xml: Markdown RSS feed; channel link <site-url>/index.md,
  items link to the .md pages, long-post descriptions are CDATA HTML
  paragraphs, short-post descriptions are the full text.
- feed.xml is NOT generated here; the Jekyll template handles it.

Footer: the leading HTML comment is stripped, relative links are made
root-relative, and the placeholder https://seanreiser.com/index-md.xml
subscription link is rewritten to <site-url>/index-md.xml, so moving
to the seanreiser.com domain is a one-line _config.yml change.

Running it twice produces the same output (the feed's lastBuildDate
is the newest post's pubDate, not the build time).
"""

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape
import xml.etree.ElementTree as ET

SITE_TITLE = "SeanReiser.com"
DEFAULT_SITE_URL = "https://seanreiser.com"
AUTHOR = "Seán Reiser"
TAGLINE = "~ is where the <3 is"
# BonBon front-matter image: the picture that stands for the page
# (share card). The i by itself, current branding.
SITE_IMAGE_PATH = "/icon-i.png"
HOME_POST_LIMIT = 10
AI_TIPS_TAG = "AI tips"
AI_TIPS_CLOSING_NOTE_HTML = (
    '<aside aria-label="Support these AI tips">'
    '<h2>Support these AI tips</h2>'
    '<p>If you decide to try Muse, please consider using my referral '
    'code. Please <a href="https://muse.ai/join">join Muse</a>, '
    'then redeem code <strong><code>VOJBDI</code></strong> in Settings '
    'within 48 hours of joining. We will both receive 1 billion Muse '
    'tokens.</p>'
    '<p>Using the code helps support the time I spend experimenting '
    'with Muse and writing more of these tips. There is no obligation, '
    'and these articles will remain free whether you use my code or '
    'not.</p></aside>')

# Static pages: Jekyll source filename -> BonBon title. The output
# filename is the same as the source filename, in --site-dir.
STATIC_PAGES = [
    ("about.md", "About Seán", "about.md"),
    ("now.md", "Now", "now.md"),
    ("contact.md", "Contact Information", "contact.md"),
    ("ai-disclosure.md", "AI disclosure", "ai-disclosure.md"),
    ("accessibility.md", "Accessibility", "accessibility.md"),
    ("privacy.md", "Privacy Policy, Such As It Is", "privacy.md"),
    ("404.html", "Page not found", "404.md"),
]

_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
_POST_FILENAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(.+)\.md$")
_DATE_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})"
    r"(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?)?"
    r"\s*([+-]\d{2}:?\d{2}|Z)?$")


# ---------------------------------------------------------------- dates

def parse_post_date(value, source_name):
    """Parse a Jekyll front-matter date into an aware datetime.

    Accepts "2026-12-10 21:30:00 -0500" and looser variants (date
    only, no seconds, T separator, Z or +HH:MM offset). A missing
    offset is assumed to be -0500 (the blog's Eastern offset as
    written in the existing posts).
    """
    match = _DATE_RE.match(str(value).strip())
    if not match:
        raise ValueError("%s: cannot parse date %r" % (source_name, value))
    year, month, day, hour, minute, second, offset = match.groups()
    if offset in (None, ""):
        tz = timezone(timedelta(hours=-5))
    elif offset == "Z":
        tz = timezone.utc
    else:
        digits = offset.replace(":", "")
        sign = 1 if digits[0] == "+" else -1
        tz = timezone(sign * timedelta(hours=int(digits[1:3]),
                                        minutes=int(digits[3:5])))
    return datetime(int(year), int(month), int(day),
                    int(hour or 0), int(minute or 0), int(second or 0),
                    tzinfo=tz)


def format_rfc2822(moment):
    """Format an aware datetime as an RFC 822 date, keeping its offset."""
    return moment.strftime("%a, %d %b %Y %H:%M:%S %z")


def date_label(moment):
    """'December 10, 2026' — no leading zero on the day."""
    return "%s %d, %d" % (moment.strftime("%B"), moment.day, moment.year)


# --------------------------------------------------------- front matter

def _unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return value


def _parse_value(raw):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        # Split on commas that are not inside quotes.
        items, current, quote = [], [], None
        for char in inner:
            if quote:
                current.append(char)
                if char == quote:
                    quote = None
            elif char in "\"'":
                quote = char
                current.append(char)
            elif char == ",":
                items.append("".join(current))
                current = []
            else:
                current.append(char)
        items.append("".join(current))
        return [_unquote(item) for item in items if item.strip()]
    if raw.lower() in ("true", "yes"):
        return True
    if raw.lower() in ("false", "no"):
        return False
    return _unquote(raw)


def split_front_matter(text, source_name):
    """Split leading YAML front matter from the body.

    Returns (fields dict, body). A small parser for the fields this
    blog uses — scalar values (optionally quoted), inline [a, b]
    lists, booleans, and block lists ("key:" followed by "- item"
    lines). It is not a general YAML parser. A file with no front
    matter returns ({}, whole text).
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            end = i
            break
    if end is None:
        raise ValueError("%s: front matter is never closed" % source_name)

    fields = {}
    current_key = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s+(.*)$", line)
        if item and current_key is not None:
            if not isinstance(fields.get(current_key), list):
                fields[current_key] = []
            fields[current_key].append(_unquote(item.group(1)))
            continue
        pair = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not pair:
            continue  # tolerate anything we do not understand
        current_key = pair.group(1)
        raw = pair.group(2).strip()
        # Drop an unquoted trailing comment ("value  # note").
        if raw and raw[0] not in "\"'[":
            raw = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
        fields[current_key] = _parse_value(raw) if raw else ""
    body = "\n".join(lines[end + 1:])
    return fields, body


def render_front_matter(fields):
    """Render a BonBon YAML front-matter block from ordered pairs."""
    lines = ["---"]
    for key, value in fields:
        lines.append("%s: %s" % (key, value))
    lines.append("---")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- links

def rewrite_internal_links(text):
    """Rewrite internal links in Markdown text to the Markdown pages.

    Internal links become site-root-relative paths so they resolve
    from any folder depth: feed.xml and /feed.xml become
    /index-md.xml, and an .html link (relative or root-relative)
    becomes the matching .md link. External links, mailto:, and
    in-page anchors are left alone; a #fragment is preserved.
    """
    def replace(match):
        label, target = match.group(1), match.group(2).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        path, _, fragment = target.partition("#")
        suffix = ("#" + fragment) if fragment else ""
        if path in ("feed.xml", "/feed.xml", "./feed.xml"):
            return "[%s](/index-md.xml%s)" % (label, suffix)
        if path.endswith(".html"):
            path = path[:-5] + ".md"
            if not path.startswith("/"):
                path = "/" + path.lstrip("./")
            return "[%s](%s%s)" % (label, path, suffix)
        return match.group(0)

    return _LINK_RE.sub(replace, text)


def rewrite_footer_links(text, site_url):
    """Prepare the stamped footer: subscription link host follows
    site_url, and relative links become site-root-relative (the
    footer is stamped on pages at every folder depth)."""
    text = text.replace("https://seanreiser.com/index-md.xml",
                        site_url + "/index-md.xml")

    def replace(match):
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "/")):
            return match.group(0)
        return "[%s](/%s)" % (label, target)

    return _LINK_RE.sub(replace, text)


def load_footer(source_dir, site_url):
    """Load footer.md, dropping its leading build-note HTML comment.

    Looked for in <source-dir>/_tools/ first, then next to this
    script, so the generator also works when invoked from elsewhere
    against a fixture tree.
    """
    candidates = [source_dir / "_tools" / "footer.md",
                  Path(__file__).resolve().parent / "footer.md"]
    for candidate in candidates:
        if candidate.is_file():
            text = candidate.read_text(encoding="utf-8")
            text = re.sub(r"^\s*<!--.*?-->\s*", "", text, flags=re.DOTALL)
            return rewrite_footer_links(text.strip(), site_url)
    raise FileNotFoundError(
        "footer.md not found in %s" % " or ".join(str(c) for c in candidates))


def with_footer(body, footer):
    """Append the footer to a page body, separated by a horizontal rule."""
    return body.rstrip() + "\n\n---\n\n" + footer + "\n"


def ai_tips_closing_note_markdown(heading_level=2):
    """The shared AI tips closing note in Markdown.

    Wording mirrors _includes/ai_tips_closing_note.html; update both
    if the referral offer changes.
    """
    return (
        "%s About this series\n\n"
        "This article is part of [AI for Dreamers…](/topics/ai-tips.md), "
        "a series of tips I publish on a regular basis. They're written "
        "for the dreamers, shapers, singers, and makers, not for the "
        "technorati or the super technically knowledgeable. If you can "
        "describe what you want in plain words, these are for you.\n\n"
        "If you decide to try Muse, please consider using my referral "
        "code. Please [join Muse](https://muse.ai/join), then redeem "
        "code **VOJBDI** in Settings within 48 hours of joining. We will "
        "both receive 1 billion Muse tokens.\n\n"
        "Using the code helps support the time I spend experimenting "
        "with Muse and writing more of these tips. There is no "
        "obligation, and these articles will remain free whether you "
        "use my code or not.\n"
    ) % ("#" * heading_level)


def series_nav_markdown(post):
    """Generic series previous/next navigation, outline driven.

    Mirrors _includes/series_nav.html; .html URLs become .md twins.
    """
    if not post.get("series_name"):
        return ""
    def md(url):
        return url[:-5] + ".md" if url and url.endswith(".html") else url
    parts = []
    if post.get("series_prev_url"):
        parts.append("[← Previous: %s](%s)" % (post["series_prev_title"], md(post["series_prev_url"])))
    parts.append("[All %s](%s)" % (post["series_name"], md(post["series_url"])))
    if post.get("series_next_url"):
        parts.append("[Next: %s →](%s)" % (post["series_next_title"], md(post["series_next_url"])))
    return " · ".join(parts) + "\n"


def post_body_with_closing_note(post, heading_level=2):
    body = post["body"].rstrip() + "\n"
    nav = series_nav_markdown(post)
    if nav:
        body += "\n" + nav
    if AI_TIPS_TAG in (post["tags"] or []):
        body += "\n" + ai_tips_closing_note_markdown(heading_level)
    return body


# ---------------------------------------------------------------- posts

def load_posts(source_dir):
    """Read _posts/*.md. Returns posts sorted oldest first
    (chronological order, for urlPrev/urlNext)."""
    posts_dir = source_dir / "_posts"
    if not posts_dir.is_dir():
        print("warning: no _posts directory at %s; building with no "
              "posts" % posts_dir, file=sys.stderr)
        return []
    posts = []
    seen_outputs = {}
    for path in sorted(posts_dir.glob("*.md")):
        match = _POST_FILENAME_RE.match(path.name)
        if not match:
            print("warning: skipping %s (not YYYY-MM-DD-<slug>.md)"
                  % path.name, file=sys.stderr)
            continue
        slug = match.group(4)
        fields, body = split_front_matter(
            path.read_text(encoding="utf-8"), path.name)
        if "date" in fields and str(fields["date"]).strip():
            moment = parse_post_date(fields["date"], path.name)
        else:
            moment = parse_post_date(
                "%s-%s-%s" % match.groups()[:3], path.name)
        # Scheduled posts: a future-dated post stays unpublished on
        # the Markdown side too, matching Jekyll's HTML behavior.
        # The scheduled rebuild publishes it once its moment arrives.
        if moment > datetime.now(timezone.utc):
            print("scheduled: holding %s until %s"
                  % (path.name, moment.isoformat()), file=sys.stderr)
            continue
        post_type = str(fields.get("type", "")).strip().lower()
        if post_type not in ("short", "long"):
            post_type = "short" if fields.get("topic") else "long"
        title = str(fields.get("title", "")).strip()
        if not title:
            title = str(fields.get("topic", "")).strip() or slug
        # Output path follows the post date (as Jekyll's dated
        # permalink does); slug comes from the filename.
        output = "%04d/%02d/%02d/%s.md" % (
            moment.year, moment.month, moment.day, slug)
        if output in seen_outputs:
            raise ValueError("duplicate post output %s from %s and %s"
                             % (output, seen_outputs[output], path.name))
        seen_outputs[output] = path.name
        posts.append({
            "slug": slug,
            "title": title,
            "topic": str(fields.get("topic", "")).strip() or None,
            "subtitle": str(fields.get("subtitle", "")).strip() or None,
            "type": post_type,
            "tags": fields.get("tags", []),
            "pinned": bool(fields.get("pinned")),
            "pinned_until": fields.get("pinned_until"),
            "moment": moment,
            "pubDate": format_rfc2822(moment),
            "date_label": date_label(moment),
            "output": output,
            "body": rewrite_internal_links(body.strip()) + "\n",
        })
    posts.sort(key=lambda p: (p["moment"], p["slug"]))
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
    """Visible title/date header at the top of a single post page.

    Added at post-page render time only: the home page supplies its
    own H2 heading and date for each post, and the feed carries the
    bare post text, so neither repeats it.
    """
    if post["type"] == "long":
        header = "# %s\n\n" % post["title"]
        if post.get("subtitle"):
            header += "*%s*\n\n" % post["subtitle"]
        return header + "%s\n\n" % post["date_label"]
    return "# %s\n\n" % post["date_label"]


def render_post_page(post, prev_path, next_path, footer, site_url, enabled=()):
    fields = []
    if post["type"] == "long":
        fields.append(("title", post["title"]))
        if post.get("subtitle"):
            fields.append(("subtitle", post["subtitle"]))
    fields.append(("author", AUTHOR))
    fields.append(("pubDate", post["pubDate"]))
    fields.append(("image", site_url + SITE_IMAGE_PATH))
    if prev_path:
        fields.append(("urlPrev", prev_path))
    if next_path:
        fields.append(("urlNext", next_path))
    body = post_page_header(post) + post_body_with_closing_note(post)
    linked = [t for t in (post["tags"] or []) if t in enabled]
    if linked:
        body += "\n\nTopics: " + " · ".join(
            "[%s](/topics/%s.md)" % (t, slugify(t)) for t in linked)
    return render_front_matter(fields) + "\n" + with_footer(body, footer)


def render_home(posts, footer):
    """index.md: landing page mirroring the HTML homepage overview,
    doors linked to Markdown twins. blog.md carries the stream."""
    parts = []
    parts.append("# [%s](index.md)" % SITE_TITLE)
    parts.append("")
    parts.append("[Home](index.md) | [Blog](blog.md) | [Now](now.md) | "
                 "[About Seán](about.md) | "
                 "[Contact Information](contact.md) | "
                 "[Archives](archives.md)")
    parts.append("")
    parts.append("![Seán Reiser, bald with a gray-white beard, wearing "
                 "brown-tinted glasses and a blue and white striped shirt, "
                 "in front of a brick wall.](/sean-reiser.jpg)")
    parts.append("")
    parts.append("Hi, my name is Seán Reiser, and I am a blind "
                 "technologist who is passionate about AI, Internet "
                 "security, and learning to do by ear what I used to do "
                 "by eye.")
    parts.append("")
    parts.append("I have worked in IT for over thirty-five years, from DOS "
                 "applications to banking systems to more than 150 Drupal "
                 "sites for clients from PBS to Pfizer. A couple of years "
                 "ago a retinal detachment took my sight, and I am figuring "
                 "out in public what a technologist does next. This site is "
                 "where that figuring happens. I write about practical AI "
                 "for people who are not technical, in a series called "
                 "[AI for Dreamers](/topics/ai-tips.md). I write about "
                 "[smart glasses](/topics/smart-glasses.md), and what they "
                 "give back to somebody who cannot see. And I write about "
                 "[security](/topics/security.md), encryption, and the ways "
                 "the internet keeps leaving its doors open.")
    parts.append("")
    parts.append("The daily writing lives on [the blog](blog.md), newest "
                 "first, notes and articles together. If you want to reach "
                 "me, my [contact information](contact.md) is here, and I "
                 "do read what comes in. To learn more about me, visit my "
                 "[About page](about.md). To see what I am focused on "
                 "right now, visit my [Now page](now.md). No comment "
                 "section, by design. "
                 "The conversation happens out in the world, and this is "
                 "the part I control.")
    parts.append("")
    parts.append("---")
    parts.append("")
    parts.append(footer)
    return "\n".join(parts) + "\n"


def render_blog(posts, footer, notes=None):
    """blog.md: the stream, full text of the 10 newest posts."""
    ordered = sorted(posts, key=lambda p: (p["moment"], p["slug"]),
                     reverse=True)[:HOME_POST_LIMIT]
    parts = []
    parts.append("# Blog")
    parts.append("")
    parts.append("[Home](index.md) | [Blog](blog.md) | [Now](now.md) | "
                 "[About Seán](about.md) | "
                 "[Contact Information](contact.md) | "
                 "[Archives](archives.md)")
    parts.append("")
    parts.append("## Latest posts")
    notes = notes or {}
    current_day = None
    for post in ordered:
        day_key = post["moment"].strftime("%Y-%m-%d")
        if day_key != current_day:
            current_day = day_key
            m = post["moment"]
            parts.append("")
            parts.append("## [%s](/%04d/%02d/%02d/index.md)" % (
                m.strftime("%A, %B %-d, %Y"), m.year, m.month, m.day))
            entry = notes.get(day_key, {})
            if entry.get("subhead"):
                parts.append("")
                parts.append("*%s*" % entry["subhead"])
            if entry.get("note"):
                parts.append("")
                parts.append(entry["note"])
        parts.append("")
        if post["type"] == "long":
            parts.append("### %s" % post["title"])
            if post.get("subtitle"):
                parts.append("")
                parts.append("*%s*" % post["subtitle"])
        parts.append("")
        parts.append(post_body_with_closing_note(
            post, heading_level=3).rstrip())
        parts.append("")
        parts.append("---")
    parts.append("")
    parts.append(footer)
    return "\n".join(parts) + "\n"


def now_page_markdown(body):
    """now.md twin: the Jekyll source carries the floated photo and
    the Font Awesome icon list as HTML. The Markdown version keeps
    the same text and links with no icons: photo as a Markdown
    image, bullets as a plain list, podcast sub-list nested."""
    def img(match):
        return "![%s](%s)" % (match.group(2), match.group(1))
    body = re.sub(r'<img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"[^>]*>',
                  img, body)
    body = re.sub(r'<span class="fa-li">.*?</span>', "", body,
                  flags=re.DOTALL)
    body = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r"[\2](\1)", body)
    lines = []
    in_sub = False
    for raw in body.splitlines():
        line = raw.strip()
        if 'class="now-podcasts"' in line:
            in_sub = True
            continue
        if line in ('<ul class="fa-ul now-list">', "</ul>"):
            if line == "</ul>" and in_sub:
                in_sub = False
            continue
        if line.startswith("<li>"):
            text = re.sub(r"</?li>", "", line).strip()
            if text:
                lines.append(("  - " if in_sub else "- ") + text)
            continue
        if line == "</li>":
            continue
        lines.append(raw.rstrip())
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def render_static(title, body, footer, site_url):
    fields = [("title", title), ("author", AUTHOR),
              ("image", site_url + SITE_IMAGE_PATH)]
    return render_front_matter(fields) + "\n" + with_footer(body, footer)


def render_archives(posts, footer, site_url):
    """archives.md index plus one archives/YYYY-MM.md page per month."""
    months = {}
    for post in posts:
        key = (post["moment"].year, post["moment"].month)
        months.setdefault(key, []).append(post)
    month_keys = sorted(months, reverse=True)

    index_parts = ["---", "title: Archives", "author: %s" % AUTHOR,
                   "image: %s%s" % (site_url, SITE_IMAGE_PATH), "---", "",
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
                             key=lambda p: (p["moment"], p["slug"]),
                             reverse=True)
        label = datetime(year, month, 1).strftime("%B %Y")
        parts = ["---", "title: %s" % label, "author: %s" % AUTHOR,
                 "image: %s%s" % (site_url, SITE_IMAGE_PATH), "---", "",
                 "# %s" % label, ""]
        days = {}
        for post in month_posts:
            days.setdefault(post["moment"].day, []).append(post)
        for day in sorted(days, reverse=True):
            label_day = datetime(year, month, day).strftime("%A, %B %-d, %Y")
            parts.append("- [%s](/%04d/%02d/%02d/index.md) — %d %s" % (
                label_day, year, month, day, len(days[day]),
                "post" if len(days[day]) == 1 else "posts"))
        parts.append("")
        parts.append("---")
        parts.append("")
        parts.append(footer)
        month_pages["archives/%04d-%02d.md" % (year, month)] = \
            "\n".join(parts) + "\n"
    return index_text, month_pages


def render_days(posts, footer, site_url, notes):
    """One YYYY/MM/DD/index.md per day with posts, oldest first,
    prev/next skipping empty days, optional subhead and day note."""
    days = {}
    for post in posts:
        key = (post["moment"].year, post["moment"].month, post["moment"].day)
        days.setdefault(key, []).append(post)
    keys = sorted(days)
    pages = {}
    for i, (year, month, day) in enumerate(keys):
        label = datetime(year, month, day).strftime("%A, %B %-d, %Y")
        parts = ["---", "title: %s" % label, "author: %s" % AUTHOR,
                 "image: %s%s" % (site_url, SITE_IMAGE_PATH), "---", ""]
        nav = []
        if i > 0:
            py, pm, pd = keys[i - 1]
            nav.append("[Previous day, %s](/%04d/%02d/%02d/index.md)" % (
                datetime(py, pm, pd).strftime("%A, %B %-d, %Y"), py, pm, pd))
        if i < len(keys) - 1:
            ny, nm, nd = keys[i + 1]
            nav.append("[Next day, %s](/%04d/%02d/%02d/index.md)" % (
                datetime(ny, nm, nd).strftime("%A, %B %-d, %Y"), ny, nm, nd))
        parts.append("# %s" % label)
        entry = notes.get("%04d-%02d-%02d" % (year, month, day), {})
        if entry.get("subhead"):
            parts.append("")
            parts.append("*%s*" % entry["subhead"])
        if entry.get("note"):
            parts.append("")
            parts.append(entry["note"])
        day_posts = sorted(days[(year, month, day)],
                           key=lambda p: (p["moment"], p["slug"]))
        # Pinned post rides the most recent day page only (Dec 30, 2026),
        # labeled in words, and leaves that day's list so it never doubles.
        if i == len(keys) - 1:
            today = datetime.now().date()
            pinned = [q for q in posts if q.get("pinned") and
                      (not q.get("pinned_until") or
                       str(q["pinned_until"])[:10] >= today.isoformat())]
            for post in pinned:
                parts.append("")
                parts.append("Pinned post: %s, %s." % (post["title"], post["date_label"]))
                parts.append("")
                if post["type"] == "long":
                    body = post_body_with_closing_note(post, heading_level=3).rstrip()
                    parts.append(body.split("\n\n")[0])
                    parts.append("")
                    parts.append("[Continue reading](/%s)" % post["output"])
                else:
                    parts.append(post_body_with_closing_note(
                        post, heading_level=3).rstrip())
                parts.append("")
                parts.append("---")
            day_posts = [q for q in day_posts if q not in pinned]
        for post in day_posts:
            parts.append("")
            if post["type"] == "long":
                parts.append("## %s" % post["title"])
                parts.append("")
                body = post_body_with_closing_note(post, heading_level=3).rstrip()
                first = body.split("\n\n")[0]
                parts.append(first)
                parts.append("")
                parts.append("[Continue reading](/%s)" % post["output"])
            else:
                parts.append("## %s" % post["date_label"])
                parts.append("")
                parts.append(post_body_with_closing_note(
                    post, heading_level=3).rstrip())
            parts.append("")
            parts.append("---")
        nav_all = nav[:1] + ["[Latest posts](/blog.md)"] + nav[1:]
        parts.append("")
        parts.append(" | ".join(nav_all))
        parts.append("")
        parts.append(footer)
        pages["%04d/%02d/%02d/index.md" % (year, month, day)] = \
            "\n".join(parts) + "\n"
    return pages


def load_day_notes(source_dir):
    """Parse _data/day_notes.yml (simple date -> subhead/note map)."""
    path = source_dir / "_data" / "day_notes.yml"
    notes = {}
    if not path.is_file():
        return notes
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            current = line.split(":")[0].strip().strip('"').strip("'")
            notes[current] = {}
        elif current and ":" in line:
            key, _, value = line.strip().partition(":")
            notes[current][key.strip()] = value.strip().strip('"').strip("'")
    return notes


def slugify(tag):
    """Tag -> URL slug, matching Jekyll's slugify for plain tags:
    lowercase, runs of non-alphanumerics become one hyphen."""
    slug = re.sub(r"[^a-z0-9]+", "-", tag.lower()).strip("-")
    return slug


def topic_label(tag):
    """Heading form of a tag: first letter capitalised, rest as
    written ("smart glasses" -> "Smart glasses")."""
    return tag[:1].upper() + tag[1:]


def config_topic_pages(source_dir):
    """The topic_pages list from _config.yml (enabled topic tags).

    Accepts a block list ("topic_pages:" then "- tag" lines) or an
    inline list ("topic_pages: [a, b]"). Returns [] when absent.
    """
    config = source_dir / "_config.yml"
    if not config.is_file():
        return []
    lines = config.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines):
        match = re.match(r"^topic_pages:\s*(.*)$", line)
        if not match:
            continue
        raw = match.group(1).strip()
        if raw.startswith("["):
            value = _parse_value(raw)
            return [str(tag).strip() for tag in value if str(tag).strip()]
        tags = []
        for following in lines[i + 1:]:
            item = re.match(r"^\s+-\s+(.*)$", following)
            if item:
                tags.append(_unquote(
                    re.split(r"\s+#", item.group(1), maxsplit=1)[0].strip()))
            elif following.strip() and not following.lstrip().startswith("#"):
                break
        return [tag for tag in tags if tag]
    return []



def load_series_outline(source_dir, posts):
    """series.opml: authored series/topic branches, titles, intros,
    sort behavior, and article reading order. Distinct from the
    generated BonBon calendar at .well-known/toc.opml. Future-dated
    entries are skipped until published; an unknown slug fails."""
    path = source_dir / "series.opml"
    if not path.is_file():
        return {}
    by_slug = {post["slug"]: post for post in posts}
    known = set()
    for file in (source_dir / "_posts").glob("*.md"):
        match = _POST_FILENAME_RE.match(file.name)
        if match:
            known.add(match.group(4))
    branches = {}
    root = ET.parse(path).getroot()
    body = root.find("body")
    if body is None:
        return branches
    for node in body.findall("outline"):
        tag = (node.get("tag") or "").strip()
        if not tag:
            continue
        intro = None
        branch_posts = []
        for child in node.findall("outline"):
            if child.get("type") == "description":
                intro = (child.get("text") or "").strip() or None
                continue
            slug = (child.get("slug") or "").strip()
            if not slug:
                continue
            if slug not in known:
                raise ValueError(
                    "series.opml: no post file for slug %r in branch %r"
                    % (slug, tag))
            if slug in by_slug:
                branch_posts.append(by_slug[slug])
        branches[tag] = {
            "title": (node.get("text") or "").strip(),
            "intro": intro,
            "sort": (node.get("sort") or "").strip(),
            "url": (node.get("url") or "").strip(),
            "posts": branch_posts,
        }
    return branches


def apply_series_navigation(branches):
    """Derive previous/next from outline order. First branch wins
    for a post listed in several branches."""
    for branch in branches.values():
        posts = branch["posts"]
        for i, post in enumerate(posts):
            if post.get("series_name"):
                continue
            post["series_name"] = branch["title"]
            post["series_url"] = branch["url"]
            if i > 0:
                prev = posts[i - 1]
                post["series_prev_title"] = prev["title"]
                post["series_prev_url"] = "/" + prev["output"][:-3] + ".html"
            if i < len(posts) - 1:
                nxt = posts[i + 1]
                post["series_next_title"] = nxt["title"]
                post["series_next_url"] = "/" + nxt["output"][:-3] + ".html"


def load_topics_data(source_dir):
    path = source_dir / "_data" / "topics.json"
    if not path.is_file():
        return {"featured": [], "minimum": 3, "meta": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def enabled_topics(posts, data):
    counts = {}
    for post in posts:
        for tag in post["tags"] or []:
            counts[tag] = counts.get(tag, 0) + 1
    featured = [t for t in data.get("featured", []) if t]
    minimum = int(data.get("minimum", 3))
    enabled = list(featured)
    for tag, n in counts.items():
        if n >= minimum and tag not in enabled:
            enabled.append(tag)
    return enabled, counts


def render_topics(posts, data, footer, site_url, branches=None):
    """topics/<slug>.md per enabled tag plus topics.md index.
    Enabled: featured always, plus tags on >= minimum posts.
    Series branches from series.opml supply title, intro, and
    reading order; other topics list newest first."""
    enabled, counts = enabled_topics(posts, data)
    branches = branches or {}
    pages = {}
    for tag in enabled:
        branch = branches.get(tag)
        if branch:
            tagged = branch["posts"]
            info = {"title": branch["title"], "intro": branch["intro"]}
        else:
            tagged = sorted(
                (post for post in posts if tag in (post["tags"] or [])),
                key=lambda p: (p["moment"], p["slug"]), reverse=True)
            info = {}
        label = info.get("title") or topic_label(tag)
        parts = ["---", "title: %s" % label, "author: %s" % AUTHOR,
                 "image: %s%s" % (site_url, SITE_IMAGE_PATH), "---", "",
                 "# %s" % label, ""]
        if info.get("intro"):
            parts += [info["intro"], ""]
        for post in tagged:
            display = post["topic"] if post["type"] == "short" \
                and post["topic"] else post["title"]
            parts.append("- [%s](/%s) — %s" % (
                display, post["output"], post["date_label"]))
        parts.append("")
        parts.append("---")
        parts.append("")
        parts.append(footer)
        pages["topics/%s.md" % slugify(tag)] = "\n".join(parts) + "\n"
    ordered = sorted(enabled, key=lambda t: (-counts.get(t, 0), t.lower()))
    parts = ["---", "title: Topics", "author: %s" % AUTHOR,
             "image: %s%s" % (site_url, SITE_IMAGE_PATH), "---", "",
             "# Topics", ""]
    for tag in ordered:
        branch = branches.get(tag)
        info = {"title": branch["title"]} if branch else {}
        label = info.get("title") or topic_label(tag)
        n = counts.get(tag, 0)
        parts.append("- [%s](/topics/%s.md) · %d %s" % (
            label, slugify(tag), n, "post" if n == 1 else "posts"))
    parts += ["", "---", "", footer]
    pages["topics.md"] = "\n".join(parts) + "\n"
    return pages


def render_toc(posts, site_url):
    """.well-known/toc.opml: calendar tree year > month > day. Each
    day is a date label plus an absolute link to that day's newest
    post .md."""
    by_day = {}
    for post in posts:
        by_day.setdefault(post["moment"].date(), []).append(post)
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
                newest = max(by_day[day],
                             key=lambda p: (p["moment"], p["slug"]))
                label = date_label(datetime(day.year, day.month, day.day))
                lines.append('        <outline text="%s" url="%s/%s" />' % (
                    xml_escape(label, {'"': "&quot;"}),
                    site_url, newest["output"]))
            lines.append('      </outline>')
        lines.append('    </outline>')
    lines.append('  </body>')
    lines.append('</opml>')
    return "\n".join(lines) + "\n"


def _html_paragraphs(body_markdown):
    """Render body paragraphs as HTML <p> elements, for the feed.

    Only Markdown links are converted; everything else is carried
    over as plain text. Used for the long-post feed descriptions.
    """
    html_parts = []
    for paragraph in body_markdown.strip().split("\n\n"):
        paragraph = paragraph.replace("\n", " ")
        paragraph = _LINK_RE.sub(
            lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)),
            paragraph)
        html_parts.append("<p>%s</p>" % paragraph)
    return "".join(html_parts)


def render_feed(posts, site_url):
    """index-md.xml: the Markdown RSS feed. Same posts as feed.xml,
    but linking to the .md pages. lastBuildDate is the newest post's
    pubDate so re-running the build produces identical output."""
    ordered = sorted(posts, key=lambda p: (p["moment"], p["slug"]),
                     reverse=True)
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
             '  <channel>',
             '    <title>%s</title>' % xml_escape(SITE_TITLE),
             '    <link>%s/index.md</link>' % site_url,
             '    <description>%s</description>' % xml_escape(TAGLINE),
             '    <language>en-us</language>']
    if ordered:
        lines.append('    <lastBuildDate>%s</lastBuildDate>'
                     % format_rfc2822(ordered[0]["moment"]))
    lines.append('    <atom:link href="%s/index-md.xml" rel="self" '
                 'type="application/rss+xml" />' % site_url)
    for post in ordered:
        url = "%s/%s" % (site_url, post["output"])
        lines.append('    <item>')
        lines.append('      <title>%s</title>' % xml_escape(post["title"]))
        lines.append('      <link>%s</link>' % url)
        lines.append('      <guid isPermaLink="true">%s</guid>' % url)
        lines.append('      <pubDate>%s</pubDate>' % post["pubDate"])
        if post["type"] == "long":
            description_html = ""
            if post.get("subtitle"):
                description_html += "<p><em>%s</em></p>" % xml_escape(
                    post["subtitle"])
            description_html += _html_paragraphs(post["body"])
            if AI_TIPS_TAG in (post["tags"] or []):
                description_html += AI_TIPS_CLOSING_NOTE_HTML
            description = "<![CDATA[%s]]>" % description_html
        else:
            description = xml_escape(
                post_body_with_closing_note(post).strip())
        lines.append('      <description>%s</description>' % description)
        lines.append('    </item>')
    lines.append('  </channel>')
    lines.append('</rss>')
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------- build

def config_site_url(source_dir):
    """The url: value from _config.yml, parsed simply, or None."""
    config = source_dir / "_config.yml"
    if not config.is_file():
        return None
    for line in config.read_text(encoding="utf-8").split("\n"):
        match = re.match(r"^url:\s*(.+?)\s*$", line)
        if match:
            value = _unquote(re.split(r"\s+#", match.group(1),
                                      maxsplit=1)[0].strip())
            return value.rstrip("/") or None
    return None


def write(site_dir, rel_path, content):
    path = site_dir / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return rel_path


def build(source_dir, site_dir, site_url):
    site_url = site_url.rstrip("/")
    footer = load_footer(source_dir, site_url)
    posts = load_posts(source_dir)
    topics_data = load_topics_data(source_dir)
    branches = load_series_outline(source_dir, posts)
    apply_series_navigation(branches)
    enabled, _counts = enabled_topics(posts, topics_data)
    near = neighbours(posts)
    written = []

    for post in posts:
        prev_path, next_path = near[post["output"]]
        written.append(write(
            site_dir, post["output"],
            render_post_page(post, prev_path, next_path, footer, site_url, enabled)))

    written.append(write(site_dir, "index.md", render_home(posts, footer)))
    written.append(write(site_dir, "blog.md", render_blog(posts, footer, load_day_notes(source_dir))))

    for filename, title, output_name in STATIC_PAGES:
        source = source_dir / filename
        if not source.is_file():
            print("warning: static page source %s not found; skipping %s"
                  % (source, output_name), file=sys.stderr)
            continue
        _fields, body = split_front_matter(
            source.read_text(encoding="utf-8"), filename)
        if filename == "now.md":
            body = now_page_markdown(body.strip())
        body = rewrite_internal_links(body.strip()) + "\n"
        written.append(write(site_dir, output_name,
                             render_static(title, body, footer, site_url)))

    index_text, month_pages = render_archives(posts, footer, site_url)
    day_pages = render_days(posts, footer, site_url, load_day_notes(source_dir))
    for rel_path, text in sorted(day_pages.items()):
        written.append(write(site_dir, rel_path, text))
    written.append(write(site_dir, "archives.md", index_text))
    for rel_path, text in sorted(month_pages.items()):
        written.append(write(site_dir, rel_path, text))

    topic_pages = render_topics(posts, topics_data,
                                footer, site_url, branches)
    for rel_path, text in sorted(topic_pages.items()):
        written.append(write(site_dir, rel_path, text))

    written.append(write(site_dir, ".well-known/toc.opml",
                         render_toc(posts, site_url)))
    written.append(write(site_dir, "index-md.xml",
                         render_feed(posts, site_url)))
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build the Markdown (BonBon) version of the blog "
                    "from the Jekyll source.")
    parser.add_argument("--source-dir",
                        help="Jekyll source directory "
                             "(default: parent of _tools).")
    parser.add_argument("--site-dir",
                        help="Output directory, the built _site "
                             "(default: <source-dir>/_site).")
    parser.add_argument("--site-url",
                        help="Absolute site URL, no trailing slash "
                             "(default: url: from _config.yml, else %s)."
                             % DEFAULT_SITE_URL)
    args = parser.parse_args(argv)

    if args.source_dir:
        source_dir = Path(args.source_dir).expanduser().resolve()
    else:
        source_dir = Path(__file__).resolve().parent.parent
    if args.site_dir:
        site_dir = Path(args.site_dir).expanduser().resolve()
    else:
        site_dir = source_dir / "_site"
    site_url = (args.site_url or config_site_url(source_dir)
                or DEFAULT_SITE_URL)

    written = build(source_dir, site_dir, site_url)
    for rel_path in written:
        print("wrote %s" % rel_path)
    print("done: %d files" % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())

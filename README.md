# sean-reiser-markdown-blog-builder

Builds the Markdown (BonBon) version of the iSEÁNREISER blog at
seanreiser.com. This repository holds the builder and the post sources.
It generates Markdown files only; it never generates or touches any HTML.

## What it builds

From the post sources in `posts/` (listed in `posts.json`), the static
page texts, and `footer.md`, it generates:

- One Markdown page per post, with BonBon front matter (author, pubDate,
  urlPrev/urlNext, title for long posts), placed alongside its HTML twin
  in the blog repository.
- `index.md`, the Markdown home page: the wordmark header, the menu
  links, "Recent posts", and the full text of every post, newest first.
- `about.md`, `contact.md`, `ai-disclosure.md`, the Markdown static pages.
- `archives.md` and `archives/YYYY-MM.md`, the Markdown archive pages.
- `.well-known/toc.opml`, the table of contents: a calendar tree of years
  holding months holding days.
- `index-md.xml`, the Markdown RSS feed: the same posts as `feed.xml`,
  linking to the `.md` pages.

The same footer (`footer.md`) is stamped on every Markdown page. Edit
`footer.md` to change the footer everywhere; no script change is needed.

## How to run it

From this repository's root, with the blog repository checked out
somewhere (for example next to this one):

    python3 build_markdown.py --site-dir ../seanreiser.github.io

The generated files land in the blog repository, alongside their HTML
twins. Running the build twice produces the same output. Nothing is
published by this script; pushing the blog repository is a separate step.

## Adding a post

1. Add the post source to `posts/` (a Markdown file with the drafting
   header block: title line, byline, date, type, status).
2. Add an entry to `posts.json` with its source file, output path,
   pubDate in RSS date format, type (`long` or `short`), and title.
3. Re-run the build. The home page, archives, table of contents, and
   feed are all regenerated from the same list.

## Status

Sample / mockup, December 2026. The Markdown version is phase two of
the blog: the HTML site goes live first, and the Markdown pages go live
with it. Check the built pages in Dave Winer's BonBon web demo at
https://demo.bonbonweb.org/ by pasting in a pushed `.md` URL, or with
`demo.bonbonweb.org/?url=` followed by the encoded `.md` URL.

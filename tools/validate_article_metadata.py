#!/usr/bin/env python3
"""Deterministic pre-publication metadata validation for the _articles collection.

Part B of the SEO publication workflow (definition: work/seo-publication-workflow-definition-2026-12-22.md,
agreed by Philip on 22 December 2026). Six checks over article metadata only:

  1. Required fields present and well-formed: a non-empty string title, a valid
     ISO date (YYYY-MM-DD), a non-empty string summary, draft: false and
     layout: article.
  2. Summary length sane: between 5 and 60 words (the live corpus runs
     16-28; the bounds are deliberately generous so a pasted paragraph or an
     empty placeholder fails without false positives on real prose).
  3. Slug sanity: the file stem matches ^[a-z0-9]+(-[a-z0-9]+)*$ so the
     pretty permalink /posts/<slug>/ is clean and stable.
  4. No duplicate slugs: no two files in _articles/ resolve to the same slug.
  5. Social card consistent (repo AGENTS.md): when social_image is set,
     social_image_alt must also be set, the referenced asset must exist in
     the repository, and the PNG must be 1200x627 (read from the PNG header -
     no image library). An article with no card is valid: the text-only
     preview is intentional per AGENTS.md.
  6. Canonical well-formed and unique: each article's canonical URL is
     derivable from the site configuration as <site url><collection
     permalink with :slug substituted>, and no two articles share one.

Same input, same verdict: no network access, no editorial judgement. The
check guards metadata shape only - never prose quality, voice, title or
summary wording. Live resolution of the canonical URL is deliberately not
checked here (network-dependent, time-varying); it stays in the
post-deploy verification step of the publication flow.

Usage:
    python3 tools/validate_article_metadata.py [ROOT]

ROOT defaults to the repository root (the parent of tools/). Exit code 0
when every article passes, 1 otherwise; each problem prints the file and a
specific, actionable message. Intended to run before commit and as a CI
step ahead of the Jekyll build, so broken metadata blocks deployment.
"""

import re
import struct
import sys
from datetime import date
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SUMMARY_MIN_WORDS = 5
SUMMARY_MAX_WORDS = 60
CARD_WIDTH, CARD_HEIGHT = 1200, 627
ARTICLE_EXTENSIONS = (".md", ".markdown")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class ValidationError(Exception):
    """A structural problem that stops validation (bad front matter, config)."""


def unquote(value):
    """Strip one layer of matching quotes from a YAML scalar."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_scalar(value):
    """Parse a YAML scalar: quoted strings, true/false, or the bare string."""
    value = unquote(value)
    if len(value) >= 2 and value[0] in ("'", '"'):
        # Quoted content stays a string even when it looks like a bool.
        return value
    if value == "true":
        return True
    if value == "false":
        return False
    return value


def parse_front_matter(text):
    """Parse the front-matter subset this repo uses (stdlib only).

    Supports scalar `key: value` pairs (optionally quoted), block lists of
    scalars (`key:` followed by indented `- item` lines), comments and blank
    lines. Anything else raises ValidationError with a clear message: the
    check must fail loudly rather than guess.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValidationError("file does not start with a front-matter fence (---)")
    try:
        end = next(i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration:
        raise ValidationError("the front-matter fence is never closed")

    data = {}
    list_key = None
    for lineno, raw in enumerate(lines[1:end], start=2):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if list_key is None:
                raise ValidationError(f"line {lineno}: list item outside any key: {raw!r}")
            if data.get(list_key) == "":
                data[list_key] = []
            if not isinstance(data.get(list_key), list):
                raise ValidationError(
                    f"line {lineno}: list item for non-list key '{list_key}': {raw!r}")
            data[list_key].append(unquote(stripped[2:].strip()))
            continue
        if line[:1] in (" ", "\t"):
            raise ValidationError(f"line {lineno}: unsupported nested structure: {raw!r}")
        if ":" not in line:
            raise ValidationError(f"line {lineno}: cannot parse line: {raw!r}")
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        list_key = None
        if value == "":
            data[key] = ""
            list_key = key
        else:
            data[key] = parse_scalar(value)
    return data


def parse_site_config(root):
    """Extract the site url and the articles permalink from _config.yml.

    Targeted parse of the repo's simple, stable config shape; anything
    missing is a hard error rather than a silent default.
    """
    config_path = root / "_config.yml"
    if not config_path.is_file():
        raise ValidationError(f"{config_path}: _config.yml not found")
    url = None
    permalink = None
    in_collections = False
    in_articles = False
    for raw in config_path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            in_collections = stripped.startswith("collections:")
            in_articles = False
            if stripped.startswith("url:"):
                url = unquote(stripped.partition(":")[2].strip())
        elif in_collections and indent == 2:
            in_articles = stripped.startswith("articles:")
        elif in_collections and in_articles and indent == 4 and stripped.startswith("permalink:"):
            permalink = unquote(stripped.partition(":")[2].strip())
    if not url:
        raise ValidationError(f"{config_path}: site 'url' not found")
    if not permalink:
        raise ValidationError(f"{config_path}: articles collection 'permalink' not found")
    if ":slug" not in permalink:
        raise ValidationError(
            f"{config_path}: articles permalink '{permalink}' does not contain :slug")
    return url.rstrip("/"), permalink


def png_dimensions(path):
    """Read width and height from a PNG's IHDR header; None if not a PNG."""
    try:
        with open(path, "rb") as handle:
            header = handle.read(24)
    except OSError:
        return None
    if len(header) < 24 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_article(path, root, site_url, permalink):
    """Run checks 1, 2, 3, 5 and the per-article half of 6; return messages."""
    errors = []
    rel = path.name
    try:
        data = parse_front_matter(path.read_text(encoding="utf-8"))
    except ValidationError as exc:
        return [str(exc)], None
    except UnicodeDecodeError:
        return [f"{rel}: file is not valid UTF-8"], None

    # Check 1: required fields present and well-formed.
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append(f"field 'title' must be a non-empty string, got {title!r}")
    summary = data.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append(f"field 'summary' must be a non-empty string, got {summary!r}")
    else:
        # Check 2: summary length sane.
        words = len(summary.split())
        if not SUMMARY_MIN_WORDS <= words <= SUMMARY_MAX_WORDS:
            errors.append(
                f"summary is {words} words, outside the sane range "
                f"{SUMMARY_MIN_WORDS}-{SUMMARY_MAX_WORDS}")
    raw_date = data.get("date")
    if not isinstance(raw_date, str) or not DATE_RE.match(raw_date):
        errors.append(f"field 'date' must be a valid ISO date (YYYY-MM-DD), got {raw_date!r}")
    else:
        try:
            date.fromisoformat(raw_date)
        except ValueError:
            errors.append(f"field 'date' is not a real calendar date: {raw_date!r}")
    if data.get("draft") is not False:
        errors.append(f"field 'draft' must be false, got {data.get('draft')!r}")
    if data.get("layout") != "article":
        errors.append(f"field 'layout' must be 'article', got {data.get('layout')!r}")

    # Check 3: slug sanity.
    slug = path.stem
    if not SLUG_RE.match(slug):
        errors.append(
            f"file stem '{slug}' is not a clean slug "
            "(expected lowercase words joined by single hyphens: "
            "^[a-z0-9]+(-[a-z0-9]+)*$)")

    # Check 5: social card consistent.
    image = data.get("social_image")
    if isinstance(image, str) and image.strip():
        image = image.strip()
        alt = data.get("social_image_alt")
        if not isinstance(alt, str) or not alt.strip():
            errors.append("social_image_alt is required when social_image is set (AGENTS.md)")
        asset = root / image.lstrip("/")
        if not asset.is_file():
            errors.append(f"social card asset not found in the repository: {image}")
        elif asset.suffix.lower() != ".png":
            errors.append(f"social card asset must be a PNG: {image}")
        else:
            dimensions = png_dimensions(asset)
            if dimensions is None:
                errors.append(f"social card asset is not a readable PNG: {image}")
            elif dimensions != (CARD_WIDTH, CARD_HEIGHT):
                errors.append(
                    f"social card asset is {dimensions[0]}x{dimensions[1]}, expected "
                    f"{CARD_WIDTH}x{CARD_HEIGHT}: {image}")

    # Check 6 (per-article half): canonical derivable from collection + slug.
    canonical = site_url + permalink.replace(":slug", slug)
    return errors, canonical


def main(argv):
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    articles_dir = root / "_articles"
    if not articles_dir.is_dir():
        print(f"FAIL: no _articles directory under {root}")
        return 1
    try:
        site_url, permalink = parse_site_config(root)
    except (ValidationError, UnicodeDecodeError) as exc:
        print(f"FAIL: {exc}")
        return 1

    paths = sorted(
        path for path in articles_dir.iterdir()
        if path.is_file() and path.suffix in ARTICLE_EXTENSIONS)
    if not paths:
        print(f"FAIL: no articles found in {articles_dir}")
        return 1

    results = {}
    canonical_owners = {}
    for path in paths:
        errors, canonical = check_article(path, root, site_url, permalink)
        results[path.name] = errors
        if canonical is not None:
            canonical_owners.setdefault(canonical, []).append(path.name)

    # Check 4: no duplicate slugs. Check 6 (uniqueness): no shared canonical.
    # (Within one directory a stem is unique per extension pair, so this
    # catches e.g. foo.md alongside foo.markdown resolving to one permalink.)
    for canonical, owners in sorted(canonical_owners.items()):
        if len(owners) > 1:
            for owner in owners:
                others = ", ".join(other for other in owners if other != owner)
                results[owner].append(
                    f"duplicate slug: shares the permalink {canonical} with {others}")

    problems = sum(len(errors) for errors in results.values())
    for name in sorted(results):
        for message in results[name]:
            print(f"FAIL {name}: {message}")
    if problems:
        affected = sum(1 for errors in results.values() if errors)
        print(f"FAIL: {problems} problem(s) in {affected} of {len(paths)} article(s)")
        return 1
    print(f"OK: {len(paths)} article(s) pass all six checks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
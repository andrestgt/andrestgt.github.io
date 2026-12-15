"""Regression tests for the Croatia hero images wiring.

Covers the four hero assets copied from ~/Downloads into the site and the
four markdown pages that reference them. Pure stdlib + pytest, no network.

Run from the repository root:

    python -m pytest tools/test_croatia_heroes.py -v
"""

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

# source basename (in ~/Downloads) -> (repo-relative photo path, expected sha256)
IMAGES = {
    "crhero.jpg": (
        "photos/background/croatiahero.jpg",
        "7147946ce86f310b068bc191d0529384c7f29374083fe2c0d36eeb0a2b9f5998",
    ),
    "creshero.jpg": (
        "photos/background/creshero.jpg",
        "f386c3953af2c17027dd44b8970a924a2a6dc2076017ecea335a2e113b5f2198",
    ),
    "cresrestohero.jpg": (
        "photos/background/cresrestohero.jpg",
        "9cc70baf45e3152f60187c10aa425f87517b4cebdcacfa81105d58dd3798f6f1",
    ),
    "paladahero.jpg": (
        "photos/croatia/cres/pizzeria-palada-1.jpg",
        "c8ea80c0dd1137d6befa20515eb9709295c5c68972896b0f012e217810e33050",
    ),
}

# page -> expected `hero:` value
HERO_PAGES = {
    "food/croatia/index.md": "/photos/background/croatiahero.jpg",
    "food/croatia/cres/index.md": "/photos/background/creshero.jpg",
    "food/croatia/cres/restaurants/index.md": "/photos/background/cresrestohero.jpg",
}

PALADA_PAGE = "food/croatia/cres/restaurants/pizzeria-palada/index.md"
PALADA_PHOTO = "/photos/croatia/cres/pizzeria-palada-1.jpg"

EXPECTED_FIGURE = [
    "<figure>",
    '  <img src="/photos/croatia/cres/pizzeria-palada-1.jpg" alt="Pizzeria Palada">',
    "  <figcaption>Pizzeria Palada, Cres</figcaption>",
    "</figure>",
]

# Files this change is allowed to touch. The test module itself is included
# because it is added by the same branch.
CHANGED_FILES = {
    "food/croatia/index.md",
    "food/croatia/cres/index.md",
    "food/croatia/cres/restaurants/index.md",
    PALADA_PAGE,
    "tools/test_croatia_heroes.py",
    *(path for path, _ in IMAGES.values()),
}

# Transient tooling output that must never fail the assertions below.
IGNORED_PREFIXES = ("__pycache__/", ".pytest_cache/")
IGNORED_SEGMENTS = ("/__pycache__/", "/.pytest_cache/")


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def read_bytes(relpath):
    return (REPO / relpath).read_bytes()


def read_text(relpath):
    return read_bytes(relpath).decode("utf-8")


def split_front_matter(text):
    """Return (front_matter_lines, body_lines) for a `---` fenced page."""
    lines = text.split("\n")
    assert lines[0] == "---", "page does not start with a front-matter fence"
    close = next(i for i in range(1, len(lines)) if lines[i] == "---")
    return lines[1:close], lines[close + 1 :]


def fm_keys(text):
    return [line.split(":", 1)[0] for line in split_front_matter(text)[0]]


def fm_value(text, key):
    for line in split_front_matter(text)[0]:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    return None


def is_transient(path):
    return path.startswith(IGNORED_PREFIXES) or any(
        seg in path for seg in IGNORED_SEGMENTS
    )


def git(*args, check=True):
    """Run git in the repo; skip the test if git is missing."""
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(REPO),
            capture_output=True,
            text=True,
            check=check,
        )
    except OSError as exc:  # pragma: no cover
        pytest.skip(f"git unavailable: {exc}")
    except subprocess.CalledProcessError:
        if check:
            pytest.skip(f"git command failed: git {' '.join(args)}")
    return proc


def base_ref():
    """Branch this work is compared against (origin/main when available)."""
    for candidate in ("origin/main", "main"):
        if git("rev-parse", "--verify", "--quiet", candidate, check=False).returncode == 0:
            return candidate
    pytest.skip("no main branch to compare against")


def changed_paths():
    """Repo-relative paths that differ from the base branch, per file.

    The union of two sources is required:

    * ``git diff --name-only <base>..HEAD`` — what the branch actually changed.
      ``git status`` alone is not enough, because it only reports *uncommitted*
      work and therefore reports nothing once the work has been committed.
    * ``git status --porcelain -uall`` — uncommitted and untracked work, so the
      guard is still meaningful while a change is being developed. ``-uall``
      is required because without it git collapses a brand new directory
      (e.g. ``photos/croatia/``) into one entry and the photos inside vanish.
    """
    paths = set()

    committed = git("diff", "--name-only", f"{base_ref()}..HEAD").stdout
    for line in committed.splitlines():
        if line.strip():
            paths.add(line.strip().strip('"').replace("\\", "/"))

    worktree = git("status", "--porcelain", "-uall").stdout
    for line in worktree.splitlines():
        if not line.strip():
            continue
        paths.add(line[3:].strip().strip('"').replace("\\", "/"))

    return {p for p in paths if not is_transient(p)}


# --------------------------------------------------------------------------
# images
# --------------------------------------------------------------------------
@pytest.mark.parametrize("source", sorted(IMAGES))
def test_image_copied_with_identical_bytes(source):
    relpath, expected_sha = IMAGES[source]
    path = REPO / relpath
    assert path.is_file(), f"missing image: {relpath}"
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual == expected_sha, f"{relpath} bytes differ from source {source}"


@pytest.mark.parametrize("source", sorted(IMAGES))
def test_image_is_a_jpeg(source):
    relpath, _ = IMAGES[source]
    assert read_bytes(relpath)[:3] == b"\xff\xd8\xff", f"{relpath} is not a JPEG"


def test_palada_photo_directory_created():
    assert (REPO / "photos/croatia/cres").is_dir()


# --------------------------------------------------------------------------
# hero front matter
# --------------------------------------------------------------------------
@pytest.mark.parametrize("page,hero", sorted(HERO_PAGES.items()))
def test_hero_front_matter_points_at_existing_image(page, hero):
    assert fm_value(read_text(page), "hero") == hero
    assert (REPO / hero.lstrip("/")).is_file(), f"hero asset missing: {hero}"


@pytest.mark.parametrize("page,hero", sorted(HERO_PAGES.items()))
def test_hero_sits_after_subtitle_and_before_closing_fence(page, hero):
    text = read_text(page)
    fm = split_front_matter(text)[0]
    hero_idx = fm.index(f"hero: {hero}")
    assert fm[hero_idx - 1].startswith("subtitle:"), "hero: must follow subtitle:"
    assert hero_idx == len(fm) - 1, "hero: must be the last front-matter key"


@pytest.mark.parametrize("page", sorted(HERO_PAGES))
def test_no_extra_yaml_keys_added(page):
    keys = fm_keys(read_text(page))
    assert keys.count("hero") == 1
    assert "hero_overlay" not in keys
    assert "image" not in keys
    assert "cover" not in keys


# --------------------------------------------------------------------------
# pizzeria palada <figure>
# --------------------------------------------------------------------------
def test_palada_figure_is_first_body_element():
    body = split_front_matter(read_text(PALADA_PAGE))[1]
    assert body[0] == "", "body must begin with a blank line after the fence"
    assert body[1:5] == EXPECTED_FIGURE
    assert body[5] == "", "a blank line must separate the figure from the prose"
    assert body[6].startswith("Wandering through the busy old town")


def test_palada_has_exactly_one_figure_block():
    text = read_text(PALADA_PAGE)
    assert text.count("<figure>") == 1
    assert text.count("</figure>") == 1
    assert text.count(PALADA_PHOTO) == 1


def test_palada_figure_image_exists():
    assert (REPO / PALADA_PHOTO.lstrip("/")).is_file()


def test_palada_review_page_has_no_hero_front_matter():
    # review pages are body.food.food-review and hide .site-hero
    assert fm_value(read_text(PALADA_PAGE), "hero") is None


def test_palada_maps_link_untouched():
    assert (
        "https://www.google.com/maps/place//data=!4m2!3m1!1s0x0:0x92b3fb18a09dbf3c"
        in read_text(PALADA_PAGE)
    )


def test_palada_ratings_table_untouched():
    text = read_text(PALADA_PAGE)
    for row in (
        "| Category        | Score  |",
        "|-----------------|--------|",
        "| Food            | 8.5/10 |",
        "| Service         | 8/10 |",
        "| Atmosphere      | 8.5/10 |",
        "| Overall         | 8.5/10 |",
    ):
        assert row in text, f"ratings row changed: {row}"


def test_palada_practical_section_untouched():
    text = read_text(PALADA_PAGE)
    assert "### Practical" in text
    assert "**Google Maps:**" in text
    assert "**Price level:**" in text
    assert "Palada ul., 51557, Cres, Croatia" in text


# --------------------------------------------------------------------------
# constraints
# --------------------------------------------------------------------------
TEXT_TARGETS = sorted(HERO_PAGES) + [PALADA_PAGE, "tools/test_croatia_heroes.py"]


@pytest.mark.parametrize("relpath", TEXT_TARGETS)
def test_lf_line_endings_only(relpath):
    assert b"\r\n" not in read_bytes(relpath), f"CRLF reintroduced in {relpath}"


def test_gitattributes_still_enforces_lf():
    attrs = read_text(".gitattributes")
    assert re.search(r"^\*\.md\s+text eol=lf$", attrs, re.M)


def test_layout_default_untouched():
    """_layouts/default.html must be byte-identical to the base branch."""
    diff = git("--no-pager", "diff", f"{base_ref()}..HEAD", "--", "_layouts/default.html").stdout
    assert diff == "", f"_layouts/default.html differs from base:\n{diff}"
    status = git("status", "--porcelain", "--", "_layouts/default.html").stdout
    assert status == "", f"_layouts/default.html has local changes:\n{status}"


def test_no_css_or_js_added():
    for path in changed_paths():
        assert not path.endswith((".css", ".js")), f"unexpected asset change: {path}"


def test_only_expected_paths_modified():
    unexpected = changed_paths() - CHANGED_FILES
    assert not unexpected, f"unexpected changes: {sorted(unexpected)}"


def test_exactly_four_images_and_four_markdown_files_changed():
    modified = changed_paths()
    images = sorted(p for p in modified if p.endswith((".jpg", ".jpeg", ".png")))
    markdown = sorted(p for p in modified if p.endswith(".md"))
    assert len(images) == 4, f"expected 4 images, got {images}"
    assert len(markdown) == 4, f"expected 4 markdown pages, got {markdown}"
    assert images == sorted(path for path, _ in IMAGES.values())
    assert markdown == sorted([*HERO_PAGES, PALADA_PAGE])

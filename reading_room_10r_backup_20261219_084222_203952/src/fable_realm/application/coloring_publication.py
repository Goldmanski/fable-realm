"""Validate cover and extra-page content for a coloring book."""
import re

EXTRA_TEMPLATES = {
    "belongs": ("This book belongs to", "This book belongs to\n\n________________________"),
    "dedication": ("Dedication", ""),
    "test_colors": ("Color testing", "Try your colors here."),
    "palette": ("Character colors", "Make a palette for your characters."),
    "characters": ("Meet the characters", ""),
    "draw_character": ("Draw your own character", "Create a character for this story."),
    "finish": ("Finish the drawing", "Continue the drawing in your own way."),
    "drawing": ("Drawing page", ""),
    "certificate": ("Certificate", "Awarded to\n\n________________________\n\nfor completing this coloring book."),
    "blank": ("Blank reverse", ""),
}
COVER_DEFAULTS = {
    "template": "classic", "title": "", "author": "", "back": "",
    "ground": "#17343b", "ink": "#f8e9c9", "accent": "#d2ae6c",
    "art": "", "art_mode": "original",
}


def validate_cover(value, available_scenes):
    if not isinstance(value, dict) or set(value) != set(COVER_DEFAULTS):
        raise ValueError("Invalid cover settings.")
    cover = dict(value)
    if cover["template"] not in ("classic", "storybook", "minimal", "outline"):
        raise ValueError("Invalid cover template.")
    if cover["art_mode"] not in ("original", "outline"):
        raise ValueError("Invalid cover art.")
    if not isinstance(cover["art"], str) or (cover["art"] and cover["art"] not in available_scenes):
        raise ValueError("This cover illustration is unavailable.")
    for key, limit in (("title", 120), ("author", 100), ("back", 2000)):
        if not isinstance(cover[key], str) or len(cover[key]) > limit:
            raise ValueError("Cover text is too long.")
    for key in ("ground", "ink", "accent"):
        if not isinstance(cover[key], str) or not re.fullmatch(r"#[a-fA-F0-9]{6}", cover[key]):
            raise ValueError("Invalid cover color.")
    return cover


# MANUAL TESTS
# Save and reopen front and back covers with each template.
# Add the owner, dedication, palette and certificate pages.

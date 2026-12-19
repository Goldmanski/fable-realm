"""Validate illustration settings shared by coloring books and pages."""

STYLES = {
    "classic": "Classic Coloring",
    "cartoon": "Cartoon",
    "storybook": "Storybook",
    "comic": "Comic",
    "manga": "Manga",
    "fantasy": "Fantasy",
    "realistic": "Realistic Outline",
    "mandala": "Mandala",
    "stained_glass": "Stained Glass",
    "geometric": "Geometric",
    "botanical": "Botanical",
    "zentangle": "Zentangle",
}
DEFAULTS = {
    "style": "classic",
    "line": 50,
    "detail": 50,
    "background": 50,
    "closed": True,
    "white": True,
    "no_shading": True,
    "preserve": True,
    "border": False,
    "remove_background": False,
}
DIFFICULTY_VALUES = {
    "Little Artists": (80, 15, 10),
    "Kids": (72, 25, 20),
    "Junior": (62, 38, 32),
    "Standard": (50, 50, 50),
    "Advanced": (40, 70, 70),
    "Expert": (30, 88, 85),
}


def normalized_art_settings(value, partial=False):
    if not isinstance(value, dict):
        raise ValueError("Invalid illustration settings.")
    if any(key not in DEFAULTS for key in value):
        raise ValueError("Unknown illustration setting.")
    normalized = {} if partial else dict(DEFAULTS)
    for key, item in value.items():
        if key == "style":
            if item not in STYLES:
                raise ValueError("Choose a valid illustration style.")
        elif key in ("line", "detail", "background"):
            if isinstance(item, bool) or not isinstance(item, int) or not 0 <= item <= 100:
                raise ValueError("Illustration sliders must be between 0 and 100.")
        elif not isinstance(item, bool):
            raise ValueError("Invalid illustration option.")
        normalized[key] = item
    return normalized


def effective_art_settings(book, page):
    difficulty = page.get("difficulty") or book.get("difficulty", "Standard")
    line, detail, background = DIFFICULTY_VALUES.get(difficulty, DIFFICULTY_VALUES["Standard"])
    defaults = dict(DEFAULTS, line=line, detail=detail, background=background)
    global_values = normalized_art_settings(book.get("art_settings", {}), partial=True)
    page_values = normalized_art_settings(page.get("art_settings", {}), partial=True)
    defaults.update(global_values)
    defaults.update(page_values)
    return defaults


# MANUAL TESTS
# Save project settings, override a single page and clear the override.
# Check every difficulty preset and reject invalid slider and style values.

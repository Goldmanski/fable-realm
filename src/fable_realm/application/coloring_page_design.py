"""Validate print layout settings for coloring books."""

FORMATS = {"a4": (210, 297), "a5": (148, 210), "letter": (215.9, 279.4), "square": (210, 210)}
LAYOUTS = (
    "full", "framed", "story", "read", "reference", "mini_reference", "two",
)
DEFAULTS = {
    "format": "a4", "orientation": "portrait", "margin": 12,
    "layout": "full", "border": False, "title": True, "page_number": True,
    "text_size": 12, "typeface": "georgia",
}


def validate_layout(value, partial=True):
    additional = {'margin_top', 'margin_bottom', 'margin_inner', 'margin_outer',
                  'crop_x', 'crop_y', 'crop_zoom', 'crop_fit', 'title_size'}
    if not isinstance(value, dict) or set(value) - set(DEFAULTS) - additional:
        raise ValueError("Invalid page design settings.")
    output = {} if partial else dict(DEFAULTS)
    for key, item in value.items():
        if key == "format":
            valid = item in FORMATS
        elif key == "layout":
            valid = item in LAYOUTS
        elif key == "orientation":
            valid = item in ("portrait", "landscape")
        elif key == "typeface":
            valid = item in ("georgia", "cambria", "arial", "times", "palatino", "verdana")
        elif key == "crop_fit":
            valid = item in ("contain", "cover")
        elif key in ("margin_top", "margin_bottom", "margin_inner", "margin_outer"):
            valid = isinstance(item, int) and not isinstance(item, bool) and 5 <= item <= 40
        elif key in ("crop_x", "crop_y"):
            valid = isinstance(item, int) and not isinstance(item, bool) and 0 <= item <= 100
        elif key == "crop_zoom":
            valid = isinstance(item, int) and not isinstance(item, bool) and 100 <= item <= 200
        elif key == "title_size":
            valid = isinstance(item, int) and not isinstance(item, bool) and 10 <= item <= 36
        elif key in ("margin", "text_size"):
            low, high = (5, 35) if key == "margin" else (8, 24)
            valid = isinstance(item, int) and not isinstance(item, bool) and low <= item <= high
        else:
            valid = isinstance(item, bool)
        if not valid:
            raise ValueError("Invalid page design setting: " + key)
        output[key] = item
    return output


# MANUAL TESTS
# Save project and page design values, then clear the page override.
# Check every layout in portrait and landscape with missing illustrations.

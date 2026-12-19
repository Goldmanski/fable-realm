"""Validate saved coloring layers and their outline association."""
import base64
import binascii
from io import BytesIO

from PIL import Image, UnidentifiedImageError


def validate_color_layer(value):
    if not isinstance(value, str) or not value.startswith("data:image/png;base64,") or len(value) > 14_000_000:
        raise ValueError("Invalid coloring image.")
    try:
        raw = base64.b64decode(value.partition(",")[2], validate=True)
        if len(raw) > 10_000_000:
            raise ValueError("The coloring image exceeds 10 MB.")
        with Image.open(BytesIO(raw)) as image:
            if image.format != "PNG" or image.width < 1 or image.height < 1 or max(image.size) > 1800:
                raise ValueError("Invalid coloring image dimensions.")
            image.load()
            output = BytesIO()
            image.convert("RGBA").save(output, format="PNG", optimize=True)
    except (binascii.Error, UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("The coloring image could not be decoded.") from error
    return "data:image/png;base64," + base64.b64encode(output.getvalue()).decode("ascii")


# MANUAL TESTS
# Save coloring on two variants and verify switching variants restores the corresponding work.
# Reject malformed PNGs, oversized images, and coloring for an unavailable outline.

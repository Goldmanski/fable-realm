"""Create outline candidates for Coloring Book pages."""
import base64
from io import BytesIO

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from ..ai.image_provider import ImageRequest


def image_bytes(image):
    if isinstance(image, (bytes, bytearray)):
        return bytes(image)
    if isinstance(image, Image.Image):
        stream = BytesIO()
        image.save(stream, format="PNG")
        return stream.getvalue()
    raise ValueError("This page has no source illustration.")


def local_outline(source, sensitivity=45):
    with Image.open(BytesIO(image_bytes(source))) as original:
        original = ImageOps.exif_transpose(original).convert("L")
        original.thumbnail((1800, 1800))
        original = ImageOps.autocontrast(original.filter(ImageFilter.GaussianBlur(1.0)))
        pixels = np.asarray(original, dtype=np.int16)
        gx = np.abs(np.diff(pixels, axis=1, prepend=pixels[:, :1]))
        gy = np.abs(np.diff(pixels, axis=0, prepend=pixels[:1, :]))
        threshold = max(8, min(80, 68 - int(sensitivity) // 2))
        edges = np.where(gx + gy >= threshold, 0, 255).astype(np.uint8)
        outline = Image.fromarray(edges, "L").filter(ImageFilter.MinFilter(3))
        stream = BytesIO()
        outline.save(stream, format="PNG", optimize=True)
        return stream.getvalue()


def normalized_png(data):
    with Image.open(BytesIO(data)) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        image.thumbnail((1800, 1800))
        stream = BytesIO()
        image.save(stream, format="PNG", optimize=True)
        result = stream.getvalue()
        if len(result) > 8 * 1024 * 1024:
            raise ValueError("Generated image is larger than 8 MB.")
        return result


def ai_outline(provider, scene, difficulty, method, source=None):
    if scene is None:
        raise ValueError("Choose a page linked to a story scene.")
    text = (scene.content or "")[:4500]
    dialogue = " ".join(line.text for line in (scene.dialogue or []) if line.text)[:1500]
    prompt = (
        "Create a printable coloring book page in black ink on a pure white background. "
        "Use clean continuous outlines and open white areas suitable for coloring. "
        "No text, lettering, grayscale shading, crosshatching or solid black backgrounds. "
        f"Complexity level: {difficulty}. Scene: {scene.title or 'Untitled scene'}. "
        f"Story context: {text} {dialogue}"
    )
    model = "gpt-image-2.5-flare"
    if method == "redraw":
        if source is None:
            raise ValueError("AI Redraw needs a source illustration.")
        with Image.open(BytesIO(image_bytes(source))) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((1800, 1800))
            buffer = BytesIO()
            image.save(buffer, format="PNG")
        buffer.seek(0)
        buffer.name = "scene.png"
        response = provider.client.images.edit(
            model=model, image=[buffer],
            prompt=prompt + " Preserve the reference image composition and characters.",
            quality="medium", size="1024x1536", output_format="png",
        )
        return normalized_png(base64.b64decode(response.data[0].b64_json, validate=True))
    response = provider.generate(ImageRequest(
        model=model, prompt=prompt, size="1024x1536", quality="medium", output_format="png"
    ))
    return normalized_png(response.image_data)


# MANUAL TESTS
# Convert a scene locally and inspect the resulting black lines on white paper.
# With an API test account, redraw a reference and generate a page from its story text.

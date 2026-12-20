"""Create outline candidates for Coloring Book pages."""
import base64
from io import BytesIO

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from ..ai.image_provider import ImageRequest
from ..ai.openai_image_provider import image_usage
from ..ai.provider import AIResponse
from .coloring_art_settings import STYLES, normalized_art_settings


def image_bytes(image):
    if isinstance(image, (bytes, bytearray)):
        return bytes(image)
    if isinstance(image, Image.Image):
        stream = BytesIO()
        image.save(stream, format="PNG")
        return stream.getvalue()
    raise ValueError("This page has no source illustration.")


def local_outline(source, sensitivity=45, settings=None):
    with Image.open(BytesIO(image_bytes(source))) as original:
        original = ImageOps.exif_transpose(original).convert("L")
        original.thumbnail((1800, 1800))
        values = normalized_art_settings(settings or {})
        blur = 0.6 + (100 - values["detail"]) * 0.018
        original = ImageOps.autocontrast(original.filter(ImageFilter.GaussianBlur(blur)))
        pixels = np.asarray(original, dtype=np.int16)
        gx = np.abs(np.diff(pixels, axis=1, prepend=pixels[:, :1]))
        gy = np.abs(np.diff(pixels, axis=0, prepend=pixels[:1, :]))
        threshold = max(8, min(90, 72 - values["detail"] * 0.55))
        edges = np.where(gx + gy >= threshold, 0, 255).astype(np.uint8)
        outline = Image.fromarray(edges, "L")
        if values["line"] >= 35:
            outline = outline.filter(ImageFilter.MinFilter(3))
        if values["line"] >= 70:
            outline = outline.filter(ImageFilter.MinFilter(3))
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


def ai_outline(provider, scene, difficulty, method, source=None, settings=None, *, usage_service, user_id, project_id):
    if usage_service is None:
        raise ValueError("AI usage service is unavailable.")
    if scene is None:
        raise ValueError("Choose a page linked to a story scene.")
    text = (scene.content or "")[:4500]
    dialogue = " ".join(line.text for line in (scene.dialogue or []) if line.text)[:1500]
    values = normalized_art_settings(settings or {})
    instructions = [
        "Create a printable coloring book page with clean outlines and areas suitable for coloring.",
        "Do not add text or lettering.",
        f"Illustration style: {STYLES[values['style']]}.",
        f"Complexity: {difficulty}.",
        f"Line thickness: {values['line']} out of 100.",
        f"Detail level: {values['detail']} out of 100.",
        f"Background detail: {values['background']} out of 100.",
    ]
    if values["closed"]:
        instructions.append("Prefer closed areas for coloring.")
    if values["white"]:
        instructions.append("Use a pure white background.")
    if values["no_shading"]:
        instructions.append("Avoid grayscale shading, crosshatching and solid black backgrounds.")
    if values["preserve"]:
        instructions.append("Preserve the recognizable appearance of story characters.")
    if values["border"]:
        instructions.append("Include a decorative border.")
    if values["remove_background"]:
        instructions.append("Remove the surrounding background and isolate the subjects.")
    instructions.append(f"Scene: {scene.title or 'Untitled scene'}.")
    instructions.append(f"Story context: {text} {dialogue}")
    prompt = " ".join(instructions)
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
        usage_service.record_usage(
            AIResponse(content=None, model=model, usage=image_usage(response)),
            "coloring_outline_redraw", user_id=user_id, project_id=project_id,
        )
        return normalized_png(base64.b64decode(response.data[0].b64_json, validate=True))
    def record_generated_usage(raw_response):
        usage_service.record_usage(
            AIResponse(content=None, model=model, usage=image_usage(raw_response)),
            "coloring_outline_generate", user_id=user_id, project_id=project_id,
        )

    response = provider.generate(ImageRequest(
        model=model, prompt=prompt, size="1024x1536", quality="medium", output_format="png"
    ), on_response=record_generated_usage)
    return normalized_png(response.image_data)


# MANUAL TESTS
# Convert a scene locally and inspect the resulting black lines on white paper.
# With an API test account, redraw a reference and generate a page from its story text.

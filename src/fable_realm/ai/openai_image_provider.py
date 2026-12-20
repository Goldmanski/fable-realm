# ============================================================
# IMPORTS
# ============================================================

import base64

from openai import OpenAI, OpenAIError

from .image_provider import (
    ImageProvider,
    ImageRequest,
    ImageResponse,
    ImageProviderError,
)


def image_usage(response):
    usage = getattr(response, "usage", None)
    if usage is None:
        return None
    inputs = getattr(usage, "input_tokens_details", None)
    outputs = getattr(usage, "output_tokens_details", None)
    return {
        "input_tokens": getattr(usage, "input_tokens", None),
        "output_tokens": getattr(usage, "output_tokens", None),
        "total_tokens": getattr(usage, "total_tokens", None),
        "input_text_tokens": getattr(inputs, "text_tokens", None),
        "input_image_tokens": getattr(inputs, "image_tokens", None),
        "output_text_tokens": getattr(outputs, "text_tokens", None),
        "output_image_tokens": getattr(outputs, "image_tokens", None),
    }

# ============================================================
# OPENAI IMAGE PROVIDER
# ============================================================

class OpenAIImageProvider(ImageProvider):

    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)

    # --------------------------------------------------------
    # GENERATE
    # --------------------------------------------------------

    def generate(self, request, on_response=None):

        try:
            response = self.client.images.generate(
                model=request.model,
                prompt=request.prompt,
                size=request.size,
                quality=request.quality,
                output_format=request.output_format,
            )

            if on_response is not None:
                on_response(response)

            image_data = base64.b64decode(
                response.data[0].b64_json
            )

        except OpenAIError as error:
            raise ImageProviderError(
                f"OpenAI image generation failed: {error}"
            ) from error

        usage = image_usage(response)

        content_type = f"image/{request.output_format}"

        return ImageResponse(
            image_data=image_data,
            content_type=content_type,
            model=request.model,
            usage=usage,
        )

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    print("\n=== CREATE ===")

    import streamlit as st

    provider = OpenAIImageProvider(
        api_key=st.secrets["openai"]["api_key"]
    )

    assert isinstance(provider, OpenAIImageProvider)
    assert isinstance(provider, ImageProvider)

    print("OpenAIImageProvider created successfully.")

    print("\n=== VERIFY: IMAGE GENERATION ===")

    request = ImageRequest(
        model="gpt-image-2.5-flare",
        prompt="A small fantasy castle surrounded by mountains"
    )

    response = provider.generate(request)

    assert isinstance(response, ImageResponse)
    assert isinstance(response.image_data, bytes)
    assert len(response.image_data) > 0
    assert response.content_type == "image/png"

    print("Image generated successfully.")
    print("Image data type:", type(response.image_data))
    print("Image size:", len(response.image_data), "bytes")
    print("Content type:", response.content_type)

    assert response.model == request.model
    assert isinstance(response.usage, dict)

    print("Model:", response.model)
    print("Usage:", response.usage)

    print("\nALL TESTS PASSED")

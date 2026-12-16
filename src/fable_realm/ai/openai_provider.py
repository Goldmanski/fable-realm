# ============================================================
# IMPORTS
# ============================================================

import logging

import instructor
from instructor.core.exceptions import InstructorError
from openai import OpenAI, OpenAIError

from .provider import (
    AIProvider,
    AIRequest,
    AIResponse,
    AIProviderError,
)

# ============================================================
# OPENAI PROVIDER
# ============================================================

class OpenAIProvider(AIProvider):

    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)

        self.instructor_client = instructor.from_openai(
            self.client
        )

    # --------------------------------------------------------
    # GENERATE
    # --------------------------------------------------------

    def generate(self, request):
        client = self.client
        structured = self.instructor_client
        retry_options = {}
        if request.timeout is not None:
            # Interactive callers use their own timeout without SDK transport retries.
            client = client.with_options(timeout=request.timeout, max_retries=0)
            if request.response_model is not None:
                structured = instructor.from_openai(client)
                retry_options["max_retries"] = 0

        try:
            if request.response_model is not None:
                content, response = (
                    structured.chat.completions.create_with_completion(
                        model=request.model,
                        messages=request.messages,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens,
                        response_model=request.response_model,
                        **retry_options,
                    )
                )
            else:
                response = client.chat.completions.create(
                    model=request.model,
                    messages=request.messages,
                    temperature=request.temperature,
                    max_tokens=request.max_tokens,
                )

                content = response.choices[0].message.content

        except (OpenAIError, InstructorError) as error:
            cause = error.__cause__ or error.__context__
            completion = getattr(error, "last_completion", None)
            choices = getattr(completion, "choices", None) or []
            finish_reason = getattr(choices[0], "finish_reason", None) if choices else None
            logging.getLogger(__name__).warning(
                "Model request failed (%s, cause %s, finish reason %s).",
                type(error).__name__, type(cause).__name__, finish_reason or "unavailable",
            )
            raise AIProviderError(f"OpenAI request failed ({type(error).__name__}).") from error

        usage = {}

        if response.usage is not None:
            usage = {
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
                "input_text_tokens": None,
                "input_image_tokens": None,
                "output_text_tokens": None,
                "output_image_tokens": None,
            }

        return AIResponse(
            content=content,
            model=response.model,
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

    import streamlit as st

    provider = OpenAIProvider(api_key=st.secrets["openai"]["api_key"])

    # --------------------------------------------------------
    # TEST OPENAI PROVIDER
    # --------------------------------------------------------

    print("\n--- OPENAI PROVIDER ---")
    print(provider.client)

    # --------------------------------------------------------
    # TEST GENERATE - PLAIN TEXT
    # --------------------------------------------------------

    request = AIRequest(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": "Write a short story."}
        ],
        temperature=0.8,
        max_tokens=100,
    )

    response = provider.generate(request)

    print("\n--- AI RESPONSE ---")
    print(response.content)
    print(response.model)
    print(response.usage)

    # --------------------------------------------------------
    # TEST AI PROVIDER ERROR
    # --------------------------------------------------------

    try:
        raise AIProviderError("Provider connection failed.")
    except AIProviderError as error:
        print("\n--- AI PROVIDER ERROR ---")
        print(error)

    # --------------------------------------------------------
    # TEST STRUCTURED RESPONSE
    # --------------------------------------------------------

    from .story_blueprint_schema import StoryBlueprintSchema

    structured_request = AIRequest(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": "Create a fantasy story blueprint about an exiled prince.",
            }
        ],
        temperature=0.8,
        max_tokens=1000,
        response_model=StoryBlueprintSchema,
    )

    structured_response = provider.generate(structured_request)

    print("\n--- STRUCTURED RESPONSE ---")
    print(type(structured_response))
    print(type(structured_response.content))
    print(structured_response.content.title)
    print(structured_response.content.synopsis)
    print(structured_response.content.genre)
    print(structured_response.content.main_characters)
    print(structured_response.usage)
    
    assert "input_tokens" in response.usage
    assert "output_tokens" in response.usage
    assert "total_tokens" in response.usage

    print("Input tokens:", response.usage["input_tokens"])
    print("Output tokens:", response.usage["output_tokens"])
    print("Total tokens:", response.usage["total_tokens"])

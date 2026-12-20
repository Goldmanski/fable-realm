
# ============================================================
# IMPORTS
# ============================================================

from datetime import datetime, timezone
import logging
from ..ai.provider import AIResponse
from ..domain.ai_usage_record import AIUsageRecord

# ============================================================
# AI USAGE SERVICE
# ============================================================

class AIUsageService:

    def __init__(self, repository):
        self.repository = repository

    # --------------------------------------------------------
    # MONTHLY ACCOUNT USAGE
    # --------------------------------------------------------

    def current_month(self, user_id):
        now = datetime.now(timezone.utc)
        month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month.month == 12:
            following_month = month.replace(year=month.year + 1, month=1)
        else:
            following_month = month.replace(month=month.month + 1)
        return month, self.repository.summarize_for_user(user_id, month, following_month)

    # --------------------------------------------------------
    # RECORD USAGE
    # --------------------------------------------------------

    def record_usage(
        self,
        response,
        operation,
        user_id=None,
        project_id=None,
    ):
        usage = response.usage or {}
        token_fields = (
            "input_tokens", "output_tokens", "total_tokens", "input_text_tokens",
            "input_image_tokens", "output_text_tokens", "output_image_tokens",
        )
        if all(usage.get(field) is None for field in token_fields):
            logging.getLogger(__name__).warning("AI usage unavailable for operation %s; no record saved.", operation)
            return None

        record = AIUsageRecord(
            id=None,
            operation=operation,
            model=response.model,
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
            total_tokens=usage.get("total_tokens"),
            input_text_tokens=usage.get("input_text_tokens"),
            input_image_tokens=usage.get("input_image_tokens"),
            output_text_tokens=usage.get("output_text_tokens"),
            output_image_tokens=usage.get("output_image_tokens"),
            created_at=datetime.now(timezone.utc),
            user_id=user_id,
            project_id=project_id,
        )

        try:
            return self.repository.save(record)
        except Exception as error:
            # The insert may already have committed: never retry it or the AI request here.
            logging.getLogger(__name__).error(
                "AI usage save failed for operation %s (%s, SQLSTATE %s); commit outcome may be unknown.",
                operation, type(error).__name__, getattr(error, "pgcode", None) or "unavailable",
            )
            return None

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    from ..ai.provider import AIResponse
    from ..infrastructure.ai_usage_repository import AIUsageRepository

    # --------------------------------------------------------
    # CREATE AI USAGE SERVICE
    # --------------------------------------------------------

    repository = AIUsageRepository()
    service = AIUsageService(repository)

    # --------------------------------------------------------
    # TEST TEXT GENERATION
    # --------------------------------------------------------

    text_response = AIResponse(
        content="Test story",
        model="gpt-4o",
        usage={
            "input_tokens": 100,
            "output_tokens": 200,
            "total_tokens": 300,
        },
    )

    record = service.record_usage(
        response=text_response,
        operation="generate_story",
        user_id="manual_test_user",
    )

    print("\n--- TEXT GENERATION ---")
    print("ID:", record.id)
    print("Operation:", record.operation)
    print("Model:", record.model)
    print("Input tokens:", record.input_tokens)
    print("Output tokens:", record.output_tokens)
    print("Total tokens:", record.total_tokens)

    # --------------------------------------------------------
    # TEST IMAGE GENERATION
    # --------------------------------------------------------

    image_response = AIResponse(
        content="Test image",
        model="gpt-image-2.5-flare",
        usage={
            "input_tokens": 100,
            "output_tokens": 500,
            "total_tokens": 600,
            "output_image_tokens": 500,
        },
    )

    record = service.record_usage(
        response=image_response,
        operation="generate_illustration",
        user_id="manual_test_user",
    )

    print("\n--- IMAGE GENERATION ---")
    print("ID:", record.id)
    print("Operation:", record.operation)
    print("Model:", record.model)
    print("Input tokens:", record.input_tokens)
    print("Output image tokens:", record.output_image_tokens)
    print("Total tokens:", record.total_tokens)

    # --------------------------------------------------------
    # TEST EMPTY USAGE
    # --------------------------------------------------------

    empty_response = AIResponse(
        content="Test response",
        model="gpt-4o",
        usage=None,
    )

    record = service.record_usage(
        response=empty_response,
        operation="generate_story",
    )

    print("\n--- EMPTY USAGE ---")
    print("Record:", record)
    assert record is None

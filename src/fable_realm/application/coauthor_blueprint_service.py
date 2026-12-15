"""Prepare the co-author's Blueprint review independently of Streamlit."""
import hashlib
from ..ai.coauthor_interjections import CoauthorReviewReply, DELIVERY_INSTRUCTIONS
from ..ai.coauthor_continuity import CONTINUITY_RULES
from ..ai.coauthor_personalities import build_coauthor_prompt
from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value

DEFAULT_MODEL = "gpt-4o"


# ============================================================
# BLUEPRINT REVIEW SIGNATURE
# ============================================================

def blueprint_review_signature(blueprint):
    """Return a stable signature for all story decisions used in AI review."""

    section_state = []
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        section_state.append((
            section_name,
            format_value(section.value),
            format_value(section.source_value),
        ))

    return hashlib.sha256(repr(section_state).encode("utf-8")).hexdigest()


# ============================================================
# GENERATE COAUTHOR SUGGESTION
# ============================================================

def generate_coauthor_suggestion(story_ai_service, blueprint, section_name, *, include_delivery=False):
    """Generate one concise story-development suggestion without rewriting prose."""

    if story_ai_service is None:
        raise RuntimeError("The AI Co-Author service is not configured.")

    selected_section = getattr(blueprint, section_name)
    section_context = []
    concept_context = []

    for name, label in BLUEPRINT_SECTIONS.items():
        current = getattr(blueprint, name)
        value = format_value(current.value).strip() or "[not drafted yet]"
        source_value = format_value(current.source_value).strip()
        section_context.append(f"{label}: {value}")
        if source_value:
            concept_context.append(f"{label}: {source_value}")

    system_message = """
You are Fable Realm's AI Co-Author: a thoughtful creative partner, not a copy editor.

Review the selected Blueprint section in the context of the complete story and its original Concept.
Focus only on meaningful STORY DEVELOPMENT and STORY CONSISTENCY:
- a concrete creative opportunity involving character motivation, relationships, conflict, stakes,
  mystery, worldbuilding, consequences, plot possibilities, or emotional arcs; OR
- a genuine contradiction, missing causal link, or unclear motivation that affects the story.

Do NOT suggest grammar, punctuation, vocabulary, sentence structure, tone polishing, shortening,
lengthening, or rewriting for style. Do NOT rewrite the selected section. Do NOT invent a problem
just to criticize, and do not automatically praise every section.
Choose the single most valuable observation. When there is a meaningful opportunity, suggest one
specific story-level idea. When the section is already coherent and well-developed, recommend keeping
it only when that is genuinely the best assessment. Balance creative suggestions, consistency notes,
and keep-as-is recommendations according to the actual section; do not force a fixed ratio.
Base observations only on the supplied Concept and Blueprint, and preserve established story facts.

RESPONSE FORMAT:
Address the author directly. Focus on the most valuable observation.
Adapt the length to the complexity of the issue. Be concise without sacrificing useful reasoning.
Do not rewrite the selected section in this automatic review.
""".strip()

    system_message += CONTINUITY_RULES + (
        "Prioritize a real continuity issue over optional suggestions. If present, "
        "give its level, the affected section and a concrete reason. For level I "
        "ask one focused question. Omit levels for compatible details."
    )
    concept_notes = "No separate Concept notes were saved."
    if concept_context:
        concept_notes = "\n".join(concept_context)
    user_message = (
        "FULL STORY BLUEPRINT:\n"
        + "\n".join(section_context)
        + "\n\nORIGINAL CONCEPT NOTES:\n"
        + concept_notes
        + "\n\nSELECTED SECTION: " + BLUEPRINT_SECTIONS[section_name]
        + "\nCURRENT CONTENT: "
        + (format_value(selected_section.value).strip() or "No draft has been created for this section yet.")
        + "\n\nProvide one concise Co-Author observation for this section, focusing on creative story development or a real consistency issue—not text editing."
    )

    response_model = None
    if include_delivery:
        system_message += "\n" + DELIVERY_INSTRUCTIONS
        response_model = CoauthorReviewReply
    response = story_ai_service.generate_text(
        user_message=user_message,
        system_message=build_coauthor_prompt(system_message, managed_humor=include_delivery),
        model=DEFAULT_MODEL,
        temperature=0.8,
        max_tokens=1200,
        operation="blueprint_coauthor_suggestion",
        project_id=blueprint.project_id,
        response_model=response_model,
    )

    suggestion = response.content
    if isinstance(suggestion, CoauthorReviewReply) and suggestion.comment.strip():
        return suggestion
    if not isinstance(suggestion, str) or not suggestion.strip():
        raise ValueError("The AI Co-Author returned an empty suggestion.")

    suggestion = suggestion.strip()

    return suggestion



# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from types import SimpleNamespace
    plan = SimpleNamespace()
    for name in BLUEPRINT_SECTIONS:
        setattr(plan, name, SimpleNamespace(value="Orra", source_value=None))
    first = blueprint_review_signature(plan)
    plan.title.value = "Orra at dawn"
    second = blueprint_review_signature(plan)
    print("Different plan after a title edit:", first != second)
    assert first != second

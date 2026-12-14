# ============================================================
# IMPORTS
# ============================================================

from typing import Literal

from pydantic import BaseModel

# ============================================================
# STRUCTURED NARRATIVE ASSESSMENT
# ============================================================

class NarrativeFindingResponse(BaseModel):
    # The key links the quoted evidence to an element supplied by Studio.
    element_key: str
    evidence: str
    proposal_excerpt: str

    # A narrator can report a belief without confirming that it is true.
    evidence_kind: Literal[
        "explicit_fact", "belief", "spoken_claim", "trait", "inference"
    ]
    proposal_kind: Literal["assertion", "belief", "question", "other"]
    relation: Literal["direct_opposition", "broken_exchange", "editorial"]
    introduced_by_edit: bool

    # Keep a neutral description separate from a possible conflict.
    observation: str
    compatible_reading: str | None
    conflict_reason: str | None


# ============================================================
# COMPLETE ASSESSMENT RESPONSE
# ============================================================

class NarrativeAssessmentResponse(BaseModel):
    findings: list[NarrativeFindingResponse]


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from pydantic import ValidationError

    # --------------------------------------------------------
    # TEST 1: ACCEPT A COMPLETE FINDING
    # --------------------------------------------------------

    finding = NarrativeFindingResponse(
        element_key="E2",
        evidence="The bell rang once.",
        proposal_excerpt="I believe the bell never rang.",
        evidence_kind="explicit_fact",
        proposal_kind="belief",
        relation="editorial",
        introduced_by_edit=True,
        observation="Iren doubts what the narrator describes.",
        compatible_reading="Iren may have missed the sound.",
        conflict_reason=None,
    )

    report = NarrativeAssessmentResponse(findings=[finding])
    assert report.findings[0].proposal_kind == "belief"
    assert report.findings[0].conflict_reason is None
    print("TEST 1 PASSED")

    # --------------------------------------------------------
    # TEST 2: ALLOW A REPORT WITH NO FINDINGS
    # --------------------------------------------------------

    report = NarrativeAssessmentResponse(findings=[])
    assert report.findings == []
    print("TEST 2 PASSED")

    # --------------------------------------------------------
    # TEST 3: REJECT AN UNKNOWN RELATION
    # --------------------------------------------------------

    data = finding.model_dump()
    data["relation"] = "unknown"

    try:
        NarrativeFindingResponse.model_validate(data)
    except ValidationError as error:
        assert error.errors()[0]["loc"] == ("relation",)
    else:
        raise AssertionError("An unknown relation was accepted.")

    print("TEST 3 PASSED")
    print("\n--- ALL TESTS PASSED ---")

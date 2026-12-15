"""Continuity criteria shared by Concept and Blueprint."""

CONTINUITY_RULES = """
Compare the proposed facts with the author's established story, including drafts.
Check character origin and affiliations, universe boundaries, technology and its
availability, magic and its limits, historical era, and narrative tone. Also
check cause and effect. Distinguish an in-world inconsistency from prose style.
The author's adaptation takes precedence over outside lore. A familiar name
alone does not establish an imported character. Look for corroborating details
such as a named order, abilities or explicit origin. Do not invent canon.
Respect deliberate crossovers, alternate histories, mysteries and tonal contrasts.
For example a visitor arriving through an explicitly supplied portal already has
an explanation. Omit the origin/universe warning, even if the portal is new.
Only report an independent problem if a specific established rule is violated.
Check whether the author has already explained the connection. A new detail or
an unfilled field alone is harmless. A crossover can still break a separate rule.
I: a concrete link needs explanation, e.g. a visitor retains an order from another
universe and the setting has no established connection to it. Identify the link.
II: a specific rule or connected event needs adjustment, e.g. working radios
inside a zone explicitly blocking all transmissions.
III: the premise or causal chain fails, e.g. unrestricted resurrection removes
the irreversible loss on which the entire plot depends.
Use the smallest justified level. Preserve the author's facts and leave open
creative decisions to the author. Do not silently add an explanation or portal.
"""

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    for topic in ("origin", "universe", "technology", "magic", "era", "tone"):
        print("Continuity check", topic)
        assert topic in CONTINUITY_RULES

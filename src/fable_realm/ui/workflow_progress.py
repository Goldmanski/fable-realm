"""Shared progress indicator for the Concept → Blueprint → Studio workflow.

This component tracks only the three main application stages. It is shared by
Concept, Blueprint and Studio; progress inside Blueprint sections is handled by
the separate Blueprint approval indicators.
"""

import streamlit as st

from src.fable_realm.ui.typography import TYPOGRAPHY_STYLES


WORKFLOW_STAGES = (
    (1, "CONCEPT"),
    (2, "BLUEPRINT"),
    (3, "STUDIO"),
)

# The overall project progress is split between the three workflow phases.
# Concept contributes 0-33%, Blueprint 33-66%, and Studio 66-100%.
WORKFLOW_PHASES = {
    1: (0.0, 33.0),
    2: (33.0, 33.0),
    3: (66.0, 34.0),
}

# Six chapters is the default progress target, not a story-length limit.
# Additional chapters are always allowed; progress simply remains at 100%.
STUDIO_CHAPTER_TARGET = 6


WORKFLOW_PROGRESS_STYLES = """
<style>
.fable-workflow-progress {
    width: 100%;
    margin: 12px 0 0;
    padding: 0 10px;
    box-sizing: border-box;
}

/*
 * Keep the progress component at the same viewport position on all stages.
 * At wide desktop sizes, its midpoint is aligned to the midpoint between the
 * navigation buttons' bottom edge (72px) and the Studio header card's top
 * edge (222px). Medium-width layouts use a larger correction because the
 * Studio card shifts upward at that responsive breakpoint.
 */
@media (min-width: 1281px) {
    .fable-workflow-progress[data-active-step="1"],
    .fable-workflow-progress[data-active-step="2"],
    .fable-workflow-progress[data-active-step="3"] {
        position: relative !important;
        top: -11.25px !important;
    }
}

@media (min-width: 601px) and (max-width: 1280px) {
    .fable-workflow-progress[data-active-step="1"],
    .fable-workflow-progress[data-active-step="2"],
    .fable-workflow-progress[data-active-step="3"] {
        position: relative !important;
        top: -15px !important;
    }
}

/* The route starts above Concept and ends above Studio. */
.fable-workflow-progress__direction {
    position: relative;
    height: 10px;
    margin: 0 16.5% 4px;
}

/* The subdued line is the route that is still ahead. */
.fable-workflow-progress__direction-line {
    position: absolute;
    z-index: 0;
    top: 5px;
    left: 0;
    right: 0;
    height: 1px;
    background: rgba(214, 183, 126, .22);
}

/* The gold line advances only when the active workflow stage changes. */
.fable-workflow-progress__direction-progress {
    position: absolute;
    z-index: 1;
    top: 4px;
    left: 0;
    width: 0;
    height: 2px;
    background: linear-gradient(
        90deg,
        rgba(229, 201, 143, .98),
        rgba(214, 183, 126, .9)
    );
    box-shadow: 0 0 5px rgba(229, 201, 143, .35);
    transition: width .65s ease;
}

/* The shared component receives the calculated overall percentage.
   The inline width is applied directly to the gold progress element. */

/* Checkpoints mark the two boundaries between the three workflow phases.
   They stay muted red until the global progress reaches their threshold. */
.fable-workflow-progress__checkpoint {
    position: absolute;
    z-index: 3;
    top: 5px;
    width: 2px;
    height: 13px;
    box-sizing: border-box;
    transform: translate(-50%, -50%);
    border-radius: 0;
    background: #A95757;
    box-shadow: 0 0 3px rgba(169, 87, 87, .18);
    transition:
        background-color .35s ease,
        box-shadow .35s ease,
        filter .35s ease;
}

/*
 * A reached checkpoint stays continuously illuminated. The marker itself
 * remains a narrow, fixed-size gold line; layered shadows create the glow
 * without pulsing, scaling or changing its shape.
 */
.fable-workflow-progress__checkpoint.is-reached {
    background: #F7DFA7;
    box-shadow:
        0 0 2px 1px rgba(255, 239, 202, .76),
        0 0 5px 2px rgba(255, 218, 145, .68),
        0 0 10px 3px rgba(229, 190, 103, .48),
        0 0 17px 5px rgba(214, 183, 126, .26);
    filter: brightness(1.08);
}

/* Kept as a state class for compatibility; reached points do not blink. */
.fable-workflow-progress__checkpoint.is-pulsing {
    animation: none !important;
}

/* Direction arrow at the end of the complete route. */
.fable-workflow-progress__direction-line::after {
    content: "";
    position: absolute;
    z-index: 2;
    top: -4px;
    right: 0;
    width: 8px;
    height: 8px;
    border-top: 1px solid rgba(214, 183, 126, .45);
    border-right: 1px solid rgba(214, 183, 126, .45);
    transform: rotate(45deg);
}

.fable-workflow-progress__steps {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    width: 100%;
}

.fable-workflow-progress__step {
    min-width: 0;
    display: flex;
    justify-content: center;
    padding: 7px 10px 8px;
    color: #8E8A83;
    text-align: center;
    transition: color .2s ease;
}

.fable-workflow-progress__step.is-active {
    color: #F1E6D2;
}

.fable-workflow-progress__heading {
    display: flex;
    align-items: baseline;
    justify-content: center;
    gap: 7px;
    line-height: 1;
    white-space: nowrap;
}

.fable-workflow-progress__number {
    color: #D6B77E;
    font: 700 10px/1.1 Arial, sans-serif;
    letter-spacing: 1px;
}

.fable-workflow-progress__name {
    font: 600 15px/1.1 Georgia, serif;
    letter-spacing: .4px;
}

.fable-workflow-progress__state {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    margin-top: 5px;
    white-space: nowrap;
}

/* Completed-stage check mark. */
.fable-workflow-progress__state-icon--complete {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 10px;
    width: 10px;
    height: 10px;
    color: #59B96D;
    font: 700 10px/1 Arial, sans-serif;
}

/* Active-stage review loop. */
.fable-workflow-progress__state-icon--active {
    display: inline-block;
    flex: 0 0 9px;
    width: 9px;
    height: 9px;
    background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%2012%2012%22%3E%3Cpath%20d%3D%22M9.6%204.1A4.1%204.1%200%201%200%2010%207%22%20fill%3D%22none%22%20stroke%3D%22%23E5C98F%22%20stroke-width%3D%221.45%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%2F%3E%3Cpath%20d%3D%22M9.6%201.5v2.8H6.8%22%20fill%3D%22none%22%20stroke%3D%22%23E5C98F%22%20stroke-width%3D%221.45%22%20stroke-linecap%3D%22round%22%20stroke-linejoin%3D%22round%22%2F%3E%3C%2Fsvg%3E");
    background-position: center;
    background-repeat: no-repeat;
    background-size: contain;
}

/* Upcoming-stage arrow. */
.fable-workflow-progress__state-icon--upcoming {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 10px;
    width: 10px;
    height: 10px;
    color: #83AFCB;
    font: 700 11px/1 Arial, sans-serif;
}

@media (max-width: 600px) {
    .fable-workflow-progress {
        margin-bottom: var(--fable-workflow-content-gap, 16px);
        padding: 0 2px;
    }

    .fable-workflow-progress__direction {
        margin-left: 16%;
        margin-right: 16%;
    }

    .fable-workflow-progress__steps {
        gap: 5px;
    }

    .fable-workflow-progress__step {
        min-height: 58px;
        padding: 7px 3px 8px;
    }

    .fable-workflow-progress__heading {
        flex-direction: column;
        align-items: center;
        gap: 3px;
    }

    .fable-workflow-progress__name {
        font-size: 10px;
    }

    .fable-workflow-progress__state {
        gap: 3px;
    }
}

@media (prefers-reduced-motion: reduce) {
    .fable-workflow-progress__step,
    .fable-workflow-progress__direction-progress {
        transition: none;
    }

}
</style>
"""


# ============================================================
# CALCULATE WORKFLOW PERCENTAGE
# ============================================================

def calculate_workflow_percentage(active_step, completed_items, total_items):
    """Calculate cumulative progress across Concept, Blueprint and Studio.

    Concept: 0-33% according to populated information sections.
    Blueprint: 33-66% according to accepted Blueprint sections.
    Studio: 66-100% according to chapters, with six as the default target.
    """
    if type(active_step) is not int or active_step not in WORKFLOW_PHASES:
        raise ValueError("active_step must be 1, 2 or 3.")

    if type(completed_items) is not int or completed_items < 0:
        raise ValueError("completed_items must be a non-negative integer.")

    if type(total_items) is not int or total_items <= 0:
        raise ValueError("total_items must be a positive integer.")

    phase_start, phase_width = WORKFLOW_PHASES[active_step]
    bounded_completed = min(completed_items, total_items)
    phase_progress = bounded_completed / total_items
    percentage = phase_start + (phase_progress * phase_width)
    return round(percentage, 2)


def _render_checkpoints(progress_percentage, active_step):
    """Render completion markers and pulse the newly reached checkpoint.

    The Concept marker pulses only while Concept is the active stage and all
    seven Concept sections have been accepted. The Blueprint marker behaves
    the same way while all nine Blueprint sections are accepted. Entering the
    next stage keeps the marker gold but stops its pulse.
    """
    checkpoints = (
        (33.0, "CONCEPT COMPLETE", 1),
        (66.0, "BLUEPRINT COMPLETE", 2),
    )
    markup = []

    for threshold, label, stage_number in checkpoints:
        is_reached = progress_percentage >= threshold
        # Append the class when this stage is reached, otherwise append an empty string.
        reached_class = " is-reached" if is_reached else ""
        pulsing_class = ""
        if is_reached and active_step == stage_number:
            pulsing_class = " is-pulsing"
        if is_reached:
            accessible_label = f"{label} — reached"
        else:
            accessible_label = f"{label} — not reached"
        markup.append(
            f'<span class="fable-workflow-progress__checkpoint'
            f'{reached_class}{pulsing_class}" '
            f'style="left: {threshold:.0f}%;" '
            f'role="img" aria-label="{accessible_label}"></span>'
        )

    return "".join(markup)


# ============================================================
# RENDER WORKFLOW PROGRESS
# ============================================================

def render_workflow_progress(active_step, completed_items, total_items):
    """Render the shared, data-driven Concept → Blueprint → Studio indicator.

    Pass the number of populated Concept sections, accepted Blueprint sections,
    or existing Studio chapters depending on the active screen. This function
    owns the cumulative phase calculation and the shared visual presentation.
    """
    progress_percentage = calculate_workflow_percentage(
        active_step=active_step,
        completed_items=completed_items,
        total_items=total_items,
    )

    steps = []

    for number, name in WORKFLOW_STAGES:
        if number < active_step:
            state_class = "is-complete"
            state_label = "COMPLETED"
            state_icon = (
                '<span class="fable-workflow-progress__state-icon '
                'fable-workflow-progress__state-icon--complete" '
                'aria-hidden="true">✓</span>'
            )
        elif number == active_step:
            state_class = "is-active"
            state_label = "YOU ARE HERE"
            state_icon = (
                '<span class="fable-workflow-progress__state-icon '
                'fable-workflow-progress__state-icon--active" '
                'aria-hidden="true"></span>'
            )
        else:
            state_class = "is-upcoming"
            state_label = "UPCOMING"
            state_icon = (
                '<span class="fable-workflow-progress__state-icon '
                'fable-workflow-progress__state-icon--upcoming" '
                'aria-hidden="true">→</span>'
            )

        steps.append(
            f'<div class="fable-workflow-progress__step {state_class}">'
            '<div>'
            '<div class="fable-workflow-progress__heading">'
            f'<span class="fable-workflow-progress__number">STEP {number}</span>'
            f'<span class="fable-workflow-progress__name">{name}</span>'
            '</div>'
            '<div class="fable-workflow-progress__state fable-section-label">'
            f'{state_icon}'
            f'<span>{state_label}</span>'
            '</div>'
            '</div>'
            '</div>'
        )

    markup = (
        TYPOGRAPHY_STYLES
        + WORKFLOW_PROGRESS_STYLES
        + f'<div class="fable-workflow-progress" '
        f'data-active-step="{active_step}" '
        f'data-progress-percentage="{progress_percentage}">'
        '<div class="fable-workflow-progress__direction" aria-hidden="true">'
        '<div class="fable-workflow-progress__direction-line"></div>'
        f'<div class="fable-workflow-progress__direction-progress" '
        f'style="width: {progress_percentage:.2f}%;"></div>'
        + _render_checkpoints(progress_percentage, active_step)
        + '</div>'
        '<div class="fable-workflow-progress__steps">'
        + "".join(steps)
        + '</div>'
        + '</div>'
    )

    # Keep the same rendering path used by the original shared component.
    # The indicator is static HTML/CSS, so no JavaScript-enabled renderer is needed.
    st.markdown(markup, unsafe_allow_html=True)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST STAGE BOUNDARIES
    # --------------------------------------------------------

    assert calculate_workflow_percentage(1, 0, 7) == 0
    assert calculate_workflow_percentage(1, 7, 7) == calculate_workflow_percentage(2, 0, 9)
    assert calculate_workflow_percentage(3, 10, 6) == 100

    print("STAGE BOUNDARIES PASSED")

    # --------------------------------------------------------
    # TEST INVALID TOTAL
    # --------------------------------------------------------

    try:
        calculate_workflow_percentage(1, 1, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero total accepted.")

    print("INVALID TOTAL PASSED")

    print("\n--- ALL TESTS PASSED ---")

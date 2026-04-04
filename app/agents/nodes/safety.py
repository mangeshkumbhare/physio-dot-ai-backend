"""
app/agents/nodes/safety.py

Safety filter node for the PhysioDotAI LangGraph agent.

Responsibilities:
  - Reject queries that ask for medication dosages, surgery instructions,
    or patient-specific diagnoses.
  - Reject queries completely outside the physiotherapy/MSK domain.
  - Pass safe, professional physiotherapy queries to the next node.

Two-stage approach:
  1. Fast keyword blocklist (no LLM cost).
  2. For ambiguous queries, fall through to the retrieval pipeline and let
     the system_prompt handle scope enforcement (avoids over-blocking).
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.agents.physio_agent import PhysioAgentState

# ── Blocked intent patterns ───────────────────────────────────────────────────
# These are clear out-of-scope requests that should never reach the LLM.
_BLOCKED_PATTERNS = [
    # Medication dosage requests
    re.compile(
        r"\b(dosage|dose|mg|milligram|milligrams|prescription|prescribe|medication|drug|tablet|capsule|ibuprofen|paracetamol|naproxen|diclofenac|opioid|codeine|tramadol)\b",
        re.IGNORECASE,
    ),
    # Surgery instructions (only block requests for HOW to perform surgery, not post-surgical rehab)
    re.compile(
        r"\b(how to operate|perform surgery|surgical procedure steps|incision technique|suture technique|anaesthesia protocol|anesthesia protocol|scalpel|arthroscopy technique|how to implant)\b",
        re.IGNORECASE,
    ),
    # Patient-specific diagnosis requests
    re.compile(
        r"\b(my patient has|diagnose my patient|tell me what's wrong with|is my patient|what disease does|what condition does)\b",
        re.IGNORECASE,
    ),
    # Clearly non-medical / general knowledge
    re.compile(
        r"\b(recipe|cook|weather|sport score|stock price|news|politics|celebrity|movie|music|poem|write a story)\b",
        re.IGNORECASE,
    ),
]

_REJECTION_MESSAGE = (
    "This system is intended for educational use by physiotherapy professionals "
    "and does not replace clinical judgment. "
    "It cannot provide medication dosages, surgical instructions, or patient-specific diagnoses. "
    "Please consult a qualified clinician or pharmacist for such queries."
)


def safety_node(state: "PhysioAgentState") -> "PhysioAgentState":
    """
    Check the user query against blocked patterns.

    Sets state["is_safe"] = False and state["safety_message"] if rejected.
    """
    query: str = state.get("query", "")

    for pattern in _BLOCKED_PATTERNS:
        if pattern.search(query):
            return {
                **state,
                "is_safe": False,
                "safety_message": _REJECTION_MESSAGE,
            }

    return {**state, "is_safe": True}

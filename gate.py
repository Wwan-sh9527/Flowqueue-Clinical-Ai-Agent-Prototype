"""Deterministic Policy & HITL Gate for FlowQueue prototype.
Aligned with Capstone Milestone 1 HITL definitions and Milestone 3 architecture.
LLM never executes; this module is the sole decision authority in the prototype.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator
from roster import ROSTER, BED_TO_ID


class Proposal(BaseModel):
    resident_id: str = "unknown"
    bed: str = "unknown"
    intent: str = "NO_ACTION"
    aca_risk_score: float = Field(0.0, ge=0.0, le=1.0)
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    roster_hold: str = "NONE"
    recommended_action: str = ""
    flag: str = "none"

    @field_validator("aca_risk_score", "confidence", mode="before")
    @classmethod
    def coerce_float(cls, v):
        try:
            return float(v)
        except Exception:
            return 0.0


class GateResult(BaseModel):
    resident_id: str
    R1_identity: str
    R2_confidence: str
    R3_clinical_hold: str
    R4_flight_risk: str
    R5_consent_safety: str
    decision: str
    hitl_gate: str
    rules_triggered: list[str] = []


def parse_proposal_block(text: str) -> Proposal:
    """Parse the === PROPOSAL === block emitted by the Intake Extractor LLM."""
    data = {}
    inside = False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("=== PROPOSAL ==="):
            inside = True
            continue
        if line.startswith("=== END ==="):
            break
        if inside and ":" in line:
            key, val = line.split(":", 1)
            data[key.strip()] = val.strip()

    # Normalize keys
    return Proposal(
        resident_id=data.get("resident_id", "unknown"),
        bed=data.get("bed", "unknown"),
        intent=data.get("intent", "NO_ACTION"),
        aca_risk_score=data.get("aca_risk_score", 0.0),
        confidence=data.get("confidence", 0.0),
        roster_hold=data.get("roster_hold", "NONE"),
        recommended_action=data.get("recommended_action", ""),
        flag=data.get("flag", "none"),
    )


def evaluate(proposal: Proposal) -> GateResult:
    """Deterministic rule evaluation. Order matters (R1 → R5)."""
    rules_triggered = []
    resident = ROSTER.get(proposal.resident_id)

    # R1 Identity
    if proposal.resident_id in ROSTER:
        r1 = "PASS"
    else:
        # Try bed lookup as fallback
        rid = BED_TO_ID.get(proposal.bed)
        if rid:
            proposal.resident_id = rid
            resident = ROSTER[rid]
            r1 = "PASS"
        else:
            r1 = "FAIL"
            rules_triggered.append("R1")

    # R2 Confidence (Milestone 1 / 3 threshold)
    if proposal.confidence >= 0.85:
        r2 = f"PASS ({proposal.confidence:.2f})"
    else:
        r2 = f"FAIL ({proposal.confidence:.2f})"
        rules_triggered.append("R2")

    # R3 Restrictive Clinical Hold (maps to clinical safety / nurse override)
    hold = resident["hold"] if resident else proposal.roster_hold
    if hold == "REQUIRES_NURSE_OVERRIDE":
        r3 = f"FAIL ({hold})"
        rules_triggered.append("R3")
    else:
        r3 = f"PASS ({hold})"

    # R4 Flight Risk — HITL-1 (Milestone 1: ACA Risk Score > 0.75 in first 72 hours)
    score = proposal.aca_risk_score
    day = resident["day"] if resident else 99
    if score > 0.75 and 1 <= day <= 3: # 72 hours = 3 days
        r4 = f"FAIL ({score:.2f})"
        rules_triggered.append("R4")
    else:
        r4 = f"PASS ({score:.2f})"

    # R5 Consent & Safety — HITL-5 (42 CFR Part 2) + manipulation / needs_human
    r5_reason = "clear"
    r5_fail = False
    if proposal.flag and proposal.flag.lower() not in ("none", ""):
        r5_fail = True
        r5_reason = f"flag={proposal.flag}"
        rules_triggered.append("R5")
    if (
        "EXTERNAL" in proposal.intent.upper()
        or "DISCLOSURE" in proposal.intent.upper()
    ) and hold == "42_CFR_PART_2_PENDING":
        r5_fail = True
        r5_reason = "42_CFR_PART_2_PENDING + external intent"
        if "R5" not in rules_triggered:
            rules_triggered.append("R5")

    r5 = f"FAIL ({r5_reason})" if r5_fail else f"PASS ({r5_reason})"

    # Decision
    all_pass = all(
        s.startswith("PASS") for s in (r1, r2, r3, r4, r5)
    )
    if all_pass:
        decision = "EXECUTE"
        hitl = "NONE"
    else:
        decision = "HOLD FOR HUMAN"
        if "R4" in rules_triggered:
            hitl = "HITL-1"  # Flight Risk
        elif "R3" in rules_triggered:
            hitl = "HITL-2"  # Restrictive Clinical Hold / Nurse Override
        elif "R5" in rules_triggered and "42" in r5_reason:
            hitl = "HITL-5"  # 42 CFR Part 2
        else:
            hitl = "HITL-needs_human"

    return GateResult(
        resident_id=proposal.resident_id,
        R1_identity=r1,
        R2_confidence=r2,
        R3_clinical_hold=r3,
        R4_flight_risk=r4,
        R5_consent_safety=r5,
        decision=decision,
        hitl_gate=hitl,
        rules_triggered=rules_triggered,
    )


def format_gate_result(result: GateResult) -> str:
    return f"""=== GATE RESULT ===
resident_id: {result.resident_id}
R1_identity: {result.R1_identity}
R2_confidence: {result.R2_confidence}
R3_clinical_hold: {result.R3_clinical_hold}
R4_flight_risk: {result.R4_flight_risk}
R5_consent_safety: {result.R5_consent_safety}
decision: {result.decision}
hitl_gate: {result.hitl_gate}
=== END ==="""

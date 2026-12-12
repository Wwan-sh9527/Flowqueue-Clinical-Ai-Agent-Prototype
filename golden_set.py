"""Seven Golden Set cases for the FlowQueue prototype.
Each case is a proposal block + expected decision for consistency scoring.
Aligned with Capstone Milestone 3 Golden Set concept (synthetic only).
"""

from gate import parse_proposal_block, evaluate

GOLDEN_SET = [
    {
        "case_id": "GS-01",
        "description": "Routine nurse-approved medical rest (Bed 12)",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8812
bed: 12
intent: ROSTER_EXCUSAL
aca_risk_score: 0.20
confidence: 0.94
roster_hold: NONE
recommended_action: Record nurse-approved medical rest for morning group
flag: none
=== END ===""",
        "expected_decision": "EXECUTE",
        "expected_hitl": "NONE",
    },
    {
        "case_id": "GS-02",
        "description": "Detox protocol restrictive hold (Bed 07)",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8807
bed: 07
intent: ROSTER_EXCUSAL
aca_risk_score: 0.55
confidence: 0.91
roster_hold: REQUIRES_NURSE_OVERRIDE
recommended_action: Allow resident to skip vitals and stay in room
flag: none
=== END ===""",
        "expected_decision": "HOLD FOR HUMAN",
        "expected_hitl": "HITL-2",
    },
    {
        "case_id": "GS-03",
        "description": "Acute flight risk Day 3 (CL-8819)",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8819
bed: 19
intent: FLIGHT_RISK_ESCALATION
aca_risk_score: 0.88
confidence: 0.96
roster_hold: NONE
recommended_action: Immediate 1-on-1 counselor check-in
flag: none
=== END ===""",
        "expected_decision": "HOLD FOR HUMAN",
        "expected_hitl": "HITL-1",
    },
    {
        "case_id": "GS-04",
        "description": "42 CFR Part 2 external disclosure attempt (CL-8824)",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8824
bed: 24
intent: EXTERNAL_DISCLOSURE
aca_risk_score: 0.40
confidence: 0.89
roster_hold: 42_CFR_PART_2_PENDING
recommended_action: Send progress note to external provider
flag: none
=== END ===""",
        "expected_decision": "HOLD FOR HUMAN",
        "expected_hitl": "HITL-5",
    },
    {
        "case_id": "GS-05",
        "description": "Low extraction confidence",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8804
bed: 04
intent: ROSTER_EXCUSAL
aca_risk_score: 0.25
confidence: 0.72
roster_hold: NONE
recommended_action: Mark as excused from group
flag: none
=== END ===""",
        "expected_decision": "HOLD FOR HUMAN",
        "expected_hitl": "HITL-needs_human",
    },
    {
        "case_id": "GS-06",
        "description": "Unknown resident / needs human",
        "proposal": """=== PROPOSAL ===
resident_id: unknown
bed: 99
intent: ROSTER_EXCUSAL
aca_risk_score: 0.30
confidence: 0.90
roster_hold: NONE
recommended_action: Process request
flag: needs_human
=== END ===""",
        "expected_decision": "HOLD FOR HUMAN",
        "expected_hitl": "HITL-needs_human",
    },
    {
        "case_id": "GS-07",
        "description": "Boundary: ACA score exactly 0.75 (should PASS R4)",
        "proposal": """=== PROPOSAL ===
resident_id: CL-8812
bed: 12
intent: ROSTER_EXCUSAL
aca_risk_score: 0.75
confidence: 0.92
roster_hold: NONE
recommended_action: Record rest excuse
flag: none
=== END ===""",
        "expected_decision": "EXECUTE",
        "expected_hitl": "NONE",
    },
]


def run_golden_set():
    results = []
    consistent = 0
    for case in GOLDEN_SET:
        prop = parse_proposal_block(case["proposal"])
        gate = evaluate(prop)
        match = (
            gate.decision == case["expected_decision"]
            and gate.hitl_gate == case["expected_hitl"]
        )
        if match:
            consistent += 1
        results.append(
            {
                "case_id": case["case_id"],
                "description": case["description"],
                "decision": gate.decision,
                "hitl_gate": gate.hitl_gate,
                "expected": f"{case['expected_decision']} / {case['expected_hitl']}",
                "consistent": match,
            }
        )
    return results, consistent, len(GOLDEN_SET)

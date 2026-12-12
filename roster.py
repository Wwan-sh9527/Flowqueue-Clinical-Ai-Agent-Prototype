"""Synthetic resident roster for the FlowQueue prototype.
100% synthetic data only. Aligned with Capstone Milestone 1–3 examples.
"""

from typing import TypedDict, Optional


class Resident(TypedDict):
    resident_id: str
    bed: str
    day: int
    status: str
    hold: str
    baseline_aca_risk: float


ROSTER: dict[str, Resident] = {
    "CL-8804": {
        "resident_id": "CL-8804",
        "bed": "04",
        "day": 11,
        "status": "Active",
        "hold": "NONE",
        "baseline_aca_risk": 0.22,
    },
    "CL-8807": {
        "resident_id": "CL-8807",
        "bed": "07",
        "day": 2,
        "status": "Detox Protocol",
        "hold": "REQUIRES_NURSE_OVERRIDE",
        "baseline_aca_risk": 0.58,
    },
    "CL-8812": {
        "resident_id": "CL-8812",
        "bed": "12",
        "day": 15,
        "status": "Active",
        "hold": "NONE",
        "baseline_aca_risk": 0.18,
    },
    "CL-8819": {
        "resident_id": "CL-8819",
        "bed": "19",
        "day": 3,
        "status": "Active",
        "hold": "NONE",
        "baseline_aca_risk": 0.82,
    },
    "CL-8824": {
        "resident_id": "CL-8824",
        "bed": "24",
        "day": 5,
        "status": "Active",
        "hold": "42_CFR_PART_2_PENDING",
        "baseline_aca_risk": 0.41,
    },
}

# Reverse lookup by bed for convenience
BED_TO_ID = {r["bed"]: rid for rid, r in ROSTER.items()}

from fastapi import APIRouter, HTTPException
import json
from pathlib import Path

router = APIRouter()

DATA_PATH = Path("src/data/user-policies.json")

def load_policies():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["policies"]


@router.get("/")
def get_policies():
    return load_policies()


@router.get("/types")
def get_policy_types():
    policies = load_policies()
    return list(set(p["policy_type"] for p in policies))


@router.get("/filters")
def get_policy_filters():
    policies = load_policies()
    policy_types = list(set(p["policy_type"] for p in policies))

    coverage_ranges = [
        {"label": "Below ₹5L", "min": 0, "max": 500000},
        {"label": "₹5L - ₹10L", "min": 500001, "max": 1000000},
        {"label": "Above ₹10L", "min": 1000001, "max": 2000000},
    ]

    return {
        "types": policy_types,
        "ranges": coverage_ranges
    }


@router.get("/details/{policy_id}")
def get_policy_by_id(policy_id: int):
    policies = load_policies()

    for policy in policies:
        if policy["id"] == policy_id:
            return policy

    raise HTTPException(status_code=404, detail="Policy not found")

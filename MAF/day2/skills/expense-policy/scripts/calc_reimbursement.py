"""
Deterministic helper script bundled with the `expense-policy` skill.

The agent runs this via the `run_skill_script` tool instead of doing math itself -
LLMs are great at language, scripts are great at arithmetic and rules.

Usage: python calc_reimbursement.py --category meals --amount 120
"""

import argparse
import json

LIMITS = {"meals": 75.0, "hotel": 250.0, "taxi": 60.0, "flight": 900.0}

parser = argparse.ArgumentParser()
parser.add_argument("--category", required=True)
parser.add_argument("--amount", required=True, type=float)
args = parser.parse_args()

category = args.category.lower().strip()
limit = LIMITS.get(category)
if limit is None:
    result = {"decision": "REJECTED", "reimbursable": 0, "reason": f"Unknown category '{category}'"}
elif args.amount <= limit:
    result = {"decision": "APPROVED", "reimbursable": args.amount, "limit": limit}
else:
    result = {"decision": "PARTIALLY APPROVED", "reimbursable": limit, "limit": limit,
              "not_reimbursed": round(args.amount - limit, 2)}

print(json.dumps(result))

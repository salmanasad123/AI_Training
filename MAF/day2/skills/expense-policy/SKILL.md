---
name: expense-policy
description: Company travel & expense reimbursement SOP. Use when someone asks whether an expense (meals, hotel, taxi, flights) can be reimbursed or how much they will get back.
---

# Expense Reimbursement SOP (policy code EXP-2026)

Follow these steps exactly:

1. Read the resource `limits.md` with `read_skill_resource` to get the daily limits per category.
2. Run the script `scripts/calc_reimbursement.py` with `run_skill_script`, passing the arguments
   `category` (meals | hotel | taxi | flight) and `amount` (number, in USD).
   Example args: {"category": "meals", "amount": 120}
3. Reply in this format:
   - **Decision:** APPROVED / PARTIALLY APPROVED / REJECTED
   - **Reimbursable amount:** $X
   - **Reason:** one sentence that cites the limit and policy code EXP-2026

#!/usr/bin/env python3
"""Compare debt avalanche and snowball repayment. Reads JSON from stdin."""

import copy
import json
import sys


def simulate(source, extra_payment, method, max_months=1200):
    debts = copy.deepcopy(source)
    total_interest = 0.0
    schedule = []
    paid_names = set()
    monthly_budget = sum(d["minimum_payment"] for d in debts) + extra_payment
    for month in range(1, max_months + 1):
        active = [d for d in debts if d["balance"] > 0.005]
        if not active:
            return {"months": month - 1, "total_interest": round(total_interest, 2), "payoff_order": schedule}
        for debt in active:
            interest = debt["balance"] * debt["apr"] / 12
            debt["balance"] += interest
            total_interest += interest
        available_extra = monthly_budget
        for debt in active:
            payment = min(debt["minimum_payment"], debt["balance"])
            debt["balance"] -= payment
            available_extra -= payment
            if debt["balance"] <= 0.005 and debt["name"] not in paid_names:
                schedule.append({"name": debt["name"], "paid_off_month": month})
                paid_names.add(debt["name"])
        active = [d for d in debts if d["balance"] > 0.005]
        while available_extra > 0.005 and active:
            if method == "avalanche":
                target = max(active, key=lambda d: (d["apr"], -d["balance"]))
            else:
                target = min(active, key=lambda d: (d["balance"], -d["apr"]))
            payment = min(available_extra, target["balance"])
            target["balance"] -= payment
            available_extra -= payment
            if target["balance"] <= 0.005 and target["name"] not in paid_names:
                schedule.append({"name": target["name"], "paid_off_month": month})
                paid_names.add(target["name"])
            active = [d for d in debts if d["balance"] > 0.005]
        for debt in debts:
            if debt["balance"] < 0.005:
                debt["balance"] = 0.0
    return {"months": None, "total_interest": round(total_interest, 2), "payoff_order": schedule, "warning": "Not repaid within simulation limit"}


def main():
    data = json.load(sys.stdin)
    extra = float(data.get("extra_monthly_payment", 0))
    debts = []
    for item in data["debts"]:
        debt = {
            "name": str(item["name"]),
            "balance": float(item["balance"]),
            "apr": float(item["apr"]),
            "minimum_payment": float(item["minimum_payment"]),
        }
        if debt["balance"] < 0 or debt["apr"] < 0 or debt["minimum_payment"] < 0:
            raise ValueError("Debt values must be non-negative")
        if debt["balance"] > 0 and debt["minimum_payment"] <= debt["balance"] * debt["apr"] / 12:
            raise ValueError(f"Minimum payment for {debt['name']} does not cover first-month interest")
        debts.append(debt)
    if extra < 0:
        raise ValueError("Extra payment must be non-negative")
    result = {
        "inputs": data,
        "avalanche": simulate(debts, extra, "avalanche"),
        "snowball": simulate(debts, extra, "snowball"),
        "limitations": "Assumes fixed APRs, monthly compounding, no fees, and constant minimum and extra payments.",
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()

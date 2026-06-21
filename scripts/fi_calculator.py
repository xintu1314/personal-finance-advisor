#!/usr/bin/env python3
"""Estimate financial-independence timelines. Reads JSON from stdin."""

import json
import sys


def months_to_target(initial, monthly, annual_real_return, target, max_years=100):
    balance = initial
    monthly_rate = (1 + annual_real_return) ** (1 / 12) - 1
    for month in range(max_years * 12 + 1):
        if balance >= target:
            return month, balance
        balance = balance * (1 + monthly_rate) + monthly
    return None, balance


def main():
    data = json.load(sys.stdin)
    annual_spending = float(data["annual_spending_today"])
    stable_income = float(data.get("annual_stable_income_in_fi", 0))
    initial = float(data.get("investable_assets", 0))
    monthly = float(data.get("monthly_contribution_today", 0))
    scenarios = data.get("scenarios", {"base": {"real_return": 0.03, "withdrawal_rate": 0.04}})
    if min(annual_spending, initial, monthly) < 0:
        raise ValueError("Spending, assets and contributions must be non-negative")
    required_portfolio_income = max(0, annual_spending - stable_income)
    results = {}
    for name, values in scenarios.items():
        withdrawal_rate = float(values["withdrawal_rate"])
        real_return = float(values["real_return"])
        if withdrawal_rate <= 0 or real_return <= -1:
            raise ValueError("Withdrawal rate must be positive and real return must exceed -100%")
        target = required_portfolio_income / withdrawal_rate
        months, ending = months_to_target(initial, monthly, real_return, target)
        results[name] = {
            "target_portfolio_today_money": round(target, 2),
            "months_to_target": months,
            "years_to_target": None if months is None else round(months / 12, 1),
            "projected_balance_today_money": round(ending, 2),
        }
    json.dump({"inputs": data, "results": results}, sys.stdout, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()


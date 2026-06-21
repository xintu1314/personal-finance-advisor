#!/usr/bin/env python3
"""Project wealth under multiple return scenarios. Reads JSON from stdin."""

import json
import math
import sys


def future_value(initial, monthly, annual_return, years):
    months = int(round(years * 12))
    rate = annual_return / 12
    if abs(rate) < 1e-12:
        return initial + monthly * months
    return initial * (1 + rate) ** months + monthly * ((1 + rate) ** months - 1) / rate


def main():
    data = json.load(sys.stdin)
    initial = float(data.get("initial_assets", 0))
    monthly = float(data.get("monthly_contribution", 0))
    years = float(data["years"])
    inflation = float(data.get("inflation_rate", 0))
    scenarios = data.get("scenarios", {"base": 0.05})
    if initial < 0 or monthly < 0 or years <= 0 or inflation <= -1:
        raise ValueError("Assets and contributions must be non-negative; years must be positive; inflation must exceed -100%")
    output = {"inputs": data, "results": {}}
    for name, annual_return in scenarios.items():
        nominal = future_value(initial, monthly, float(annual_return), years)
        real = nominal / ((1 + inflation) ** years)
        output["results"][name] = {
            "nominal_value": round(nominal, 2),
            "today_money_value": round(real, 2),
            "total_contributions": round(initial + monthly * years * 12, 2),
        }
    json.dump(output, sys.stdout, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()


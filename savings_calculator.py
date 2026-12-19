# savings_calculator.py
# Compare AWS compute pricing: On-Demand vs Savings Plan vs Spot.
# A FinOps tool to show a client how much a steady workload could save.

from instance_prices import total_hourly

# The right-sized, always-on baseline fleet (the 24/7 instances you keep)
BASELINE_TYPES = [
    "m5.2xlarge", "m5.2xlarge", "m5.2xlarge", "m5.2xlarge",   # ex-ERP (right-sized)
    "r5.2xlarge", "r5.2xlarge", "r5.xlarge",                  # analytics
    "c5.xlarge", "c5.xlarge", "m5.xlarge",                    # portal / queue / search
    "m5.xlarge", "m5.xlarge", "c5.large", "c5.large",         # web + services
    "m5.large", "t3.medium", "t3.large",                     # gateway / bastion / ci
]
ON_DEMAND_HOURLY, missing = total_hourly(BASELINE_TYPES)
if missing:
    print(f"⚠  missing prices for {missing} — add them to instance_prices.py\n")

INSTANCE_COUNT   = 1       # ON_DEMAND_HOURLY is already the whole-fleet total
HOURS_PER_MONTH  = 730     # 24/7 running = 730 hours/month

# --- STEP 2: Typical discounts off On-Demand (real-world ranges) ---
SAVINGS_PLAN_DISCOUNT = 0.35   # ~35% off: 1-yr, no-upfront Compute Savings Plan (conservative/flexible)
SPOT_DISCOUNT         = 0.70   # ~70% off for Spot (interruptible workloads only)

# --- STEP 3: Calculate the monthly cost of each model ---
on_demand_cost    = ON_DEMAND_HOURLY * INSTANCE_COUNT * HOURS_PER_MONTH
savings_plan_cost = on_demand_cost * (1 - SAVINGS_PLAN_DISCOUNT)
spot_cost         = on_demand_cost * (1 - SPOT_DISCOUNT)

# --- STEP 4: Print the comparison ---
print("=== AWS Compute Pricing Comparison (per month) ===\n")
print(f"  Workload: steady baseline @ ${ON_DEMAND_HOURLY:,.2f}/hr total, {HOURS_PER_MONTH} hrs/month\n")

print(f"  {'On-Demand':<14} ${on_demand_cost:>10,.2f}   baseline, no commitment")
print(f"  {'Savings Plan':<14} ${savings_plan_cost:>10,.2f}   saves ${on_demand_cost - savings_plan_cost:>8,.2f}/mo")
print(f"  {'Spot':<14} ${spot_cost:>10,.2f}   saves ${on_demand_cost - spot_cost:>8,.2f}/mo")

# --- STEP 5: The headline recommendation ---
annual_saving = (on_demand_cost - savings_plan_cost) * 12
print(f"\n  >>> Moving the steady baseline to a Savings Plan saves ~${annual_saving:,.2f}/year.")

# cost_explorer_pp.py — Popular Pipes
from collections import defaultdict
from connect_client import connect_from_env

# 1) connect to the CLIENT's account (session default region = ap-south-1)
session = connect_from_env()

# 2) build the ce client FROM the session — but PIN it to us-east-1
ce = session.client("ce", region_name="us-east-1")   # Cost Explorer only lives in us-east-1

# ---- everything below is EXACTLY your original tool, unchanged ----
response = ce.get_cost_and_usage(
    TimePeriod={"Start": "2026-04-01", "End": "2026-09-30"},
    Granularity="MONTHLY",
    Metrics=["UnblendedCost"],
    GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
)

costs = defaultdict(float)
for month in response["ResultsByTime"]:
    for group in month["Groups"]:
        service = group["Keys"][0]
        amount  = float(group["Metrics"]["UnblendedCost"]["Amount"])
        costs[service] += amount

top = sorted(costs.items(), key=lambda x: -x[1])[:10]
print("=== Spend by service (live from AWS) ===\n")
if not top:
    print("  No cost data found (account has near-zero spend).")
else:
    for service, total in top:
        print(f"  {service:40} ${total:,.2f}")
    print(f"\n  Total: ${sum(costs.values()):,.2f}")                  # + us-east-1 copy for IAM/global events
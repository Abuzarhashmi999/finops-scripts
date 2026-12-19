# instance_prices.py
# Shared helper: On-Demand price ($/hour) for an EC2 instance type.
# Other tools import this to quote EXACT dollars instead of "~50%".
# Start simple with a local price map; later swap hourly()'s insides
# for the AWS Pricing API — callers never change.

# On-Demand Linux $/hr, ap-south-1 (Mumbai). APPROXIMATE — update from
# the AWS pricing page. Add new types as you meet them.
PRICES = {
    "t3.micro": 0.0104, "t3.small": 0.0208, "t3.medium": 0.0416,
    "t3.large": 0.0832, "t3.xlarge": 0.1664,
    "m5.large": 0.118, "m5.xlarge": 0.236, "m5.2xlarge": 0.472, "m5.4xlarge": 0.944,
    "c5.large": 0.104, "c5.xlarge": 0.208, "c5.2xlarge": 0.416, "c5.4xlarge": 0.832,
    "r5.large": 0.152, "r5.xlarge": 0.304, "r5.2xlarge": 0.608, "r5.4xlarge": 1.216,
}

def hourly(instance_type):
    """On-Demand $/hr for a type, or None if we don't have it."""
    return PRICES.get(instance_type)

def monthly(instance_type, hours=730):
    """On-Demand $/month (730 hrs = running 24/7). None if unknown."""
    rate = hourly(instance_type)
    return rate * hours if rate is not None else None

def total_hourly(instance_types):
    """Sum $/hr across a list of types. Returns (total, [unknown types])
    so you can see what prices are missing. Feeds savings_calculator."""
    total, unknown = 0.0, []
    for it in instance_types:
        rate = hourly(it)
        (unknown.append(it) if rate is None else None)
        if rate is not None:
            total += rate
    return total, unknown


# --- Demo: run directly to test ---
if __name__ == "__main__":
    print(f"m5.4xlarge: ${hourly('m5.4xlarge')}/hr  →  ${monthly('m5.4xlarge'):,.0f}/mo")
    print(f"unknown type returns: {hourly('zz.huge')}")   # None
    total, missing = total_hourly(["m5.2xlarge", "r5.xlarge", "zz.huge"])
    print(f"fleet total: ${total:.3f}/hr   missing prices: {missing}")
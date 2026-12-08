# unit_economics.py
# Turn a total cloud bill into cost-PER-CUSTOMER (true unit economics).
# "Our bill is $X" is vanity. "It costs $Y to serve one customer" is actionable.
# Plug in the client's real numbers: total cost + customers + what they charge.

# --- STEP 1: The inputs (get these from the client) ---
TOTAL_MONTHLY_COST = 12000.00   # total AWS cost for the month (USD)  <- from your Cost Explorer pull
NUM_CUSTOMERS      = 4000       # active paying customers that month   <- the client gives you this
PRICE_PER_CUSTOMER = 5.00       # what the client charges each customer / month (USD)

# --- STEP 2: The core unit metric ---
cost_per_customer = TOTAL_MONTHLY_COST / NUM_CUSTOMERS

# --- STEP 3: The profitability check ---
margin_per_customer = PRICE_PER_CUSTOMER - cost_per_customer
margin_percent      = (margin_per_customer / PRICE_PER_CUSTOMER) * 100

# --- STEP 4: Report ---
print("=== Unit Economics ===\n")
print(f"  Total monthly cloud cost  : ${TOTAL_MONTHLY_COST:,.2f}")
print(f"  Active customers          : {NUM_CUSTOMERS:,}")
print(f"  Price charged per customer: ${PRICE_PER_CUSTOMER:,.2f}\n")

print(f"  >>> Cloud cost PER customer : ${cost_per_customer:,.2f}/month")
print(f"  >>> Margin per customer     : ${margin_per_customer:,.2f}  ({margin_percent:.0f}% of price)")

# --- STEP 5: The verdict ---
if margin_per_customer > 0:
    print(f"\n  Profitable: each customer nets ${margin_per_customer:,.2f}/month after cloud cost.")
else:
    print(f"\n  WARNING: losing ${abs(margin_per_customer):,.2f} per customer — cloud cost exceeds price!")
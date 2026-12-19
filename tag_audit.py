# tag_audit.py
# Audit tag compliance: find EC2 instances missing required tags.
# Untagged resources = "mystery spend" you can't attribute to a team/project.
# Read-only: reports only, changes nothing.

from connect_client import connect_from_env

# Connect to the CLIENT's account (session default region = ap-south-1)
session = connect_from_env()


ec2 = session.client("ec2")

# --- Tags every resource SHOULD have (tune per client's tagging policy) ---
REQUIRED_TAGS = ["Environment", "Team", "Project", "Owner"]

reservations = ec2.describe_instances(
    Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
)["Reservations"]

print(f"=== Tag compliance check (required: {', '.join(REQUIRED_TAGS)}) ===\n")

total = 0
fully_tagged = 0

for res in reservations:
    for inst in res["Instances"]:
        total += 1
        iid = inst["InstanceId"]

        # Turn the instance's list of tags into a SET of just the keys present
        present = {t["Key"] for t in inst.get("Tags", [])}

        # Which required tags are missing?
        missing = [tag for tag in REQUIRED_TAGS if tag not in present]

        if missing:
            print(f"  {iid}: MISSING {', '.join(missing)}")
        else:
            fully_tagged += 1
            print(f"  {iid}: fully tagged")

# --- Coverage summary ---
if total == 0:
    print("  No running instances found.")
else:
    pct = fully_tagged / total * 100
    print(f"\n  {fully_tagged}/{total} instances fully tagged  ({pct:.0f}% compliant)")
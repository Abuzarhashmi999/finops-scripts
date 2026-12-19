from connect_client import connect_from_env

# Connect to the CLIENT's account (session default region = ap-south-1)
session = connect_from_env()

# connect to EC2 in your region
ec2=session.client("ec2")

# Ask AWS to list your instances
response= ec2.describe_instances()

print("=== Your EC2 Instances ===")
found = False
for reservation in response["Reservations"]:
    for instance in reservation["Instances"]:
        found = True
        iid = instance["InstanceId"]
        itype = instance["InstanceType"]
        state = instance["State"]["Name"]
        print(f"  {iid} | {itype} | {state}")

if not found:
    print("  No instances found (or all terminated).")

# Now list your S3 buckets
s3 = session.client("s3")
print("\n=== Your S3 Buckets ===")
buckets = s3.list_buckets()["Buckets"]
if buckets:
    for b in buckets:
        print(f"  {b['Name']}")
else:
    print("  No buckets found.")
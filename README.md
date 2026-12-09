# finops-scripts

A toolkit of **read-only** Python scripts for AWS **cost optimization (FinOps)** and **security** auditing. Every script only *reads and reports* — it finds and recommends, and never creates, changes, or deletes anything. Built with `boto3`.

Designed to run against any account via secure cross-account read-only access (`connect_client.py`).

## Cost — find the money
- **`cost_explorer.py`** — pulls live spend grouped by AWS service (where the money goes).
- **`list_resources.py`** — inventories live EC2 instances and S3 buckets.
- **`billing_analysis.py`** — reads an exported billing CSV and ranks the top spenders.
- **`find_idle_ec2.py`** — flags running EC2 instances with low average CPU (likely idle → stop/terminate).
- **`find_orphaned_ebs.py`** — finds unattached EBS volumes still billing and estimates monthly waste.
- **`rightsize_ec2.py`** — flags oversized instances (low avg + safe max CPU) and recommends a smaller size.

## Savings — model the fix
- **`savings_calculator.py`** — compares On-Demand vs Savings Plan vs Spot pricing and the annual saving.
- **`unit_economics.py`** — turns a total cloud bill into **cost per customer** + margin/profitability.

## Governance & security
- **`tag_audit.py`** — scans for resources missing required tags and reports a tag-compliance %.
- **`security_audit.py`** — flags IAM users without MFA, access keys past 90 days, and public S3 buckets.
- - **audit_trail.py** — Reads CloudTrail to show "who did what, when" (who launched/deleted/changed resources). Governance & accountability.

## Access
- **`connect_client.py`** — connects to a client's account with temporary, read-only credentials via STS `assume_role` (no keys stored). Every other tool runs against the returned session.

## Reference
- **`finops_examples.py`** — a library of read-only audit snippets.

## How to run
1. Python 3 with boto3 installed (`pip install boto3`).
2. AWS credentials configured (`aws configure`) with read access — or a client Role ARN for `connect_client.py`.
3. Run any tool, e.g. `python find_idle_ec2.py`.

> ⚠️ All scripts are strictly read-only. They report findings for a human to review and act on.

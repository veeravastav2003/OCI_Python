# Cloud Guard score and problem report

[`cloudGuard_score_and_recommendations.py`](./cloudGuard_score_and_recommendations.py) reads Cloud Guard problems accessible from the configured tenancy, fetches each problem's additional details, and requests security scores. It writes `<profile>_Cloud_Guard_Score_and_Recommendations.xlsx` with `Cloud Guard Recommendations` and `Cloud Guard Score` worksheets.

## Setup and run

Install the common packages from the [repository setup guide](../README.md). Set the `profiles` list in the script to one or more sections from `%USERPROFILE%\.oci\config`, then run it from the repository root:

```powershell
python .\CloudGuard\cloudGuard_score_and_recommendations.py
```

The script queries problems in the tenancy subtree at `ACCESSIBLE` access level. Review the output path and selected profiles before running.

## IAM access

Use a read-only identity with access to Cloud Guard findings and compartment metadata. A starting policy is:

```text
Allow group <cloud-guard-report-readers> to inspect compartments in tenancy
Allow group <cloud-guard-report-readers> to read cloud-guard-family in tenancy
```

Scope access to the required compartments where possible and confirm the exact permissions for security-score requests in your tenancy. The workbook can contain finding details and resource names; protect it accordingly.

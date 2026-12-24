# Classic IAM and Identity Domains

[`iam_with_and_without_domains.py`](./iam_with_and_without_domains.py) is an interactive example for OCI identity administration. It distinguishes classic IAM users/groups from Identity Domain operations and uses OCI SDK profile configuration to connect to the selected tenancy.

## Setup

Install the common dependencies from the [repository setup guide](../README.md), configure `%USERPROFILE%\.oci\config`, and review the profile-selection prompts and operation menu before running:

```powershell
python .\iam\iam_with_and_without_domains.py
```

The script performs administrative operations. Use a test tenancy first and verify the selected profile, identity type, target user/group, and requested operation.

## Permissions

For classic IAM, grant only the user/group permissions needed by the operation. Example starting statements:

```text
Allow group <identity-operators> to read users in tenancy
Allow group <identity-operators> to read groups in tenancy
Allow group <identity-operators> to manage users in tenancy
Allow group <identity-operators> to manage groups in tenancy
```

Identity Domain API access additionally depends on the appropriate domain-level administrator role. Classic IAM tenancy policies do not by themselves grant Identity Domain SCIM access. See the [user automation guide](../user/README.md) for additional operational cautions.

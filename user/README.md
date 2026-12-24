# Identity and user automation

These scripts cover classic IAM users/groups and Identity Domain users/groups. Reporting scripts write local workbooks; interactive scripts can create or delete users/groups, change memberships, or reset MFA factors.

## Before running

1. Configure the target profile in `%USERPROFILE%\.oci\config`.
2. For scripts with an empty `profile_name` or `profiles` placeholder, enter the intended section name from that config. Interactive profile selectors read profiles from the standard `~/.oci/config` path.
3. Check the target tenancy and domain, and test administrative operations in a non-production environment.
4. Use a dedicated identity with only the permissions required for the selected operation.

Reports may contain personal information, membership, MFA state, and login timestamps. Protect generated workbooks accordingly.

## Script guide

| Script | Purpose |
| --- | --- |
| [`group_user_details.py`](./group_user_details.py) | Exports Identity Domain group membership and associated policy information; filters email/username values to the hard-coded `@cloud4c.com` suffix. |
| [`group_user_mfa.py`](./group_user_mfa.py) | Exports group membership and MFA-device status for profiles in its `profiles` list; also filters to `@cloud4c.com`. |
| [`user_last_successfull.py`](./user_last_successfull.py) | Exports group membership and last successful login information. |
| [`user.py`](./user.py) | Interactive classic IAM user creation/deletion and group assignment. Its multi-tenancy branch is unfinished; use the single-profile flow. |
| [`user_activity_all.py`](./user_activity_all.py) | Interactive Identity Domain user/group creation/deletion and MFA-factor reset. |
| [`user_config_with_and_without_identity_domains.py`](./user_config_with_and_without_identity_domains.py) | Interactive menu for classic IAM or Identity Domain user/group operations. |

## IAM access

Classic IAM policy statements and Identity Domain administrator roles are distinct. Example tenancy policies for classic IAM user/group administration:

```text
Allow group <identity-operators> to read users in tenancy
Allow group <identity-operators> to read groups in tenancy
Allow group <identity-operators> to manage users in tenancy
Allow group <identity-operators> to manage groups in tenancy
```

Grant `manage` only to operators who need to create/delete identities or alter memberships. Reporting scripts should use read-only permissions; `group_user_details.py` also reads policies.

Identity Domain API calls additionally require a suitable Identity Domain role assigned to the calling identity. A tenancy policy alone may not grant SCIM access or factor-reset capability. Confirm the required domain role and API permissions with your Identity Domain configuration before running administrative scripts.

## Operational cautions

- User and group deletion is destructive. Verify the selected identity and affected memberships first.
- MFA-factor reset can interrupt a user's sign-in. Confirm the user and follow your organization's approval process.
- Some scripts assume the first email or MFA device is present and limit some directory listings. Validate results for large domains and users without those attributes.
- The `@cloud4c.com` reporting filter is fixed in two reports. Review the scripts if another population is intended.

# OCI Python Automation

This repository contains independent Python scripts and OCI Functions for inventory, reporting, identity administration, and resource automation in Oracle Cloud Infrastructure (OCI). The scripts are not a single command-line application: profile selection, inputs, output files, and permissions vary by script. Review the linked README and the script itself before running it.

## Repository guide

| Area | What it does |
| --- | --- |
| [Inventory](./Inventory/README.md) | Exports compute and VNIC details, databases, load balancers, OKE clusters, network configuration, and backup information. |
| [Orphan resources](./Orphan_Resources/Read_Me.md) | Finds unattached volumes, load balancers without backends, and available public IPs across regions. |
| [Compute provisioning](./compute_instance/README.md) | Creates compute instances from an Excel workbook. |
| [Classic IAM and Identity Domains](./iam/README.md) | Demonstrates identity operations for classic IAM and Identity Domains. |
| [User and group tools](./user/README.md) | Reports on and administers users, groups, and MFA. |
| [Volume backup utilities](./volumes/list_backups/README.md) | Lists backups, estimates usage cost, and includes a destructive old-backup cleanup script. |
| [Cost analysis](./cost-analysis/README.md) | Queries OCI usage and documents the optional email helper. |
| [Public IP / Cloud Guard mapping](./list_pub_ip/README.md) | Correlates public IPs with Cloud Guard findings. |
| [Announcements](./announcements/README.md) | Reports OCI announcements and scheduled instance maintenance events. |
| [Cloud Guard](./CloudGuard/README.md) | Exports accessible Cloud Guard problems and security scores. |
| [Vulnerability Scanning Service](./VSS/README.md) | Collects host-agent vulnerability scan findings for a selected compartment. |
| [VCN utilities](./vcn/README.md) | Lists public IPs and includes an interactive VCN-creation example. |
| [OCI ICMP alerts](./OCI_ICMP_Alerts_Python/) | OCI Function that looks up an instance's private IP and publishes an alert to OCI Notifications. |
| [OIC start/stop](./OIC_auto_start_and_stop/) | OCI Function that starts or stops Oracle Integration instances. |

## Setup for local scripts

1. Install Python. The Functions projects specify Python 3.11 in their `func.yaml`; use the OCI Functions deployment workflow for those projects.
2. Install the common local-script dependencies:

   ```powershell
   python -m pip install oci pandas openpyxl
   ```

   Some scripts use only a subset. Each Function installs its dependencies from its own `requirements.txt`.
3. Configure the OCI Python SDK at `%USERPROFILE%\.oci\config` with the profiles, API signing key, fingerprint, tenancy OCID, and region required for your environment. Keep private keys and credentials out of the repository.
4. Many scripts have an empty `profile_name` or `profiles` placeholder in the source. Set it to a profile section from the config file before running. Other scripts call `oci.config.from_file()` and use `DEFAULT`; a few prompt for input. Do not assume profile selection is consistent across folders.
5. Run local scripts from the repository root unless the folder README says otherwise. For example:

   ```powershell
   python .\Inventory\list_compute_instances.py
   ```

   Excel reports are generally written to the current working directory or next to the script; check the script's output path before running.

## IAM permissions

Use the narrowest policies needed for the specific script and scope them to the required compartments whenever possible. These are starting examples, not a complete permission set for every script:

```text
Allow group <oci-python-readers> to inspect compartments in tenancy
Allow group <oci-python-readers> to read instance-family in tenancy
Allow group <oci-python-readers> to read virtual-network-family in tenancy
Allow group <oci-python-readers> to read volume-family in tenancy
Allow group <oci-python-readers> to read load-balancers in tenancy
Allow group <oci-python-readers> to read database-family in tenancy
Allow group <oci-python-readers> to read cluster-family in tenancy
Allow group <oci-python-readers> to read usage-reports in tenancy
Allow group <oci-python-readers> to read cloud-guard-family in tenancy
```

Only add the statements for services the selected script uses, and verify the resource types and scopes against OCI IAM documentation for your tenancy. The examples above are read-only. Compute creation, identity administration, and backup deletion require additional write permissions; do not grant those permissions to an inventory/reporting identity. The [identity guide](./user/README.md), [compute guide](./compute_instance/README.md), and [backup guide](./volumes/list_backups/README.md) describe the relevant operational distinctions.

OCI Functions use resource principals rather than a local API-key profile. Configure a dynamic group for the deployed function and grant it only the service permissions needed by that function. The ICMP function currently has a Notifications topic OCID directly in its source; replace it for your environment before deployment.

Classic IAM policy access and Identity Domain administrator roles are distinct. A tenancy policy alone may not authorize Identity Domain SCIM operations or MFA-factor changes; see the [identity guide](./user/README.md).

## Safety and generated files

- User/group administration, instance provisioning, and backup cleanup can make irreversible or costly changes. Review inputs, profile, region, compartment, and target resources; test in a non-production tenancy first.
- Reports may include user data, resource OCIDs, IP addresses, or cost data. Protect generated files according to your organization's policies.
- The repository `.gitignore` excludes local response/test data, JSON and PNG files, and the `alarms/`, `CompartmentLZ/`, and `sn/` directories. Those excluded source directories were intentionally not copied into this clone.

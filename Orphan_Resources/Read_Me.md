# Orphan resource inventory

[`orphanResources.py`](./orphanResources.py) scans subscribed regions and active compartments for unattached block and boot volumes, load balancers without backend sets/backends, and available reserved or ephemeral public IPs. It writes `Orphan_Resources.xlsx` in the current working directory with one worksheet per resource type. The script makes read-only OCI calls; it does not delete resources.

## Setup and run

Install the common dependencies from the [repository setup guide](../README.md), configure the OCI SDK `DEFAULT` profile, and run from the repository root:

```powershell
python .\Orphan_Resources\orphanResources.py
```

The script discovers the tenancy from the selected profile and switches regions while scanning. Verify the configured profile and region before running. The IP scan is limited to active child compartments in the current implementation.

## IAM access

Use a read-only identity with access to the resource types being inventoried. Starting policy examples:

```text
Allow group <orphan-resource-readers> to inspect compartments in tenancy
Allow group <orphan-resource-readers> to read volume-family in tenancy
Allow group <orphan-resource-readers> to read instance-family in tenancy
Allow group <orphan-resource-readers> to read virtual-network-family in tenancy
Allow group <orphan-resource-readers> to read load-balancers in tenancy
```

Scope the policies to the required compartments where possible. Confirm the required service permissions for listing resources and their attachments in your tenancy.

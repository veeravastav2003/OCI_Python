# OCI inventory scripts

These scripts make read-only OCI API calls and export inventory or configuration details. They are separate entry points; profile selection, region coverage, and output filenames differ between scripts. Review each script before running it.

## Script guide

| Script | Purpose |
| --- | --- |
| [`list_compute_instances.py`](./list_compute_instances.py) | Inventories instances across subscribed regions, including attached VNICs, private/public IPs, subnets, and IPv6 addresses. Writes `Compute_Instances_Inventory.xlsx` beside the script. Uses the `DEFAULT` OCI profile. |
| [`list_dbs.py`](./list_dbs.py) | Exports database information to `Databases_info_OHB.xlsx`. Set the profile placeholder in the script. |
| [`list_vcns.py`](./list_vcns.py) | Exports VCN information for the profiles in its `profiles` list. |
| [`list_sn_vcns.py`](./list_sn_vcns.py) | Exports VCN and subnet details. |
| [`list_route_rules_vcn.py`](./list_route_rules_vcn.py) | Exports VCN route rules and gateway target information. |
| [`list_lbs.py`](./list_lbs.py) | Exports load-balancer details. |
| [`lbs_having_wafs_or_not.py`](./lbs_having_wafs_or_not.py) | Reports load balancers and whether WAF protection is associated. |
| [`list_oke_clusters.py`](./list_oke_clusters.py) | Exports OKE cluster and endpoint information. |
| [`list_backups_assignments_for_volumes.py`](./list_backups_assignments_for_volumes.py) | Reports block-volume backup policy and file-system snapshot policy assignments. |
| [`list_manual_bkps.py`](./list_manual_bkps.py) | Exports manual backup details and usage-cost information. |

Some of the older scripts use a profile placeholder or fixed profile list. The compute/VNIC inventory uses the `DEFAULT` profile and scans subscribed regions; other scripts may use only the configured region. Check the source for exact scope and output filename.

## Setup and run

Install the common dependencies from the [repository setup guide](../README.md), configure the OCI SDK profile, and run a script from the repository root. For example:

```powershell
python .\Inventory\list_compute_instances.py
```

For the compute/VNIC inventory, a starting read-only policy is:

```text
Allow group <inventory-readers> to inspect compartments in tenancy
Allow group <inventory-readers> to read instance-family in tenancy
Allow group <inventory-readers> to read virtual-network-family in tenancy
```

Add only the service permissions needed by the selected inventory, such as `read database-family`, `read volume-family`, `read load-balancers`, or `read cluster-family`. The manual-backup cost report also needs usage-report access. Scope policies to the required compartments and validate service-specific authorization requirements before use.

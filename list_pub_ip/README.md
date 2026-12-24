# Public IP and Cloud Guard mapping

[`list_pub_ip.py`](./list_pub_ip.py) discovers public IP assignments on eligible subnets in the tenancy selected by the OCI SDK's `DEFAULT` profile, then compares those addresses with Cloud Guard findings whose detector-rule ID contains `PUBLIC_IP`. It prints the discovered addresses and the resulting `(IP, resource name, resource type)` matches; it does not create an output file or change OCI resources.

Unlike the network provisioning examples, this script does not embed tenancy or compartment OCIDs. It reads the tenancy from the local OCI config and enumerates the root and active child compartments. It only queries the region configured in the `DEFAULT` profile; it does not iterate across subscribed regions.

## Setup and run

Install the `oci` Python SDK and configure the default profile in `%USERPROFILE%\.oci\config` as described in the [repository setup guide](../README.md). Run from the repository root:

```powershell
python .\list_pub_ip\list_pub_ip.py
```

To use a different profile or region, change the `oci.config.from_file()` call to select the desired profile, or update the `DEFAULT` profile's region in the OCI config.

## IAM access

This is a read-only inventory. A starting policy set is:

```text
Allow group <public-ip-auditors> to inspect compartments in tenancy
Allow group <public-ip-auditors> to read virtual-network-family in tenancy
Allow group <public-ip-auditors> to read cloud-guard-family in tenancy
```

Scope the policies to the required compartments when possible and confirm service-specific permissions in the OCI IAM policy reference.

## Result interpretation

The Cloud Guard correlation is best-effort: it searches text in each finding's `additional_details` for an address. Review both printed lists and validate any proposed resource association before using it operationally. The script's current matching path also treats missing/unexpected finding details as a match, so the matched output can contain false positives.

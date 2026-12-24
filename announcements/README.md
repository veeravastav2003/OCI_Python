# OCI announcements and maintenance reports

This folder contains two read-only reports:

- [`announcements.py`](./announcements.py) lists announcements for the tenancy and active compartments, fetches full announcement details, and writes `<profile>_Announcements.xlsx`. The workbook has a root-compartment sheet and a sheet for each active compartment.
- [`list_instance_maintenances.py`](./list_instance_maintenances.py) lists scheduled instance maintenance events for active compartments and adds instance name and first-VNIC private/public IP details. It writes `maintenance_info_<profile>_new.xlsx`.

## Setup and run

Install the common packages from the [repository setup guide](../README.md). Both scripts have a profile placeholder near the top; set it to a section in `%USERPROFILE%\.oci\config` before running. Run from the repository root:

```powershell
python .\announcements\announcements.py
python .\announcements\list_instance_maintenances.py
```

## IAM access

The announcements report needs access to announcements and compartment metadata. The maintenance report also reads instance and VNIC details. Starting policy examples:

```text
Allow group <report-readers> to read announcements in tenancy
Allow group <report-readers> to inspect compartments in tenancy
Allow group <report-readers> to read instance-family in tenancy
Allow group <report-readers> to read virtual-network-family in tenancy
```

Grant only statements required by the selected report, scope them to the smallest practical compartments, and verify resource types against the OCI IAM policy reference.

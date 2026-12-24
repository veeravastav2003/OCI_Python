# Volume backup utilities

These scripts enumerate manual block-volume and boot-volume backups; one utility also deletes older backups and one requests usage cost. The scripts use the tenancy from their selected OCI config profile and write Excel files to the current working directory.

## Scripts

- [`list_backups.py`](./list_backups.py) exports manual backups for profiles entered in its `profiles` list to `Backup_Data.xlsx`.
- [`list_backups_with_cost.py`](./list_backups_with_cost.py) exports backup details and usage cost for profiles entered in its `profiles` list to `Backup_Updated_Data.xlsx`. Its usage window is fixed to June 16–17, 2025; update the dates before using the cost values.
- [`delete_backups_oci_team.py`](./delete_backups_oci_team.py) deletes manual boot and block-volume backups older than 157 days, then reports the remaining manual backups in `Backup_Data.xlsx`. Its profile list currently uses `DEFAULT`.

## Setup and permissions

Install `oci` and `openpyxl` as described in the [repository setup guide](../../README.md). Set the empty profile placeholder in the inventory scripts to an OCI config profile; the deletion script uses `DEFAULT`. Run from the repository root, for example:

```powershell
python .\volumes\list_backups\list_backups.py
```

For read-only inventory, grant the required block-storage read access in the target compartment(s). A starting policy is:

```text
Allow group <backup-report-readers> to read volume-family in tenancy
```

The cost report additionally needs usage-report access; see the [cost analysis notes](../../cost-analysis/README.md).

## Important: deletion is immediate

`delete_backups_oci_team.py` calls OCI delete APIs as soon as it encounters a manual backup older than 157 days. It has no dry-run or confirmation prompt. Do not run it until you have:

1. Reviewed the configured profile and compartment scope.
2. Confirmed the retention threshold with backup owners and policy.
3. Exported or otherwise verified a backup inventory.
4. Tested the behavior in a non-production tenancy.

The cleanup operation requires write access, for example `manage volume-family` in the intended scope. Do not grant that permission to a reporting identity.

# Vulnerability Scanning Service report

[`vss.py`](./vss.py) lists host-agent scan results for one compartment, looks up the corresponding compute instance names, fetches each scan result, and writes `vss_scan_results.xlsx`. The workbook contains a summary and per-instance scan/problem worksheets. If the workbook already exists, the script appends new worksheets rather than replacing the file.

## Setup and run

Install the common packages from the [repository setup guide](../README.md). Configure the OCI SDK `DEFAULT` profile in `%USERPROFILE%\.oci\config` and replace the empty `cmp_id` value in the script with the compartment OCID to scan. Then run from the repository root:

```powershell
python .\VSS\vss.py
```

The script scans only the configured compartment; it does not recursively enumerate child compartments.

## IAM access

The report reads vulnerability-scan results and compute instance details. A starting policy pattern is:

```text
Allow group <vulnerability-report-readers> to read vulnerability-scanning-family in compartment <target-compartment>
Allow group <vulnerability-report-readers> to read instance-family in compartment <target-compartment>
```

Verify the exact service resource types and scopes against OCI IAM documentation. Vulnerability findings may contain sensitive host and software details; protect the workbook and avoid sharing it publicly.

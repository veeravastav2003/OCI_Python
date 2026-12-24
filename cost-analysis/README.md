# Cost analysis

[`cost-analysis.py`](./cost-analysis.py) queries OCI Usage for an approximately 30-day window ending at midnight today. It groups cost data by service, region, and compartment, adds totals by currency, and also requests subscription/service information. The tenancy comes from the OCI config profile; set the currently empty `profile_name` placeholder before running.

## Setup and run

Install the common dependencies from the [repository setup guide](../README.md), set `profile_name` in the script to a section from `%USERPROFILE%\.oci\config`, and run from the repository root:

```powershell
python ".\cost-analysis\cost-analysis.py"
```

The current entry point calls `cost_calculation(config)` but discards its return value. It does not save the report or send email. The `email_delivery()` helper can send an Excel attachment if called with the returned rows and configured SMTP settings.

## SMTP helper configuration

`email_delivery()` reads these environment variables:

| Variable           | Required | Purpose                                    |
| ------------------ | -------- | ------------------------------------------ |
| `SMTP_SENDER`      | Yes      | Approved sender email address.             |
| `SMTP_RECIPIENT`   | Yes      | Recipient address.                         |
| `SMTP_USERNAME`    | Yes      | OCI Email Delivery SMTP username.          |
| `SMTP_PASSWORD`    | Yes      | OCI Email Delivery SMTP credential.        |
| `SMTP_HOST`        | Yes      | Regional OCI Email Delivery SMTP endpoint. |
| `SMTP_SENDER_NAME` | No       | Display name; defaults to `SMTP_SENDER`.   |
| `SMTP_PORT`        | No       | SMTP port; defaults to `587`.              |

Set values only in the process/environment used to run the script; do not add credentials to source files or commit local environment files. `SMTP_PASSWORD` is an SMTP credential, not the OCI API signing key. Configure an approved sender and SMTP credentials in OCI Email Delivery before use.

The SMTP credential that was previously embedded in the script must be rotated if it was ever shared or committed. Removing it from the current working file does not remove copies from Git history, old backups, or prior distributions.

## OCI access

The OCI SDK profile needs permission to query tenancy usage/cost. A starting policy example is:

```text
Allow group <cost-report-readers> to read usage-reports in tenancy
```

The subscription queries may require additional OneSubscription access, depending on the tenancy's service configuration. Grant only the required read access and validate the final statements against OCI's authorization reference. SMTP authentication is separate from the OCI API policy.

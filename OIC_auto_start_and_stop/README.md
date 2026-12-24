# Oracle Integration start/stop Function

This OCI Function is intended to use a resource principal to inspect Oracle Integration instances and start or stop them. It reads `action` (`START` or `STOP`) and an `oic_ocids` list from a JSON payload:

```json
{
  "action": "STOP",
  "oic_ocids": ["<integration-instance-ocid>"]
}
```

The intended flow is to check each instance's lifecycle state, request a start/stop only when the instance is in the matching state, and return a `message` array with one result per OCID.

## Current code limitation

The current handler calls `oic_auto_start_and_stop(oic_ocid, vs_ocid, action)`, but `vs_ocid` is not defined and the function accepts only `(oic_ocid, action)`. The exception is logged, after which the handler references `results` even though it may not have been initialized. As written, normal payload processing fails rather than returning the documented result. The helper functions also catch OCI exceptions and may return fallback/empty results. Resolve and test these code paths before deploying or relying on this function.

## Configuration and deployment

The function uses a resource principal, not a local OCI config profile. Review `func.yaml`, deploy it to an OCI Functions application with the required networking, and configure a dynamic group for the function. The project dependencies are listed in `requirements.txt`.

```powershell
fn deploy --app <functions-application>
```

## IAM starting point

Starting or stopping an Integration instance requires write access. Grant only the needed permissions in the compartment(s) containing the intended instances:

```text
Allow dynamic-group <function-dynamic-group> to manage integration-instance-family in compartment <target-compartment>
```

Validate the service resource type and required permissions against OCI IAM documentation. Restrict which callers can invoke the HTTP trigger; starting or stopping an Integration instance changes service availability and can affect cost.

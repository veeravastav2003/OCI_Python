# OCI ICMP alert Function

This OCI Function processes an alert event and publishes a notification. It reads the instance OCID from `body[0].oracle.instanceid`, looks up the instance's first private IP through its VNICs, adds that IP to the event, and publishes the updated event to OCI Notifications. The alert source is read from `body[0].source`.

An external log/monitoring rule and Connector Hub can provide the HTTP-triggered function with reboot-alert events. The function itself does not monitor VM logs.

## Configuration and deployment

The function uses a resource principal; it does not use a local API-key profile. Before deploying:

1. Review `func.yaml` and deploy the function in an OCI Functions application with the required networking.
2. Replace the `topic_id` value in [`func.py`](./func.py) with the Notifications topic OCID for the target environment. The checked-in OCID is environment-specific.
3. Configure a dynamic group for the function and grant only the needed permissions.
4. Deploy using the OCI Functions tooling for your application, for example:

   ```powershell
   fn deploy --app <functions-application>
   ```

The function's `requirements.txt` installs the OCI SDK and FDK.

## IAM starting point

The function reads instance and VNIC information and publishes to a Notifications topic. A starting policy pattern is:

```text
Allow dynamic-group <function-dynamic-group> to read instance-family in compartment <target-compartment>
Allow dynamic-group <function-dynamic-group> to read virtual-network-family in compartment <target-compartment>
Allow dynamic-group <function-dynamic-group> to use ons-topics in compartment <topic-compartment>
```

Adjust compartments to match the instance and topic locations, and verify resource types and permissions against OCI IAM documentation. Do not reuse a user API-key policy for the function's resource principal.

## Input and output

The HTTP-triggered function expects an array whose first item contains `oracle.instanceid` and `source`. It publishes that first item after adding an `ip` property, then returns `{"response":"email-sent"}` as an acknowledgement; the function publishes to Notifications rather than sending email directly. Validate the payload and configured topic with a non-production function before connecting a production alert source.

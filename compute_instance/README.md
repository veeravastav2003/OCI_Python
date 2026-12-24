# Compute instance creation

[`createComputeInstance.py`](./createComputeInstance.py) creates OCI instances from an Excel workbook. It reads the `Compute_Instance_Details` worksheet, starts a worker thread for each populated row, looks up compartments, subnet, availability domain, and image, then launches the instance and waits for it to reach `RUNNING`. It supports Windows and Linux images and can optionally create and attach a block volume.

## Setup and run

1. Install the common dependencies from the [repository setup guide](../README.md).
2. Configure the OCI SDK `DEFAULT` profile in `%USERPROFILE%\.oci\config`; this script calls `oci.config.from_file()` without a profile name.
3. Prepare an input workbook using the `Compute_Instance_Details` sheet in [`Compute_Instance_Creation.xlsx`](./Compute_Instance_Creation.xlsx). Review the workbook's columns and the script's row mapping before use; each populated row may create billable resources. The checked-in workbook contains example values, including a sample private IP and local SSH-key path—replace them with values for your environment.
4. From the repository root, run:

   ```powershell
   python .\compute_instance\createComputeInstance.py
   ```

5. Enter the workbook path when prompted. The script uses the public SSH key path from the workbook for Linux instances.

## IAM permissions and safety

Instance creation requires write access, not just inventory permissions. A starting policy for an operator group may include:

```text
Allow group <compute-operators> to manage instance-family in compartment <target-compartment>
Allow group <compute-operators> to use virtual-network-family in compartment <network-compartment>
Allow group <compute-operators> to manage volume-family in compartment <target-compartment>
Allow group <compute-operators> to inspect compartments in tenancy
```

The precise permissions depend on where the image, subnet, instance, and optional block volume are located. Check the policy reference for any additional image or networking permissions required by your configuration.

This script launches real resources and has no dry-run mode. Validate the workbook, region, profile, compartment names, image, shape, IP settings, and licensing values before running. Test in a non-production tenancy first.

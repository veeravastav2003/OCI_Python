# VCN utilities

This folder contains two independent scripts:

- [`list_public_ips.py`](./list_public_ips.py) lists public IP information using the `DEFAULT` OCI config profile.
- [`demo.py`](./demo.py) interactively asks for a target compartment OCID and creates a VCN named `vcn-demo` with CIDR `172.16.0.0/16`.

Install the common dependencies from the [repository setup guide](../README.md), configure the `DEFAULT` OCI profile, and run from the repository root:

```powershell
python .\vcn\list_public_ips.py
```

The VCN example performs a real resource-creation operation. Run it only after reviewing the CIDR, target compartment, and current network plan:

```powershell
python .\vcn\demo.py
```

The listing script needs read access to the relevant virtual-network resources. The creation example needs permission to manage VCNs in the target compartment, for example:

```text
Allow group <network-operators> to manage virtual-network-family in compartment <target-compartment>
```

Use a narrower permission if possible and test in a non-production tenancy first.

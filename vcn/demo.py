import oci

config = oci.config.from_file()
core_client = oci.core.VirtualNetworkClient(config)
compartment_id = input("Enter the target compartment OCID: ").strip()
if not compartment_id:
    raise ValueError("A target compartment OCID is required")

create_vcn_response = core_client.create_vcn(
    create_vcn_details= oci.core.models.CreateVcnDetails(
        cidr_block="172.16.0.0/16",
        compartment_id=compartment_id,
        display_name = "vcn-demo"
)
)

print(create_vcn_response.data)
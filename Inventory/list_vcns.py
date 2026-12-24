import oci
import pandas as pd

profiles = ['']  # Replace with your OCI profile names

for profile in profiles:
    config = oci.config.from_file(profile_name=profile)
    identity_client = oci.identity.IdentityClient(config)
    virtual_network_client = oci.core.VirtualNetworkClient(config)

    output_data = [('VCN Name', 'VCN CIDR Block', 'Subnet Type', 'Subnet Name',
                    'Subnet CIDR Block', 'Route Table Name', 'Security List Name')]
    # List all compartments
    compartments = oci.pagination.list_call_get_all_results(identity_client.list_compartments,
                                                            config['tenancy'],
                                                            compartment_id_in_subtree=True,
                                                            access_level='ACCESSIBLE',
                                                            lifecycle_state='ACTIVE'
                                                            ).data

    for compartment in compartments:
        vcn_list = virtual_network_client.list_vcns(compartment.id).data
        for vcn in vcn_list:
            subnets = virtual_network_client.list_subnets(
                compartment.id, vcn_id=vcn.id, lifecycle_state='AVAILABLE').data
            for subnet in subnets:
                route_table_info = virtual_network_client.get_route_table(
                    subnet.route_table_id).data
                security_list_info = virtual_network_client.get_security_list(
                    subnet.security_list_ids[0]).data

                if subnet.prohibit_public_ip_on_vnic == True:
                    subnet_type = 'Private'
                    output_data.append((vcn.display_name, vcn.cidr_block, subnet_type, subnet.display_name,
                                       subnet.cidr_block, route_table_info.display_name, security_list_info.display_name))

                else:
                    subnet_type = 'Public'
                    output_data.append((vcn.display_name, vcn.cidr_block, subnet_type, subnet.display_name,
                                       subnet.cidr_block, route_table_info.display_name, security_list_info.display_name))

    # Create a DataFrame from the output data
    df = pd.DataFrame(output_data)
    df.to_excel(f'vcn_info_{profile}.xlsx')
    print(
        f"VCN information for {profile} has been written to vcn_info_{profile}.xlsx")

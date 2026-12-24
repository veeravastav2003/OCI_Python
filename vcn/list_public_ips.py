import oci

config = oci.config.from_file()

pub_sn_list=[]
identity_client = oci.identity.IdentityClient(config)
virtual_network_client = oci.core.VirtualNetworkClient(config)
compartments = identity_client.list_compartments(compartment_id=config['tenancy'],limit = 100, compartment_id_in_subtree = True).data
for compartment in compartments:
    subnets_list = virtual_network_client.list_subnets(compartment_id = compartment.id).data
    for subnet in subnets_list:
        if subnet.prohibit_public_ip_on_vnic == False:
            sn_ip_inventory = virtual_network_client.get_subnet_ip_inventory(subnet_id=subnet.id).data
            if sn_ip_inventory.count!=0:
                for ip in sn_ip_inventory.ip_inventory_subnet_resource_summary:
                    if ip.associated_public_ip != None:
                        pub_sn_list.append(ip.associated_public_ip)

print(pub_sn_list)
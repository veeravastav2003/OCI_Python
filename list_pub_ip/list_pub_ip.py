import oci

config = oci.config.from_file()
sn_ip_inventory = []
output = []
network_client = oci.core.VirtualNetworkClient(config)
identity_client = oci.identity.IdentityClient(config)
subnets = network_client.list_subnets(
    compartment_id=config['tenancy'], lifecycle_state='AVAILABLE').data
if subnets:
    for sn in subnets:
        if not sn.prohibit_public_ip_on_vnic:
            ip_info = network_client.get_subnet_ip_inventory(
                subnet_id=sn.id).data
            for ip in ip_info.ip_inventory_subnet_resource_summary:
                if ip.associated_public_ip:
                    sn_ip_inventory.append(ip.associated_public_ip)
compartments = oci.pagination.list_call_get_all_results(
    identity_client.list_compartments, config['tenancy'], compartment_id_in_subtree=True, lifecycle_state='ACTIVE', access_level='ANY').data
for cmp in compartments:
    sns_info = network_client.list_subnets(compartment_id=cmp.id).data
    for sn in sns_info:
        if not sn.prohibit_public_ip_on_vnic:
            ip_info = network_client.get_subnet_ip_inventory(
                subnet_id=sn.id).data
            for ip in ip_info.ip_inventory_subnet_resource_summary:
                if ip.associated_public_ip:
                    sn_ip_inventory.append(ip.associated_public_ip)
print(sn_ip_inventory)
cloud_guard_client = oci.cloud_guard.CloudGuardClient(config)
cg_problems = oci.pagination.list_call_get_all_results(
    cloud_guard_client.list_problems, config['tenancy'], compartment_id_in_subtree=True, access_level='ACCESSIBLE').data
for problem in cg_problems:
    if 'PUBLIC_IP' in problem.detector_rule_id:
        get_problem_info = cloud_guard_client.get_problem(
            problem_id=problem.id).data
        # print(get_problem_info)
        for ip in sn_ip_inventory:
            try:
                if get_problem_info.additional_details["Subnet Access Type and Public IPs"] and (ip in get_problem_info.additional_details["Subnet Access Type and Public IPs"]):
                    output.append(
                        (ip, problem.resource_name, problem.resource_type))
                    sn_ip_inventory.remove(ip)
                    break

            except Exception:
                output.append(
                    (ip, problem.resource_name, problem.resource_type))
                sn_ip_inventory.remove(ip)
                break
print(output)

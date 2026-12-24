import oci
import pandas as pd

profile_names = ['']  # Replace with your OCI profile names


def get_instance_name(instance_id, compute_client):
    try:
        instance = compute_client.get_instance(instance_id).data
        return instance.display_name
    except oci.exceptions.ServiceError as e:
        return f"Error: {e.message}"


def get_ip_address(instance_id, compute_client, virtual_network_client, compartment_id):
    if not instance_id:
        return "No Instance ID", "No Instance ID"
    try:
        vnic_attachment_details = compute_client.list_vnic_attachments(
            compartment_id=compartment_id, instance_id=instance_id).data
        if not vnic_attachment_details:
            return "No VNICs Attached", "No VNICs Attached"

        vnic_id = vnic_attachment_details[0].vnic_id

        vnic = virtual_network_client.get_vnic(vnic_id=vnic_id).data
        private_ip = vnic.private_ip
        public_ip = vnic.public_ip if vnic.public_ip else "No Public IP"

        return private_ip, public_ip
    except oci.exceptions.ServiceError as e:
        return 'Error', 'Error'


for profile in profile_names:
    config = oci.config.from_file(profile_name=profile)
    identity_client = oci.identity.IdentityClient(config)
    compartments = identity_client.list_compartments(
        config["tenancy"], compartment_id_in_subtree=True, lifecycle_state='ACTIVE').data
    compute_client = oci.core.ComputeClient(config)
    virtual_network_client = oci.core.VirtualNetworkClient(config)
    output = [('Profile', 'Instance Name', 'Private IP', 'Public IP', 'Maintenance Reason',
               'Action Required By (in UTC)', 'Maintenance Lifecycle State', 'Compartment Name')]
    events = []

    for cmp in compartments:
        print(f"Checking compartment: {cmp.name}")
        maintenance_events = oci.pagination.list_call_get_all_results(
            compute_client.list_instance_maintenance_events, cmp.id, lifecycle_state='SCHEDULED').data
        for event in maintenance_events:
            events.append((event.instance_id, event.maintenance_reason,
                          event.time_window_start, event.lifecycle_state))
            print(
                f"Processing maintenance event for instance {event.instance_id} in compartment {cmp.name}")
            instance_id = event.instance_id
            private_ip, public_ip = get_ip_address(
                instance_id, compute_client, virtual_network_client, cmp.id)
            instance_name = get_instance_name(instance_id, compute_client)
            output.append((profile, instance_name, private_ip, public_ip, event.maintenance_reason, str(
                event.time_window_start), event.lifecycle_state, cmp.name))

    df = pd.DataFrame(output)
    df.to_excel(f'maintenance_info_{profile}_new.xlsx', index=False)
    print(
        f"Compute instance maintenance information has been written to maintenance_info_{profile}_new.xlsx")

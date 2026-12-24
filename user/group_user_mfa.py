import oci
import pandas as pd

profiles = ['']  # Replace with your OCI profile names

for profile in profiles:
    # Load configuration
    output = []
    config = oci.config.from_file(profile_name=profile)
    root_cmp_id = config['tenancy']

    # Initialize the IdentityClient
    identity_client_details = oci.identity.IdentityClient(config)
    domains = identity_client_details.list_domains(root_cmp_id).data
    if len(domains) == 1:
        service_endpoint = domains[0].url
    else:
        print(f'{profile} Domains present are:')
        for domain in domains:
            print(domain.display_name)
        domain_name = input('Enter the domain name as displayed: ')
        for domain in domains:
            if domain.display_name == domain_name:
                service_endpoint = domain.url

    identity_domain_client = oci.identity_domains.IdentityDomainsClient(
        config, service_endpoint)
    # Fetch all groups
    groups = identity_domain_client.list_groups(attributes='members', attribute_sets=[
                                                'request', 'default'], limit=1000).data
    # print(groups)
    for group in groups.resources:

        if group.members:
            for member in group.members:
                email = ''
                user_info = identity_domain_client.get_user(
                    user_id=member.ocid, attribute_sets=['all']).data
                if '@cloud4c.com' in user_info.emails[0].value:
                    email = user_info.emails[0].value
                    if user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user:
                        mfa = user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user.devices
                        if mfa:
                            output.append(
                                (group.display_name, email, user_info.user_name, user_info.active, mfa[0].factor_status))
                        else:
                            output.append(
                                (group.display_name, email, user_info.user_name, user_info.active, 'No MFA'))
                    else:
                        output.append(
                            (group.display_name, email, user_info.user_name, user_info.active, 'No MFA'))
                elif '@cloud4c.com' in user_info.user_name:
                    email = user_info.user_name
                    if user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user:
                        mfa = user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user.devices
                        if mfa:
                            output.append(
                                (group.display_name, email, user_info.user_name, user_info.active, mfa[0].factor_status))
                        else:
                            output.append(
                                (group.display_name, email, user_info.user_name, user_info.active, 'No MFA'))
                    else:
                        output.append(
                            (group.display_name, email, user_info.user_name, user_info.active, 'No MFA'))

    output.insert(0, ('Group Name', 'Email', 'Username',
                  'User status', 'MFA Status'))

    df = pd.DataFrame(output)
    df.to_excel(f'{profile}_Group_User_Mfa.xlsx')
    print(f'{profile} Data has been successfully updated')

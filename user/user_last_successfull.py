import pandas as pd
import oci

profile_name = ''  # Replace with your OCI profile name
config = oci.config.from_file(profile_name=profile_name)

user_details = [('Group Name', 'User Display Name', 'User Name', 'User Email',
                 'User Status', 'MFA Status', 'Last Successful Login Date')]
root_cmp_id = config['tenancy']
identity_client = oci.identity.IdentityClient(config)
domains = identity_client.list_domains(root_cmp_id).data
if len(domains) == 1:
    identity_doamins_client = oci.identity_domains.IdentityDomainsClient(
        config, domains[0].url)
else:
    url = ''
    print('Identity Domains Present are: ')
    for domain in domains:
        print(domain.display_name)
    domain_name = input('Enter the domain name as present: ')
    for domain in domains:
        if domain.display_name == domain_name:
            url = domain.url
            break
    identity_doamins_client = oci.identity_domains.IdentityDomainsClient(
        config, url)

# Fetch all groups
groups = identity_doamins_client.list_groups(
    attributes='members', attribute_sets=['request', 'default'], limit=1000).data
# print(groups)
for group in groups.resources:

    if group.members:
        for member in group.members:
            email = ''
            user_info = identity_doamins_client.get_user(
                user_id=member.ocid, attribute_sets=['all']).data
            email = user_info.emails[0].value
            if user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user:
                mfa = user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user.devices
                if mfa:
                    user_details.append((group.display_name, user_info.display_name,  user_info.user_name, email, user_info.active,
                                        mfa[0].factor_status, user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))
                else:
                    user_details.append((group.display_name, user_info.display_name,  user_info.user_name, email, user_info.active,
                                        'No MFA', user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))
            else:
                user_details.append((group.display_name, user_info.display_name,  user_info.user_name, email, user_info.active,
                                    'No MFA', user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))

users = identity_doamins_client.list_users(
    limit=1000, attributes='emails', attribute_sets=['request', 'default']).data
for user in users.resources:
    username = user.user_name
    email = user.emails[0].value
    user_info = identity_doamins_client.get_user(
        user_id=user.id, attribute_sets=['all']).data
    if not any(username == detail[2] for detail in user_details):
        if user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user:
            mfa = user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_mfa_user.devices
            if mfa:
                user_details.append(('No Group', user_info.display_name,  user_info.user_name, email, user_info.active,
                                    mfa[0].factor_status, user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))
            else:
                user_details.append(('No Group', user_info.display_name,  user_info.user_name, email, user_info.active, 'No MFA',
                                    user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))
        else:
            user_details.append(('No Group', user_info.display_name,  user_info.user_name, email, user_info.active, 'No MFA',
                                user_info.urn_ietf_params_scim_schemas_oracle_idcs_extension_user_state_user.last_successful_login_date))

df = pd.DataFrame(user_details)
df.to_excel(
    f'{profile_name}_Group_User_Last_Successful_Login.xlsx', index=False)
print(f'{profile_name} Data has been successfully updated')

import oci
import openpyxl

profile_name = ''  # Replace with your OCI profile name
config = oci.config.from_file(profile_name=profile_name)

user_group_policy_details = []
groups_present = []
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
    domain_name = input('Enter the domain name as present')
    for domain in domains:
        if domain.display_name == domain_name:
            url = domain.url
            break
    identity_doamins_client = oci.identity_domains.IdentityDomainsClient(
        config, url)


groups = identity_doamins_client.list_groups(
    attributes='members', attribute_sets=['all'], limit=1000).data

for group in groups.resources:
    group_members = []
    if group.members:
        for member in group.members:
            user_info = identity_doamins_client.get_user(
                user_id=member.value).data

            if '@cloud4c.com' in user_info.emails[0].value:
                group_members.append(user_info.emails[0].value)
            elif '@cloud4c.com' in user_info.user_name:
                group_members.append(user_info.user_name)

    if group_members:
        user_group_policy_details.append({group.display_name: group_members})
        groups_present.append(group.display_name)


policy_details = oci.pagination.list_call_get_all_results(
    identity_client.list_policies, root_cmp_id).data
for policy in policy_details:
    policy_statements_length = len(policy.statements)
    if policy_statements_length == 1:
        policy_statement = policy.statements[0]
    elif policy.statements[1][0].lower() == 'a' and policy.statements[1][6].lower() == 'g':
        policy_statement = policy.statements[1]

    if policy_statement:
        words = policy_statement.split()

        group = words[2]
        if '/' in group:
            index = group.find('/')
            group = group[index+2:-1]
        if group in groups_present:
            for particular_group in user_group_policy_details:
                # print(particular_group)
                value = list(particular_group.keys())[0]
                if group == value:
                    particular_group['Policy Statements'] = policy.statements
                    groups_present.remove(value)
                    break

# Create a new Workbook
workbook = openpyxl.Workbook()
sheet = workbook.active
sheet.title = "User Group Policies"

# Write the header row
headers = ["Group Name", "Emails", "Policy Statements"]
sheet.append(headers)

# Write data to the Excel sheet
for entry in user_group_policy_details:
    for group_name, members in entry.items():
        if group_name != "Policy Statements":
            policies = entry.get("Policy Statements", [])
            sheet.append([group_name, ", ".join(members), "\n".join(policies)])

# Save the workbook to a file
output_file = f"{profile_name}_user_group_policies.xlsx"
workbook.save(output_file)
print(f"Data has been written to {output_file}")

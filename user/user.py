import oci
import re
import os

config = ''

with open(os.path.expanduser('~/.oci/config'), 'r') as config_file:
    config = config_file.read()

profiles = re.findall(r'\[(.*?)\]', config)

multiple_tenancies_or_not = input('Enter if you want to create the users in multiple tenancies? \n Choose the options 1 or 2 \n 1. Yes \n 2.No')
if multiple_tenancies_or_not == '1':
    pass

elif multiple_tenancies_or_not == '2':
    print('The profiles in the config file are as below: ')
    for profile in profiles:
        print(profile)

    profile_name = input('Enter the profile name as mentioned above: ')
    config = oci.config.from_file(profile_name)
    identity_client = oci.identity.IdentityClient(config)

def user_add():

    def group_add(user_ocid):
        print('Group names are displayed: ')
        group_info = oci.pagination.list_call_get_all_results(identity_client.list_groups,config['tenancy']).data
        for group in group_info:
           print(f'{group.name}')
        group_select = input('Enter the group name as displayed: ')

        group_ocid = ''
        for group in group_info:
            if group_select == group.name:
                group_ocid = group.id
                break
        
        assign_user_to_group = identity_client.add_user_to_group(
            add_user_to_group_details=oci.identity.models.AddUserToGroupDetails(
                user_id = user_ocid,
                group_id = group_ocid
            )
        ).data

        print(assign_user_to_group)
        print('user assigned to group successfully')

    def group_create_and_add(user_ocid):
        group_name = input('Enter a Group Name: ')
        create_group_description = input('Enter a group description: ')
        group_create = identity_client.create_group(
            create_group_details= oci.identity.models.CreateGroupDetails(
                compartment_id = config['tenancy'],
                name = group_name,
                description = create_group_description
            )
        ).data

        group_ocid = group_create.id
        assign_user_to_group = identity_client.add_user_to_group(
            add_user_to_group_details=oci.identity.models.AddUserToGroupDetails(
                user_id = user_ocid,
                group_id = group_ocid
            )
        ).data

        print(assign_user_to_group)
        print('user assigned to group successfully')


    user_email = input('Enter the user email address: ')
    
    user_info = oci.pagination.list_call_get_all_results(identity_client.list_users,config['tenancy']).data

    for user in user_info:
        if user.email == user_email:
            print('user already present')
            break
    
    user_description = input('Enter a description for the user to add ')
    user_add_deatils = identity_client.create_user(
        create_user_details=oci.identity.models.CreateUserDetails(
            compartment_id = config['tenancy'],
            name = user_email,
            description = user_description,
            email = user_email
        )
    ).data

    print("Do you want to add this user into a group that is present already? \n Choose from the below options: \n 1. Yes \n 2. No")
    group_present = int(input('Enter the option 1 or 2: '))

    match group_present:
        case 1:
            group_add(user_add_deatils.id)
        case 2:
            group_create_and_add(user_add_deatils.id)

def user_del():
    user_email = input('Enter the user email to delete: ')
    user_ocid = ''
    group_ocid = ''
    group_membership_id = ''
    user_details = oci.pagination.list_call_get_all_results(identity_client.list_users,config['tenancy']).data
    for user in user_details:
        if user.email == user_email:
            user_ocid = user.id
            break
    
    group_membership_details = identity_client.list_user_group_memberships(compartment_id=config['tenancy'],user_id =user_ocid).data        
    for group in group_membership_details:
        group_details = identity_client.get_group(group_id=group.group_id).data
        print(f'Group Name:{group_details.name}')

    group_name_to_remove = input('Enter the group name to remove: ')
    for group in group_membership_details:
        group_details = identity_client.get_group(group_id=group.group_id).data
        if group_name_to_remove == group_details.name:
            group_ocid = group_details.id
            group_membership_id = group.id
    del_user_from_group = identity_client.remove_user_from_group(
        user_group_membership_id= group_membership_id
    ).data
    print(f"Removed the user successfully from {group_name_to_remove}\n{del_user_from_group}")

    user_delete = identity_client.delete_user(user_id=user_ocid).data
    print(f"User deleted successfully \n {user_delete}")

print("Choose from the below option: \n 1. User Addition \n 2. User Deletion")
user_option = int(input("Enter the Option: "))

match user_option:
    case 1:
        user_add()
    case 2:
        user_del()
    case default:
        print("Enter the correct option")
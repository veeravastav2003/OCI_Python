import oci
import re
import os
from typing import Optional

class IdentityDomainClient:
    def __init__(self,config,service_endpoint):
        self.service_endpoint = service_endpoint
        self.config = config
        self.identity_domain_client = oci.identity_domains.IdentityDomainsClient(self.config,self.service_endpoint)

    
    #Checking if user is already present or not
    def check_user(self,email):
        try:
            is_present = False
            users = self.identity_domain_client.list_users(limit=1000,attributes = 'emails', attribute_sets=['request','default']).data
            for user in users.resources:
                if user.user_name == email:
                    print(f'{email} User already present')
                    is_present = True
                    break
                elif user.emails[0].value == email:
                    print(f'{email} User already present')
                    is_present = True
                    break
            return is_present
        
        except Exception as e:
            print(f'Error is {e}')
    

    #Creating the user
    def user_create(self,email,username_as_email:Optional[bool] = True,username:Optional[str] = ''):
        """
        Creates a user in OCI Identity Domain.

        Args:
            email (str): Email of the user.
            username_as_email (bool): Whether to use email as username.
            username (str): Custom username if `username_as_email` is False.
        """

        is_user_present = self.check_user(email)
        if not is_user_present:
            try:
                #Getting the names from the email rather than typing the name fields again
                dot_index = email.index('.')
                special_index = email.index('@')

                #Additional field for monitoring users
                username = username if not username_as_email else email

                if dot_index<special_index:
                    given_name = email[:dot_index]
                    family_name = email[dot_index+1:special_index]
                else:
                    given_name = email[:special_index]
                    family_name = input('Enter last name: ')

                description = input(f'Enter the description for {email} user: ')

                #User creation logic
                user = self.identity_domain_client.create_user(
                    user = oci.identity_domains.models.User(
                        name = oci.identity_domains.models.UserName(
                            family_name = family_name ,
                            given_name = given_name,
                        ),
                    emails=[ oci.identity_domains.models.UserEmails(
                                value=email, type="work", primary=True
                            ),
                            oci.identity_domains.models.UserEmails(value=email, type="home"),
                           ],
                    user_name = username,
                    display_name = given_name+' '+family_name,
                    schemas = ["urn:ietf:params:scim:schemas:core:2.0:User"],
                    description = description,
                    )
                ).data
                print('{} created successfully'.format(user.user_name))

                #Adding user to Group
                print("Do you want to add this user into a group that is present already? \n Choose from the below options: \n 1. Yes \n 2. No")
                group_present = input('Enter the option 1 or 2: ').strip()
                match group_present:
                    case '1':
                        self.add_user_to_group(email,user.id)
                    case '2':
                        self.group_create(email,user.id)

            except Exception as e:
                print("Error is ", e)

        else:
            print(f'User {email} is already present')
            return
            
    #Checking if Group is present or not
    def check_group(self,group_name):
        try:
            is_present = False
            groups = self.identity_domain_client.list_groups(
                count = 1000,
                attributes = ['displayName',]
            ).data
            for group in groups.resources:
                if group.display_name == group_name:
                    is_present=True
                    print('Group is already present')
                    break
            return is_present
        
        except Exception as e:
            print(f'Error is {e}')


    #Creating the Group
    def group_create(self,email,user_id):
        try:
            group_name = input('Enter the group name to be created: ')
            is_group_present = self.check_group(group_name)
            if not is_group_present:
                group = self.identity_domain_client.create_group(
                    group = oci.identity_domains.models.Group(
                    display_name = group_name, schemas=["urn:ietf:params:scim:schemas:core:2.0:Group"]
                    )
                ).data
    
                print(f"{group_name} Group created successfully")
                self.add_user_to_group(email,user_id,group_name,group.id)
            
        except Exception as e:
            print(f'Error is {e}')
            

    #Getting Group Ocid
    def get_group_info(self):
        try:
            groups_info = self.identity_domain_client.list_groups(
                count = 1000
            ).data
            print('Group Name displayed are as follows: ')
            for group in groups_info.resources:
                print(group.display_name)
            group_name = input('Enter the group name as displaed: ')
            group_ocid = ''
            for group in groups_info.resources:
                if group_name == group.display_name:
                    group_ocid = group.ocid
                    break
            return group_ocid,group_name
        
        except Exception as e:
            print(f'Error is {e}')
    
    #Adding User to group #### Using User SCIM ID not OCID
    def add_user_to_group(self,email,user_id, group_name: Optional[str] = '', group_id : Optional[str] = ''):
        try:

            if not group_name and not group_id:
                group_id,group_name = self.get_group_info()
            user_id = user_id
            user_in_group = False

            group_members = self.identity_domain_client.get_group(
                    group_id = group_id,
                    attributes='members',
                    attribute_sets=['request']
                    ).data

            if group_members.members:
                for member in group_members.members:
                    if user_id == member.value:
                        print("User already in group")
                        user_in_group = True
                        break
                    
            if not user_in_group:
                user_add_group = self.identity_domain_client.patch_group(
                    group_id = group_id,
                    patch_op = oci.identity_domains.models.PatchOp(
                        schemas = ["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
                        operations = [
                            {
                                "op": "add",
                                "path": "members",
                                "value": [{"value": user_id, "type": "User"}],
                            }
                        ],
                    )
                ).data

                print('User ',email,' successfully added to group ',group_name)
            
        except Exception as e:
            print(f'Error is {e}')


    #Deleting the User using SCIM ID , but we can use OCID too...    
    def del_user(self,email):
        #check if user is present or not
        user_present = self.check_user(email)
        if not user_present:
            print(f'User {email} is not present')
            return

        #if user is associated with group
        try:
            user_response = self.identity_domain_client.list_users(attributes=['groups'], attribute_sets=['all']).data
            user_id = ''
            username = ''
            group_info = []
            user_found = False
            for user in user_response.resources:
                if user.user_name == email:
                    user_id = user.id
                    username = user.user_name
                    user_found = True
                    for group in user.groups:
                        group_info.append((group.value,group.display))
                    break
            if not user_found:
                for user in user_response.resources:
                    if user.emails[0].value == email:
                        user_id = user.id
                        username = user.user_name
                        for group in user.groups:
                            group_info.append((group.value,group.display))
                        break

            print(f'User with username {username} email {email} is present in {len(group_info)} groups')

            #Removing the user from group
            for group_id,group_name in group_info:
                self.identity_domain_client.patch_group(
                            group_id,
                            patch_op=oci.identity_domains.models.PatchOp(
                                schemas=["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
                            operations=[oci.identity_domains.models.Operations(
                                    op="REMOVE",
                                    path = "members[value eq \"" + user_id + "\"]",
                                    value=[{"value": user_id, "type": "User"}]
                            )
                                ]
                        ),
                    )
                print(f'The User {email} is successfully removed from group {group_name}.')
        except Exception as e:
            print(f'User {email} is already removed from all groups')
        
        try:
            #Deleting the user
            user_id = user_id
            print(f'User with username {username} email {email} is going to delete ...')
            self.identity_domain_client.delete_user(user_id, force_delete=True)
            print('Successfully deleted User')
        
        except Exception as e:
            print(f'Error is {e}')

    
    #Resetting the Factors
    def reset_factors(self,email):
        try:
            user_present = self.check_user(email)
            if not user_present:
                print(f'User {email} is not present')
                return
            
            print(f'Resetting the factors for user {email} ...')

            user_response = self.identity_domain_client.list_users().data
            user_id = ''
            user_found = False
            for user in user_response.resources:
                if user.user_name == email:
                    user_id = user.id
                    user_found = True
            if not user_found:
                for user in user_response.resources:
                    if user.emails[0].value == email:
                        user_id = user.id
                        break

            reset_factors_response = self.identity_domain_client.create_authentication_factors_remover(
                authentication_factors_remover = oci.identity_domains.models.AuthenticationFactorsRemover(
                    user = oci.identity_domains.models.AuthenticationFactorsRemoverUser(
                        ocid= user_id
                    )
                )
            )

            print(f'Successfully reset the factors for user {email}')

        except Exception as e:
            print(f'Error is {e}')


    #Deleting the Group
    def del_group(self):
        groups_response = self.identity_domain_client.list_groups(attributes= 'members',attribute_sets = ['request']).data
        group_id = ''
        group_name = ''
        try:
            for group in groups_response.resources:
                print(group.display_name)
                choice = input('Enter yes/no for the deletion of the above group: ').lower()
                if choice == 'yes':
                    group_id = group.id
                    group_name = group.display_name
                    for user in group.members:
                        self.identity_domain_client.patch_group(
                                group_id,
                                patch_op=oci.identity_domains.models.PatchOp(
                                    schemas=["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
                                operations=[
                                    {
                                        "op": "remove",
                                        "path": "members",
                                        "value": [{"value": user.value, "type": "User"}],
                                    }
                                ],
                            ),
                        )
                        print(f'The User {user.name} is successfully removed from group {group.display_name}.')
                    break

        except:
            print('There are no users in the group present')

        try:
            print(f'Group {group_name} is going to delete...')
            self.identity_domain_client.delete_group(group_id)
            print('Group Deleted Successfully')
        except Exception as e:
            print(f'Excepection is {e}')


#Getting the profiles in config
def get_profile_names():
    try:
        config = ''
        with open(os.path.expanduser('~/.oci/config'), 'r') as config_file:
            config = config_file.read()

        profiles = re.findall(r'\[(.*?)\]', config)
        profile_names = []

        multiple_tenancies_or_not = input('Enter if you want to create / delete / update the user in multiple tenancies? \nChoose the options 1 or 2 \n1. Yes \n2. No \n ')
        if multiple_tenancies_or_not == '1':
            print('The profiles in the config file are as below: ')
            for profile in profiles:
                if profile == 'DEFAULT':
                    print(profile,' -- SANDBOX')
                else:
                    print(profile)
                print("1. Add this profile name \n 2. No don't add this profile")
                select_profile = input('Enter the option 1 or 2: ')
                if select_profile == '1':
                    profile_names.append(profile)
            return profile_names

        elif multiple_tenancies_or_not == '2':
            print('The profiles in the config file are as below: ')
            for profile in profiles:
                if profile == 'DEFAULT':
                    print(profile,' --> SANDBOX')
                else:
                    print(profile)
            profile_name = input('Enter the profile name as displayed: ')
            profile_names.append(profile_name)
            return profile_names
        
    except Exception as e:
        print(f'Error is {e}')

#For Identity Domain User
def iam_in_identity_domain():
    try:
        profile_names = get_profile_names()
        for profile in profile_names:
            print(f'Working on profile: {profile}')
            config = oci.config.from_file(profile_name=profile)
            identity_client = oci.identity.IdentityClient(config)
            identity_domain = identity_client.list_domains(compartment_id=config['tenancy']).data
            if len(identity_domain)==1:
                service_endpoint = identity_domain[0].url
            else:
                print(f'{profile} Domains present are:')
                for domain in identity_domain:
                    print(domain.display_name)
                domain_name = input('Enter the domain name as displayed: ')
                for domain in identity_domain:
                    if domain.display_name == domain_name:
                        service_endpoint = domain.url
            identity_domain_client = IdentityDomainClient(config, service_endpoint)
            while True:
                print("Welcome to the User, Group creation & deletion, Reset Factors in Identity Domains")
                choice = input('Enter the operation you want to perform \n1. User creation \n2. User delete \n3. Group deletion \n4. Reset Factors \n5. Exit \n')
                match choice:
                    case '1':
                        email = input('Enter the email id: ')
                        print('Do you want to keep username as email? ')
                        option = input('Enter yes or no: ').lower()
                        match option:
                            case 'yes':
                                identity_domain_client.user_create(email)
                            case 'no':
                                username = input('Enter Username: ')
                                username_as_email = False
                                identity_domain_client.user_create(email,username_as_email,username)

                    case '2':
                        email = input('Enter the email id: ')
                        identity_domain_client.del_user(email)

                    case '3':
                        identity_domain_client.del_group()

                    case '4':
                        email = input('Enter the email id: ')
                        identity_domain_client.reset_factors(email)

                    case '5':
                        break

                    case default:
                        print('Enter the options available above')
            

    except Exception as e:
        print(f'Error is {e}')

#Starts here .... .....

if __name__ == "__main__":
    print('-----------------------------------')
    print('Welcome to OCI Identity Domain User and Group Management')
    print('-----------------------------------')
    iam_in_identity_domain()
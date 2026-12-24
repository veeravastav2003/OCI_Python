import oci
import os
import pandas as pd

profiles = ['']  # Replace with your OCI profile names

for profile in profiles:
    try:
        config = oci.config.from_file(profile_name=profile)
        announcement_client = oci.announcements_service.AnnouncementClient(
            config)
        identity_client = oci.identity.IdentityClient(config)
        compartments = oci.pagination.list_call_get_all_results(
            identity_client.list_compartments, config["tenancy"], compartment_id_in_subtree=True, lifecycle_state='ACTIVE').data

        announcement_output = [['Announcement Type', 'Summary', 'Description', 'Additional Information',
                                'Affected Resources', 'Time Created (UTC)', 'Action required by Time (UTC) ', 'Lifecycle State']]
        filepath = f"{profile}_Announcements.xlsx"
        list_announcements_response = oci.pagination.list_call_get_all_results(
            announcement_client.list_announcements, config["tenancy"]).data
        for announcement in list_announcements_response:
            announcement_details = announcement_client.get_announcement(
                announcement.id).data

            if announcement_details.time_created != None:
                time_created = str(announcement_details.time_created)
            else:
                time_created = 'NA'

            if announcement_details.time_one_value != None:
                time_one_value = str(announcement_details.time_one_value)
            else:
                time_one_value = 'NA'

            if announcement_details.affected_resources:
                announcement_output.append([announcement_details.type, announcement_details.summary, announcement_details.description, announcement_details.additional_information,
                                           announcement_details.affected_resources, time_created[:-6], time_one_value[:-6], announcement_details.lifecycle_state])
            else:
                announcement_output.append([announcement_details.type, announcement_details.summary, announcement_details.description,
                                           announcement_details.additional_information, "None", time_created[:-6], time_one_value[:-6], announcement_details.lifecycle_state])

        df = pd.DataFrame(announcement_output)
        if os.path.exists(filepath):
            with pd.ExcelWriter(filepath, mode='a', engine="openpyxl", if_sheet_exists='overlay') as writer:
                df.to_excel(writer, sheet_name='Root Compartment')
        else:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Root Compartment')

        for cmp in compartments:
            list_announcements_response = oci.pagination.list_call_get_all_results(
                announcement_client.list_announcements, cmp.id, lifecycle_state="ACTIVE").data
            announcements_output = [['Announcement Type', 'Summary', 'Description', 'Additional Information',
                                     'Affected Resources', 'Time Created (UTC)', 'Action required by Time (UTC)', 'Lifecycle State']]
            for announcement in list_announcements_response:
                announcement_details = announcement_client.get_announcement(
                    announcement.id).data

                if announcement_details.time_created != None:
                    time_created = str(announcement_details.time_created)
                else:
                    time_created = 'NA'

                if announcement_details.time_one_value != None:
                    time_one_value = str(announcement_details.time_one_value)
                else:
                    time_one_value = 'NA'

                if announcement_details.affected_resources:
                    announcements_output.append([announcement_details.type, announcement_details.summary, announcement_details.description, announcement_details.additional_information,
                                                announcement_details.affected_resources, time_created[:-6], time_one_value[:-6], announcement_details.lifecycle_state])
                else:
                    announcements_output.append([announcement_details.type, announcement_details.summary, announcement_details.description,
                                                announcement_details.additional_information, "None", time_created[:-6], time_one_value[:-6], announcement_details.lifecycle_state])

            df = pd.DataFrame(announcements_output)
            with pd.ExcelWriter(filepath, mode='a', engine="openpyxl", if_sheet_exists='overlay') as writer:
                df.to_excel(writer, sheet_name=cmp.name)

        print(f'{profile} Announcements Data is successfully created')

    except Exception as e:
        print(f'Error {e}')

import oci
from openpyxl import Workbook
from datetime import datetime

# For testing purposes, we are using only one profile
profile_names = ['DEFAULT']

# Create a new Excel workbook
wb = Workbook()

# Remove the default sheet created by Workbook if it exists
if "Sheet" in wb.sheetnames:
    default_sheet = wb["Sheet"]
    wb.remove(default_sheet)

# Loop over each profile and create a new sheet in the same workbook
for profile_name in profile_names:
    # Set up OCI config for the current profile
    config = oci.config.from_file(profile_name=profile_name)
    result = []

    # OCI client setup
    identity_client = oci.identity.IdentityClient(config)
    compartments = identity_client.list_compartments(
        compartment_id=config['tenancy'], compartment_id_in_subtree=True, lifecycle_state='ACTIVE').data
    volume_client = oci.core.BlockstorageClient(config)

    # Get the current date to calculate the number of days
    current_date = datetime.now()

    # Fetch boot and block volume backups
    for compartment in compartments:
        boot_volume_backups = oci.pagination.list_call_get_all_results(
            volume_client.list_boot_volume_backups, compartment.id).data
        block_volume_backups = oci.pagination.list_call_get_all_results(
            volume_client.list_volume_backups, compartment.id).data

        # For Boot Volume Backups
        for boot_volume_backup in boot_volume_backups:
            created_date_str = boot_volume_backup.time_created.strftime(
                "%Y-%m-%d")
            boot_volume_backup_need_to_be_deleted = False
            created_by = ((boot_volume_backup.defined_tags or {}).get(
                'Oracle-Tags') or {}).get('CreatedBy', 'Unknown')
            creation_date = datetime.strptime(created_date_str, "%Y-%m-%d")
            days_since_creation = (current_date - creation_date).days
            # Delete the boot volume if days creation is greater than 157
            if boot_volume_backup.source_type == 'MANUAL' and days_since_creation > 157:
                boot_volume_backup_need_to_be_deleted = True
                boot_volume_backup_delete = volume_client.delete_boot_volume_backup(
                    boot_volume_backup_id=boot_volume_backup.id)
                print(f'{boot_volume_backup.display_name} is successfully')
            if boot_volume_backup.source_type == 'MANUAL' and boot_volume_backup_need_to_be_deleted == False:
                try:
                    boot_volume_details = volume_client.get_boot_volume(
                        boot_volume_id=boot_volume_backup.boot_volume_id).data
                    result.append((compartment.name, boot_volume_details.display_name, boot_volume_backup.display_name,
                                  boot_volume_backup.size_in_gbs, created_by, created_date_str))
                except:
                    boot_volume_details = 'Source Volume Deleted!!!!'
                    result.append((compartment.name, boot_volume_details, boot_volume_backup.display_name,
                                  boot_volume_backup.size_in_gbs, created_by, created_date_str))

        # For Block Volume Backups
        for block_volume_backup in block_volume_backups:
            block_volume_backup_need_to_be_deleted = False
            created_by = ((block_volume_backup.defined_tags or {}).get(
                'Oracle-Tags') or {}).get('CreatedBy', 'Unknown')
            created_date_str = block_volume_backup.time_created.strftime(
                "%Y-%m-%d")
            creation_date = datetime.strptime(created_date_str, "%Y-%m-%d")
            days_since_creation = (current_date - creation_date).days

            # Delete block volume of days creation is greater than 157
            if block_volume_backup.source_type == 'MANUAL' and days_since_creation > 157:
                block_volume_backup_need_to_be_deleted = True
                block_volume_backup_delete = volume_client.delete_volume_backup(
                    volume_backup_id=block_volume_backup.id)
                print(f'{block_volume_backup.display_name} is successfully')
            if block_volume_backup.source_type == 'MANUAL' and block_volume_backup_need_to_be_deleted == False:
                try:
                    block_volume_details = volume_client.get_volume(
                        volume_id=block_volume_backup.volume_id).data
                    result.append((compartment.name, block_volume_details.display_name, block_volume_backup.display_name,
                                  block_volume_backup.size_in_gbs, created_by, created_date_str))
                except:
                    block_volume_details = 'Source Volume Deleted!!!!'
                    result.append((compartment.name, block_volume_details, block_volume_backup.display_name,
                                  block_volume_backup.size_in_gbs, created_by, created_date_str))

    # Create a new sheet for each profile
    ws = wb.create_sheet(title=profile_name)
    # Add headers to the sheet
    headers = ["Compartment Name", "Source Volume Name", "Backup Name",
               "Size in GBs", "Created by", "Creation Date", "No. of Days"]
    ws.append(headers)

    # Write the data to the sheet
    for row in result:
        compartment_name, source_volume_name, backup_name, size_in_gbs, created_by, creation_date_str = row
        creation_date = datetime.strptime(creation_date_str, "%Y-%m-%d")
        days_since_creation = (current_date - creation_date).days
        ws.append([compartment_name, source_volume_name, backup_name,
                  size_in_gbs, created_by, creation_date_str, days_since_creation])

# Save the workbook with all profile sheets
wb.save("Backup_Data.xlsx")
print("Data has been written to 'Backup_Data.xlsx'")
